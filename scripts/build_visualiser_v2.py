"""Build the 11.1 RGBW preview from the tested V1 show, without changing the patch."""
import hashlib
import io
import re
import struct
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from build_visualiser import OUTPUT as V1, connect, guid, verify as verify_v1

OUTPUT = V1.with_name('xjc2_Visualiser_v2.d4z')
LIB = Path('C:/Program Files (x86)/Avolites/Titan/FixtureLibrary/Capture/Library/_LightingFixtures')
TEMPLATE = '92d81464bc79dd33d6ca5afc1d34edf183fbacbd730f74f71d8fed8821aa36df'
MODEL = b'DF354-B RGBW'
CHANNELS = ('Dimmer', 'Red', 'Green', 'Blue', 'White')
# V1 is a fixed set of Generic Profile Zoom records. Offsets are relative to
# each record's physical ID, not file offsets (the LED modes are longer).
STRIDE = 1955
TAG = bytes.fromhex('041bc68204000000')


def field(data, name):
    start = data.index(name.encode() + b'\0') + len(name) + 1
    length, = struct.unpack_from('<I', data, start)
    return data[start+4:start+4+length]


def native_mode(path):
    data = path.read_bytes()
    mode, = [x for x in data.split(b'Mode\0\0\0\0\0')[1:]
             if field(x, 'Name').decode('utf-16le').rstrip('\0') == 'RGBW+I Mode']
    result = {}
    for parameter in mode.split(b'Parameter\0\0\0\0\0')[1:]:
        name = field(parameter, 'Name').decode('utf-16le').rstrip('\0')
        assert field(parameter, 'Type') == bytes(4) and field(parameter, 'OSBPI') == b'\xff\xff'
        cmd = field(parameter, 'Cmd')
        assert len(cmd) == 19 and struct.unpack_from('<HHff', cmd) == (0, 255, 0., 1.)
        result[name] = cmd
    assert set(result) == set(CHANNELS)
    return result


def led_mode():
    cmds = native_mode(LIB / 'Generic/PARs/Par 64 LED.c2o')
    assert cmds == native_mode(LIB / 'Generic/Profiles/Profile Zoom LED.c2o')
    # The Capture library puts master last. Dovefen puts it first.
    # A fixture-wide master (110) is distinct from white emitter (1).
    out = bytearray(guid('v2-mode') + struct.pack('<I6sI', 7, b'I+RGBW', len(CHANNELS)))
    for name in CHANNELS:
        out.extend(struct.pack('<I', len(name)+1) + name.encode('ascii'))
        out.extend(struct.pack('<BhI', 0, -1, 1) + cmds[name])
    return out


def par_links(server):
    root = ET.fromstring(server)
    model, = [e for e in root.iter('FixtureType') if e.get('Manufacturer') == 'Dovefen'
              and e.get('Model').startswith('DF354-B')]
    offsets = {e.get('ID'): int(e.get('ChannelOffset')) for e in model.findall('.//Mode/Include/Attribute')}
    assert [offsets[k] for k in CHANNELS] == [1, 2, 3, 4, 5]
    links = {int(e.get('Id')): int(e.get('DmxAddress').split('.')[2]) for e in root.iter('Fixture')
             if e.get('ModelId') == model.get('Id') and e.get('DmxAddress', '').startswith('Dmx.0.')}
    assert len(links) == 33 and sorted(links.values()) == list(range(0, 264, 8))
    return links


def records(data):
    markers = [m.end() for m in re.finditer(TAG, data)]
    assert len(markers) == 53
    offsets = [p-47 for p in markers[2:]] + [len(data)-78]
    return data[:offsets[0]], [data[l:r] for l,r in zip(offsets, offsets[1:])], data[-78:]


def upgrade(files):
    old = files['CaptureShow.c2p']
    if hashlib.sha256(old).hexdigest() != TEMPLATE:
        raise ValueError('Expected the original xjc2 Visualiser V1 Capture scene')
    links = par_links(files['ServerFixtures.xml'])
    mode = led_mode()
    head, items, tail = records(old)
    led = (LIB / 'Generic/Profiles/Profile Zoom LED.c2o').read_bytes()
    source = field(led, 'ColorTemperature') + field(led, 'LampTechnology')
    assert source == struct.pack('<fI', 5600., 0)
    for index, item in enumerate(items):
        assert len(item) == STRIDE
        obj = bytearray(item[47:])
        linked, = struct.unpack_from('<I', obj, 1022)
        if linked not in links:
            continue
        assert obj[346:358] == b'Profile Zoom' and obj[1072:1079] == b'Control'
        assert obj[1344:1352] == struct.pack('<fI', 3200., 1)
        # Keep the existing housing, transform, optics and individual zoom.
        # Use distinct library and mode IDs so dimmers stay independent.
        obj[303:319] = guid('v2-df354-led')
        obj[346:358] = MODEL
        obj[1344:1352] = source
        obj[1052:1119] = mode
        items[index] = item[:47] + obj
    cap = bytearray(head + b''.join(items) + tail)
    struct.pack_into('<I', cap, 0, len(cap))
    files['CaptureShow.c2p'] = bytes(cap)
    raw = files['Show.d4b']
    db = connect(raw)
    assert db.execute('SELECT BinaryFile FROM Files WHERE FileId=1').fetchone() == (old,)
    db.execute('UPDATE Files SET BinaryFile=? WHERE FileId=1', (cap,))
    db.commit()
    blob = db.serialize()
    db.close()
    files['Show.d4b'] = blob[:18] + raw[18:20] + blob[20:]


def verify_program(show, links):
    """Validate programmed levels, not simulated light output."""
    programs = ET.fromstring(show.read('Show.xml')).findall('.//Playback')
    cues = {q.get('Id') for p in programs if p.get('PlaybackType') == 'PlaybackTypeCueList'
            for q in p.findall('Cue')}
    expected = {'T红100': (255,100,0,0,0), 'T青100': (255,0,100,100,0),
                'T蓝40': (102,0,0,100,0), 'T白100': (255,0,0,0,100)}
    palettes = {p.find('Cue').get('Id'): expected[p.get('Legend')] for p in programs
                if p.get('PlaybackType') == 'PlaybackTypePalette' and p.get('Legend') in expected}
    assert len(cues) == 276 and len(palettes) == len(expected)
    fixtures = ET.fromstring(show.read('Fixtures/Fixtures[Universe=0;Output=Dmx].xml'))
    seen = set()
    for item in fixtures.findall('Fixture'):
        link = int(item.get('Id'))
        if link not in links:
            continue
        seen.add(link)
        states = {}
        for cue in item.findall('.//Cue'):
            key = cue.get('id')
            if key not in cues and key not in palettes:
                continue
            control = {e.get('ID'): float(e.find('Attribute/Value').get('Range'))
                       for e in cue.findall('Control') if e.get('ID') in CHANNELS}
            values = tuple(control[k] for k in CHANNELS)
            assert 0 <= values[0] <= 255 and all(0 <= v <= 100 for v in values[1:])
            if key in palettes:
                assert values == palettes[key]
            states[key] = values
        assert states.keys() == cues | palettes.keys()
    assert seen == set(links)


def verify(path):
    with zipfile.ZipFile(V1) as before, zipfile.ZipFile(path) as after:
        assert after.testzip() is None and before.namelist() == after.namelist()
        for name in before.namelist():
            if name not in ('CaptureShow.c2p', 'Show.d4b'):
                assert before.read(name) == after.read(name)
        cap = after.read('CaptureShow.c2p')
        assert len(cap) == struct.unpack_from('<I', cap)[0]
        db, old = [connect(f.read('Show.d4b')) for f in (after, before)]
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert db.execute('SELECT BinaryFile FROM Files WHERE FileId=1').fetchone() == (cap,)
        for table, in old.execute("SELECT name FROM sqlite_master WHERE type='table'"):
            sql = 'SELECT * FROM [' + table + ']' + (' WHERE FileId<>1' if table == 'Files' else '')
            assert db.execute(sql).fetchall() == old.execute(sql).fetchall(), table
        db.close()
        old.close()
        links = par_links(after.read('ServerFixtures.xml'))
        verify_program(after, links)
        head, items, tail = records(cap)
        start, original, end = records(before.read('CaptureShow.c2p'))
        assert start[4:] == head[4:] and end == tail
        for new, prev in zip(items, original, strict=True):
            obj = new[47:]
            link, count, address, line = struct.unpack_from('<IIH16s', obj, 1022)
            if link not in links:
                assert new == prev
                continue
            assert line == head[298:314] and address == links.pop(link) and count == 1
            assert new[:47+303] == prev[:47+303] and obj[346:358] == MODEL
            # Read back the variable-length mode as Capture parameters.
            ptr = 1052 + 16
            ptr += 3 + struct.unpack_from('<I', obj, ptr)[0]
            assert struct.unpack_from('<I', obj, ptr)[0] == 5
            ptr += 4
            for name, function in zip(CHANNELS, (110,100,101,102,1), strict=True):
                length = struct.unpack_from('<I', obj, ptr)[0]-1
                ptr += 4
                assert obj[ptr:ptr+length].decode('ascii') == name
                ptr += length
                assert struct.unpack_from('<BhIHHffHHBH', obj, ptr) == (
                    0, -1, 1, 0, 255, 0., 1., function, 0 if function == 110 else 80, 1, 1)
                ptr += 26
            assert obj[ptr:ptr+225] == prev[47+1119:47+1344]
            assert struct.unpack_from('<fI', obj, ptr+225) == (5600., 0)
            assert obj[ptr+233:] == prev[47+1352:]
        assert not links


if __name__ == '__main__':
    verify_v1(V1)
    with zipfile.ZipFile(V1) as show:
        files = {key: show.read(key) for key in show.namelist()}
    upgrade(files)
    data = io.BytesIO()
    with zipfile.ZipFile(data, 'w', zipfile.ZIP_DEFLATED) as target:
        for name, blob in files.items():
            target.writestr(name, blob)
    verify(data)
    with OUTPUT.open('xb') as out:
        out.write(data.getvalue())
    print('Verified RGBW mapping on 33 fixtures. Unchanged: 12 beams, 6 front lights and show programming.')
