"""Titan 11.1 preview only. Build a 15-channel moving head in the V2 scene."""
import base64
from hashlib import sha256
import io
import math
import re
import struct
import zipfile
import zlib
import xml.etree.ElementTree as ET

from build_visualiser import ROOT, connect, guid
from build_visualiser_v2 import LIB, OUTPUT as V2, TAG, records, verify as verify_v2

OUT = V2.with_name('xjc2_Visualiser_v3.d4z')
DEMO = ROOT.parent / 'yuehuayan-titan-lighting-archive/references/Avolites Demo Show.d4z'
GTD = LIB / 'GTD/Moving Heads/230 II Beam.c2o'
SCENE_SHA = 'fe7f485fae6ab1a0d4abd91769b0f5086f4539ad918acd2d83c2f11f2e9b95c1'
DEMO_SHA = '6dc5adba867e6c1167dd0a2b6941e49a06b6e98e0800ca4edc501638e6ed4cd4'
GTD_SHA = '6b9134eded341ec195ff69c633538b99ba5594324e940312ff8cf5305c3d23d5'
# The D4 colour names and slot order take precedence over the II Beam library.
COLOURS = [
    ('Red','ff0911'), ('Amber','ff870e'), ('Blue','153cff'), ('Light Green','95ff62'),
    ('Pink','ff6699'), ('Yellow','ffea00'), ('Cyan','00faff'), ('Green','00de28'),
    ('Magenta','ef00d4'), ('Light Magenta','ff87ef'), ('Purple','8134ff'),
    ('CTO1','ffdeac'), ('CTO2','ffb16d'), ('CTB','accaff')]
GOBOS = ['Flower', 'Ring', 'Dots', 'Star', 'Slats', 'Cross', 'Grid', 'Fan',
         'Diamond', 'Triple', 'Spiral', 'Double ring', 'Spark', 'Petals',
         'Squares', 'Dashes', 'Pinhole']
DMX = ['Shutter','Dimmer','Dimmer','Colour','Gobo1','Focus','Prism','Prism_Rot',
       'Frost','Pan','Pan','Tilt','Tilt','PT_Speed','Control']


def uint(n):
    return struct.pack('<I', n)


def number(buf, at):
    return struct.unpack_from('<I', buf, at)[0]


def string(s):
    data = s.encode('ascii')
    return uint(len(data)+1) + data


def key(label):
    return guid('v3-' + str(label))


def library(data):
    """Read a length-prefixed Capture lighting library tree, preserving repeated fields."""
    def node(pos):
        end = data.index(0, pos)
        name = data[pos:end].decode('ascii')
        size = number(data, end+1)
        pos = end+5
        value = data[pos:pos+size]
        pos += size
        count = number(data, pos)
        pos += 4
        children = {}
        for _ in range(count):
            tag, obj, pos = node(pos)
            children.setdefault(tag, []).append(obj)
        return name, children or value, pos
    name, root, pos = node(4)
    assert name == 'LightingFixture' and pos == len(data) == number(data, 0)
    return root


def get(obj, name):
    return obj[name][0]


def label(obj):
    return get(obj, 'Name').decode('utf-16le').rstrip('\0')


def standard_mode(model):
    mode = get(get(model, 'FixtureDMXController'), 'Mode')
    assert label(mode) == 'Standard Mode' and len(mode['Parameter']) == 15
    data = bytearray(uint(1) + key('mode') + string('Standard 15CH') + uint(15))
    for channel, param in enumerate(mode['Parameter'], 1):
        cmds = list(param.get('Cmd', []))
        if channel == 9:  # GTD site profile: frost starts at 32, not 128.
            cmds = [struct.pack('<HH', 0, 31) + cmds[0][4:],
                    struct.pack('<HH', 32, 255) + cmds[1][4:]]
        assert all(len(cmd) == 19 for cmd in cmds)
        data.extend(string(label(param)) + get(param, 'Type')[:1] + get(param, 'OSBPI'))
        data.extend(uint(len(cmds)) + b''.join(cmds))
    return bytes(data)


def masks():
    """Original black/white aperture textures, no manufacturer pattern artwork."""
    def chunk(tag, body):
        return struct.pack('>I', len(body)) + tag + body + struct.pack('>I', zlib.crc32(tag+body))

    size = 128
    pixels = [bytearray() for _ in range(18)]
    for j in range(size):
        for row in pixels:
            row.append(0)
        for i in range(size):
            x, y = (i-63.5)/64, (j-63.5)/64
            r, a = math.hypot(x,y), math.atan2(y,x)
            def dots(n, radius, width):
                return r*r + radius**2 - 2*r*radius*math.cos(math.remainder(a, 2*math.pi/n)) < width**2
            shapes = (
                dots(8,.62,.19) or r<.13, .64<r<.77, dots(12,.72,.095) or dots(6,.36,.095),
                r<.52+.31*math.cos(5*a), abs(x*5-round(x*5))<.18,
                min(abs(x),abs(y))<.095, min(abs(x*4-round(x*4)),abs(y*4-round(y*4)))<.09,
                r>.15 and math.cos(10*a)>.36, .55<abs(x)+abs(y)<.81, dots(3,.49,.27),
                math.cos(3*a+13*r)>.44, .33<r<.45 or .7<r<.8, r<.23+.6*math.cos(4*a)**10,
                .16<r<.52+.34*math.cos(6*a), (math.floor(5*x)+math.floor(5*y))%2==0,
                .52<r<.85 and math.sin(16*a)>0, r<.17, dots(8,.65,.18))
            for row, lit in zip(pixels, shapes, strict=True):
                row.extend(b'\xff'*3 if lit and r<.94 else bytes(3))
    header = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB',size,size,8,2,0,0,0))
    return [header + chunk(b'IDAT', zlib.compress(row,9)) + chunk(b'IEND', b'') for row in pixels]


def wheel_data(model, images, first, physical):
    data = bytearray(uint(3))
    for index, wheel in enumerate(model['FixtureWheel']):
        name = label(get(wheel, 'FrameList'))
        data.extend(b''.join(get(wheel,k) for k in ('Type','MinTime','MaxTime','MinFrameTime','MaxFrameTime')))
        slots = [COLOURS, [(s,None) for s in GOBOS], [('Eight facet',None)]][index]
        count = uint(len(slots)+1)
        data.extend(b'\1' + key(name)*2 + count + string('YHY') + string(name) + count + b'\2')
        for i, (title, colour) in enumerate(slots):
            # Filters have individual instances. Image resources are defined once per project.
            ident = key(title)
            instance = key((physical,title)) if colour else ident
            data.extend(bytes([0 if colour else 1]) + instance + ident + struct.pack('<III',3000,1,1))
            data.extend(string('YHY') + string('') + string(title) + string('')*2)
            if colour:
                data.extend(bytes.fromhex(colour) + bytes(9))
            else:
                data.extend(uint(18 if index==2 else 0) + b'\1')
                img_id = key('mask-' + title)
                if first:
                    png = images[17 if index==2 else i]
                    data.extend(b'\0' + uint(1) + img_id + b'\0' + uint(len(png)) + png)
                else:
                    data.extend(b'\1' + img_id)
                data.extend(string('Prism' if index==2 else 'Abstract'))
    return bytes(data)


def beam_template(model):
    # Retain a known working 11.1 articulated housing from the bundled demo.
    # Only its mesh, transforms and object framing are needed. Do not use its DMX modes.
    with zipfile.ZipFile(DEMO) as demo:
        scene = demo.read('CaptureShow.c2p')
    if sha256(scene).hexdigest() != DEMO_SHA:
        raise ValueError('Unsupported demo revision')
    pos = [m.end() for m in re.finditer(TAG,scene)]
    body = bytearray(scene[pos[140]:pos[141]-47])
    assert body[343:351] == b'MMX Spot' and len(body) == 207324
    body[303:319] = key('model')
    body[335:339] = b'YHY3'
    body[343:351] = b'230 BEAM'
    body[368:376] = b'230 BEAM'
    # Only mode index 0. Load pan/tilt ranges, trims, polarity and nominal speeds.
    motion = bytearray(uint(0) + get(model,'CellCount'))
    for name in ('PanRange','TiltRange','PitchRange','PanTrim','TiltTrim','PanInverse',
                 'TiltInverse','PitchInverse','PanMinTime','TiltMinTime','PitchMinTime',
                 'MinStrobeFrequency','MaxStrobeFrequency','MinStrobeDuration','MaxStrobeDuration'):
        motion.extend(get(model,name)[:1 if name.endswith('Inverse') else 4])
    assert len(motion)==59
    body[47594:47653] = motion
    source = get(model,'LightSource')
    body[47957:47965] = get(source,'ColorTemperature') + get(source,'LampTechnology')
    optic = get(source,'Optics')
    body[48001:48017] = get(optic,'LibraryIdentifier')
    lens = get(optic,'Rating')
    for end in ('Min','Max'):
        lens += get(optic,end+'FieldAngle') + get(optic,end+'FieldLumen') + b'\0'
    # Replace the variable-angle photometric tables by the fixed 4 degree GTD lens.
    assert wheel_offset(body,48034)==49556
    return (body[:27049] + standard_mode(model) + body[47594:48034]
            + lens + body[49552:49556], body[-380:])


def wheel_offset(data, rating):
    """Skip both IES tables, including their vector lengths, then the optic selection."""
    p = rating + 4
    for _ in range(2):
        p += 9
        if data[p-1]:
            assert number(data,p)==67
            p += 4
            for _ in range(3):
                p += 4 + number(data,p)
    return p+4


def patch(server):
    root = ET.fromstring(server)
    fixture, = [e for e in root.iter('FixtureType') if e.get('Model','').startswith('GTD-230 BEAM')]
    mapping = {int(s):e.get('ID') for e in fixture.findall('.//Mode/Include/Attribute')
               for s in e.get('ChannelOffset').split(',')}
    assert [mapping[i] for i in range(1,16)] == DMX
    return {int(e.get('Id')):(int(e.get('UserNumber')),int(e.get('DmxAddress').split('.')[2]))
            for e in root.iter('Fixture') if e.get('ModelId') == fixture.get('Id')}


def build(files, images):
    old = files['CaptureShow.c2p']
    gtd = GTD.read_bytes()
    if sha256(old).hexdigest()!=SCENE_SHA or sha256(gtd).hexdigest()!=GTD_SHA:
        raise ValueError('Expected verified V2 and Titan 11.1 GTD 230 II Beam template')
    model = library(gtd)
    body, end = beam_template(model)
    links = patch(files['ServerFixtures.xml'])
    header, items, tail = records(old)
    first = True
    for i, item in enumerate(items):
        if item[5] != 10 or item[47+1032:47+1048] != header[848:864]:
            continue
        link = number(item,47+1022)
        user, address = links[link]
        assert address == 15*(user-26)
        physical = number(item,47)
        wheels = wheel_data(model, images, first, physical)
        first = False
        prefix = bytearray(item[:47])
        prefix[5:9] = uint(30)
        obj = bytearray(body + wheels + end)
        obj[:68] = item[47:47+68]
        # V2 single-channel proxy pointed to the intensity byte. Full mode starts at shutter.
        struct.pack_into('<IIH16s',obj,27023,link,1,address,header[848:864])
        obj[-273] = item[-273]
        items[i] = prefix + obj
    data = bytearray(header + b''.join(items) + tail)
    struct.pack_into('<I',data,0,len(data))
    files['CaptureShow.c2p'] = bytes(data)
    raw = files['Show.d4b']
    db = connect(raw)
    assert db.execute('SELECT BinaryFile FROM Files WHERE FileId=1').fetchone() == (old,)
    db.execute('UPDATE Files SET BinaryFile=? WHERE FileId=1',(data,))
    db.commit()
    saved = db.serialize()
    files['Show.d4b'] = saved[:18]+raw[18:20]+saved[20:]
    db.close()


def read_string(data, p):
    size = number(data,p)-1
    assert 0 <= size < 256
    return data[p+4:p+4+size].decode('ascii'), p+4+size


def read_modes(data, p):
    modes = []
    count = number(data,p)
    p += 4
    for _ in range(count):
        name, p = read_string(data,p+16)
        channels = []
        n = number(data,p)
        p += 4
        for _ in range(n):
            label, p = read_string(data,p)
            typ, pair, nc = struct.unpack_from('<BHI',data,p)
            p += 7
            cmds = [struct.unpack_from('<HHffHHBH',data,p+j*19) for j in range(nc)]
            p += nc*19
            channels.append((label,typ,pair,cmds))
        modes.append(channels)
    return modes,p


def read_wheels(data, p, textures):
    count = number(data,p)
    p += 4
    wheels = []
    for _ in range(count):
        assert data[p+20]==1
        p += 53
        n = number(data,p)
        make,p = read_string(data,p+4)
        name,p = read_string(data,p)
        assert n==number(data,p)
        p += 4
        frames = []
        for _ in range(n):
            kind = data[p]
            p += 1
            if kind==2:
                frames.append('Open')
                continue
            assert kind in (0,1)
            p += 44
            fields = []
            for _ in range(5):
                field,p = read_string(data,p)
                fields.append(field)
            if not kind:
                frames.append((fields[2],data[p:p+3].hex()))
                p += 12
                continue
            p += 4
            assert data[p]==1
            ref = data[p+1]
            p += 2
            if not ref:
                assert number(data,p)==1
                ident = data[p+4:p+20]
                size = number(data,p+21)
                p += 25
                assert data[p:p+8]==b'\x89PNG\r\n\x1a\n'
                textures[ident] = data[p:p+size]
                p += size
            else:
                ident = data[p:p+16]
                assert ident in textures
                p += 16
            tag,p = read_string(data,p)
            frames.append((fields[2],ident))
        wheels.append(frames)
    return wheels,p


def check_mode(mode):
    assert len(mode)==15
    for ch, func in ((2,1),(10,10),(12,11)):
        _,typ,pair,commands = mode[ch-1]
        assert (typ,pair)==(1,ch) and mode[ch][1:3]==(2,ch-1)
        assert commands[0][:5]==(0,65535,0.,1.,func)
    for ch, ranges in [(4,[(8*i,8*i+7) for i in range(14)]+[(112,127)]),
                       (5,[(0,8)]+[(9+i*2,10+i*2) for i in range(17)])]:
        slots = [(a,b,x) for a,b,x,y,func,*_ in mode[ch-1][3] if func==31]
        assert slots[:len(ranges)]==[(a,b,i+1) for i,(a,b) in enumerate(ranges)]
    assert not mode[14][3]  # no hardware command handling in the preview


def verify(path, images):
    with zipfile.ZipFile(V2) as src, zipfile.ZipFile(path) as dest:
        assert dest.testzip() is None and src.namelist()==dest.namelist()
        for name in src.namelist():
            if name not in ('Show.d4b','CaptureShow.c2p'):
                assert src.read(name)==dest.read(name)
        cap = dest.read('CaptureShow.c2p')
        assert len(cap)==number(cap,0)
        db, old = [connect(f.read('Show.d4b')) for f in (dest,src)]
        assert db.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
        assert db.execute('SELECT BinaryFile FROM Files WHERE FileId=1').fetchone()==(cap,)
        for table, in old.execute("SELECT name FROM sqlite_master WHERE type='table'"):
            query = 'SELECT * FROM ['+table+']' + (' WHERE FileId<>1' if table=='Files' else '')
            assert db.execute(query).fetchall()==old.execute(query).fetchall(),table
        db.close()
        old.close()
        head,items,tail = records(cap)
        prev,original,end = records(src.read('CaptureShow.c2p'))
        assert head[4:]==prev[4:] and tail==end
        links = patch(dest.read('ServerFixtures.xml'))
        assert len(links)==12
        textures, active = {},set()
        for item,base in zip(items,original,strict=True):
            if number(item,5)!=30:
                assert base==item
                continue
            obj = item[47:]
            link,count,addr,line = struct.unpack_from('<IIH16s',obj,27023)
            user,expected = links.pop(link)
            assert count==1 and addr==expected and line==head[848:864]
            assert obj[:68]==base[47:115] and obj[-273]==base[-273]
            if obj[-273]:
                active.add(user)
            modes,p = read_modes(obj,27049)
            assert len(modes)==1 and struct.unpack_from('<IIff',obj,p)==(0,1,540.,270.)
            check_mode(modes[0])
            assert struct.unpack_from('<f',obj,p+444)[0]==4.
            wheels,p = read_wheels(obj,wheel_offset(obj,p+440),textures)
            assert len(obj)-p==380 and list(map(len,wheels))==[15,18,2]
            assert wheels[0][1:]==COLOURS and [x[0] for x in wheels[1][1:]]==GOBOS
            assert [textures[x[1]] for x in wheels[1][1:]+wheels[2][1:]]==images
        assert not links and active=={31,32,34,36} and len(set(textures.values()))==18


def chart(images):
    top = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<title>月华宴 · V3 光束灯档位</title><style>
body{background:#0d131e;color:#eff5ff;font:16px/1.65 "Microsoft YaHei",sans-serif;max-width:1100px;margin:3em auto;padding:0 3%}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(136px,1fr));gap:10px}
div{text-align:center;background:#1b2535;padding:13px 6px;border-radius:9px}
img,i{display:block;width:76px;height:76px;border-radius:50%;margin:0 auto 9px}
small,p{color:#b4c7db}h2{margin-top:1.7em}</style>
<small>YHYVisV3　/　GTD-230 BEAM　/　15 CH</small><h1>光束灯档位核对</h1>
<p>按单灯相对通道列出 DMX 值。预演采用替代图案与近似颜色，现场以逐档核对为准。先打开快门并提高亮度，测试图案时关闭棱镜、雾化，调整焦点。</p>
<h2>CH 4　色轮</h2><p>0–7 为白光。现场灯库的浅绿从 34 开始，预演把未标注的 32–33 并入浅绿。</p><section>"""
    for i,(title,colour) in enumerate(COLOURS,1):
        top += f'<div><i style="background:#{colour}"></i>{title}<br><small>{8*i}–{127 if i==14 else 8*i+7}</small></div>'
    top += '</section><h2>CH 5　固定图案</h2><p>0–8 为空档。以下是写入 Capture 的替代遮片，黑色部分遮光。</p><section>'
    for i,title in enumerate(GOBOS):
        src = base64.b64encode(images[i]).decode()
        top += f'<div><img alt="{title}" src="data:image/png;base64,{src}">{i+1} · {title}<br><small>{9+2*i}–{10+2*i}</small></div>'
    return top+'</section></html>'


if __name__ == '__main__':
    verify_v2(V2)
    with zipfile.ZipFile(V2) as source:
        files = {name:source.read(name) for name in source.namelist()}
    images = masks()
    build(files,images)
    result = io.BytesIO()
    with zipfile.ZipFile(result,'w',zipfile.ZIP_DEFLATED) as target:
        for name,data in files.items():
            target.writestr(name,data)
    verify(result,images)
    with OUT.open('xb') as output:
        output.write(result.getvalue())
    OUT.with_suffix('.html').write_text(chart(images),'utf8')
    print('Verified 12 moving heads, 4 enabled, 14 colours and 17 gobo slots:', OUT)
