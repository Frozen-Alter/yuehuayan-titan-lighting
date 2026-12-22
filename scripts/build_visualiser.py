"""Generate an offline Titan 11.1 preview from this project's specific Capture template."""
from pathlib import Path
import hashlib
import io
import math
import re
import sqlite3
import struct
import uuid
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'shows/xjc2_CueLists_v1.d4z'
OUTPUT = ROOT / 'shows/xjc2_Visualiser_v1.d4z'
SITE = ROOT / 'docs/现场灯位.md'
TEMPLATE = 'd8c1105d46a730221591a2532bbae9377d22aac10e1563f3a8c03864bed52c6a'


def layout():
    text = SITE.read_text('utf8')
    rows = {label: list(map(int, nums.split())) for label, nums in
            re.findall(r'^(Row\d|[前中后]排) +([0-9 ]+)$', text, re.M)}
    active = set(map(int, re.search(r'目前仅 ([\d、]+)', text)[1].split('、')))
    n, front, target = map(int, re.search(r'面光模型数 (\d+)，回路 (\d+)，瞄准同 X 的台面 Z=(\d+)', text).groups())
    rows['面光'] = [front] * n
    for line in text.splitlines():
        if not line.startswith('| '):
            continue
        label, *args = [s.strip() for s in line.strip('|').split('|')]
        if label not in rows:
            continue
        left, right, y, z, zoom = map(float, args)
        numbers = rows.pop(label)
        for i, num in enumerate(numbers):
            x = left + (right - left) * i / (len(numbers) - 1)
            tilt = math.degrees(math.atan2(z - target, y)) if num == front else 0
            on = label.startswith('Row') or num == front or num in active
            yield num, x, y, z, tilt, zoom, on
    assert not rows


def guid(name):
    return uuid.uuid5(uuid.NAMESPACE_URL, 'xjc2-visualiser-v1/' + str(name)).bytes


def connect(blob):
    # SQLite deserialize requires rollback journal mode for an in-memory database.
    db = sqlite3.connect(':memory:')
    db.deserialize(blob[:18] + b'\1\1' + blob[20:])
    return db


def build(files):
    b = files['CaptureShow.c2p']
    if hashlib.sha256(b).hexdigest() != TEMPLATE:
        raise ValueError('Unsupported Capture template. Offsets are specific to xjc2.')
    raw = files['Show.d4b']
    db = connect(raw)
    assert db.execute('SELECT BinaryFile FROM Files WHERE FileId=1').fetchone() == (b,)
    xml = files['Show.xml']
    scene = ET.fromstring(xml).find('.//PhysicalInformations')
    patch = {int(e.get('UserNumber')): e for e in ET.fromstring(files['ServerFixtures.xml']).iter('Fixture')
             if e.get('DmxAddress') and e.get('UserNumber')}
    positions = list(layout())
    assert len(positions) == 51 and len(patch) == 46 and set(patch) == {v[0] for v in positions}
    assert sum(not v[-1] for v in positions) == 8
    header = bytearray(b[:4233])
    # One camera plus the two existing boxes and all lighting objects.
    struct.pack_into('<I', header, 2427, 3 + len(positions))
    for box, offset, xyz, size in zip(scene.findall('PhysicalBox'), (2845, 3562),
                                      [(0, 0, 4), (0, 1.75, -0.025)],
                                      [(12, .001, 8), (6, 3.5, .05)], strict=True):
        assert struct.unpack_from('<I', b, offset)[0] == int(box.get('Id'))
        struct.pack_into('<3f', header, offset + 52, *xyz)
        struct.pack_into('<3f', header, offset + 495, *size)
        for key, value in zip('PositionX PositionY PositionZ Width Height Depth'.split(), xyz + size):
            box.set(key, str(value))
        db.execute('UPDATE PhysicalBoxes SET PositionX=?,PositionY=?,PositionZ=?,Width=?,Height=?,Depth=? WHERE Id=?',
                   (*xyz, *size, int(box.get('Id'))))
    lines = [b[298:314], guid('line2')]
    second = lines[1] + b[314:325] + b'2' + b[326:336] + bytes(512)
    assert len(second) == 550
    struct.pack_into('<I', header, 294, 2)
    header[336:848] = bytes(512)
    header[848:848] = second
    template = scene.find('PhysicalFixture')
    scene.remove(template)
    base = db.execute('SELECT * FROM PhysicalFixtures').fetchone()
    db.execute('DELETE FROM PhysicalFixtures')
    next_id = db.execute('SELECT max(Id)+1 FROM IdPool').fetchone()[0]
    ids, objects = [2136, 2137], []
    for i, (num, x, y, z, tilt, zoom, on) in enumerate(positions):
        entry = patch[num]
        linked = int(entry.get('Id'))
        item_id = base[0] if linked == base[12] and base[0] not in ids else next_id + i
        universe, address = map(int, entry.get('DmxAddress').split('.')[1:])
        # Generic Profile Zoom follows the coarse dimmer only, never the shutter.
        if universe == 1:
            address += 1
        if item_id != base[0]:
            db.execute('INSERT INTO IdPool VALUES (?,NULL,9)', (item_id,))
        ids.append(item_id)
        angle = 90 if tilt else 0
        values = (x, y, z, 0, angle, tilt, linked)
        row = (item_id, *base[1:6], *values, *base[13:16], zoom, *base[17:20], int(on))
        db.execute('INSERT INTO PhysicalFixtures VALUES (' + ','.join('?' * len(row)) + ')', row)
        obj = ET.Element(template.tag, template.attrib.copy())
        fields = 'Id PositionX PositionY PositionZ OrientationX OrientationY OrientationZ LinkedTitanId Zoom ThrowsLight'
        for key, value in zip(fields.split(), (item_id, *values, zoom, on), strict=True):
            obj.set(key, str(value))
        scene.insert(i, obj)

        # Single-channel fixture record. Addresses in Capture and Titan XML are zero-based.
        record = bytearray(b[4233:6188])
        off = 47
        record[9:25] = guid(item_id)
        record[off+1511:off+1527] = guid(f'slot{item_id}')
        struct.pack_into('<I', record, off, item_id)
        if tilt:
            c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
            struct.pack_into('<12f', record, off+4, 1,0,0,0, 0,c,s,0, 0,-s,c,0)
        struct.pack_into('<3f', record, off+52, x, y, z)
        struct.pack_into('<IIH16s', record, off+1022, linked, 1, address, lines[universe])
        record[off+1635] = int(on)
        struct.pack_into('<f', record, off+1646, (90 - zoom) / 85)
        objects.append(record)
    capture = header + b''.join(objects) + b[6188:]
    struct.pack_into('<I', capture, 0, len(capture))
    files['CaptureShow.c2p'] = bytes(capture)
    db.execute('UPDATE Files SET BinaryFile=? WHERE FileId=1', (capture,))
    db.commit()
    updated = db.serialize()
    files['Show.d4b'] = updated[:18] + raw[18:20] + updated[20:]
    db.close()
    xml = re.sub(rb'<PhysicalInformations>.*?</PhysicalInformations>', ET.tostring(scene), xml, count=1, flags=re.S)
    files['Show.xml'] = xml.replace(b'PhysicalInformation" Ids="2136,2137,14647"',
                                    b'PhysicalInformation" Ids="' + ','.join(map(str, ids)).encode() + b'"')


def verify(data):
    with zipfile.ZipFile(data) as out, zipfile.ZipFile(SOURCE) as src:
        assert out.testzip() is None
        for name in src.namelist():
            if name not in ('Show.xml', 'Show.d4b', 'CaptureShow.c2p'):
                assert src.read(name) == out.read(name)
        db = connect(out.read('Show.d4b'))
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        original = connect(src.read('Show.d4b'))
        for table, in original.execute("SELECT name FROM sqlite_master WHERE type='table'"):
            if table in ('Files', 'PhysicalFixtures', 'PhysicalBoxes', 'IdPool'):
                continue
            query = 'SELECT * FROM [' + table + ']'
            assert db.execute(query).fetchall() == original.execute(query).fetchall()
        cap = out.read('CaptureShow.c2p')
        assert db.execute('SELECT BinaryFile FROM Files WHERE FileId=1').fetchone() == (cap,)
        assert len(cap) == struct.unpack_from('<I', cap)[0]
        show = ET.fromstring(out.read('Show.xml'))
        ids = set(map(int, show.find('.//Entity[@Type="PhysicalInformation"]').get('Ids').split(',')))
        assert ids == {r[0] for r in db.execute('SELECT Id FROM PhysicalFixtures UNION SELECT Id FROM PhysicalBoxes')}
        assert len(ids) == 53
        markers = [m.end() for m in re.finditer(bytes.fromhex('041bc68204000000'), cap)]
        assert len(markers) == 53
        patch = {int(e.get('Id')): e for e in ET.fromstring(out.read('ServerFixtures.xml')).iter('Fixture')
                 if e.get('DmxAddress') and e.get('UserNumber')}
        for p, obj, expected in zip(markers[2:], show.findall('.//PhysicalFixture'), layout(), strict=True):
            row = db.execute('SELECT * FROM PhysicalFixtures WHERE Id=?', (int(obj.get('Id')),)).fetchone()
            assert struct.unpack_from('<I', cap, p)[0] == row[0]
            assert cap[p+52:p+64] == struct.pack('<3f', *row[6:9])
            assert struct.unpack_from('<I', cap, p+1022)[0] == row[12] == int(obj.get('LinkedTitanId'))
            assert cap[p+1635] == row[-1] == (obj.get('ThrowsLight') == 'True')
            entry = patch[row[12]]
            assert int(entry.get('UserNumber')) == expected[0] and row[-1] == expected[-1]
            assert row[6:9] == expected[1:4]
            line, addr = map(int, entry.get('DmxAddress').split('.')[1:])
            start = 298 + line * 550
            assert cap[p+1032:p+1048] == cap[start:start+16]
            assert struct.unpack_from('<H', cap, p+1030)[0] == addr + (line == 1)
        db.close()
        original.close()


if __name__ == '__main__':
    with zipfile.ZipFile(SOURCE) as source:
        files = {name: source.read(name) for name in source.namelist()}
    build(files)
    data = io.BytesIO()
    with zipfile.ZipFile(data, 'w', zipfile.ZIP_DEFLATED) as out:
        for name, content in files.items():
            out.writestr(name, content)
    verify(data)
    with OUTPUT.open('xb') as target:
        target.write(data.getvalue())
    print('Verified offline preview:', OUTPUT)
