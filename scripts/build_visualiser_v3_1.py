"""V3.1: align GTD Colour Raw DMX input with the full byte range, preview only."""
import io
import zipfile
import xml.etree.ElementTree as ET

from build_visualiser import connect
from build_visualiser_v3 import OUT as V3, read_modes, records

OUT = V3.with_name('xjc2_Visualiser_v3_1.d4z')
XML = """<Function ID="21" Name="Raw DMX" Display="'Raw DMX %.f',0~127" Dmx="0~255" """
# Titan 11.1 ControlInfo is binary XML. Max and MaxWheelCount need signed
# Int16 (0x8b), as in Gobo1 raw, instead of signed Int8 (0x89).
RAW = (b"Display\x99\x13'Raw DMX %.f',0~127_\rDisplayFormat\x99\x0bRaw DMX %.f"
       b"_\x06DmxMax\x8b\xff\x00_\x06DmxMin\x81_\tHasColour\x87_\x07InputId\x89\x15"
       b"_\x06Invert\x85_\x03Max\x89\x7f_\rMaxWheelCount\x89\x7f_\x03Min\x81")
FULL = RAW.replace(b'0~127', b'0~255').replace(b'\x89\x7f', b'\x8b\xff\x00')


def once(data, old, new):
    if data.count(old) != 1:
        raise ValueError('Unexpected V3 GTD personality or cache')
    return data.replace(old, new)


def update(files):
    fixed = XML.replace('0~127', '0~255')
    files['ServerFixtures.xml'] = once(files['ServerFixtures.xml'], XML.encode(), fixed.encode())
    raw = files['Show.d4b']
    db = connect(raw)
    personality, cache = db.execute(
        'SELECT p.Personality, d.ControlInfo FROM Personalities p JOIN DummyFixtures d '
        'ON p.FixtureTypeId=d.ModelId AND p.Version=d.PersonalityVersion '
        'WHERE d.Id=1849 AND d.ModelId=1848 AND p.Version=1').fetchone()
    db.execute('UPDATE Personalities SET Personality=? WHERE FixtureTypeId=1848 AND Version=1',
               (once(personality, XML, fixed),))
    db.execute('UPDATE DummyFixtures SET ControlInfo=? WHERE Id=1849', (once(cache, RAW, FULL),))
    db.commit()
    saved = db.serialize()
    db.close()
    files['Show.d4b'] = saved[:18] + raw[18:20] + saved[20:]


def verify(path):
    with zipfile.ZipFile(V3) as original, zipfile.ZipFile(path) as result:
        assert result.testzip() is None and original.namelist() == result.namelist()
        for name in original.namelist():
            if name not in ('Show.d4b', 'ServerFixtures.xml'):
                assert original.read(name) == result.read(name)
        old, db = [connect(f.read('Show.d4b')) for f in (original, result)]
        assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
        # Reverse only the intended changes in memory before comparing every table.
        xml = result.read('ServerFixtures.xml')
        fixed = XML.replace('0~127', '0~255')
        assert once(xml, fixed.encode(), XML.encode()) == original.read('ServerFixtures.xml')
        for data in (xml, db.execute('SELECT Personality FROM Personalities WHERE FixtureTypeId=1848').fetchone()[0]):
            fn = ET.fromstring(data).find('.//Attribute[@ID="Colour"]/Function[@ID="21"]')
            assert fn.get('Display') == "'Raw DMX %.f',0~255" and fn.get('Dmx') == '0~255'
        cache = db.execute('SELECT ControlInfo FROM DummyFixtures WHERE Id=1849').fetchone()[0]
        db.execute('UPDATE DummyFixtures SET ControlInfo=? WHERE Id=1849', (once(cache, FULL, RAW),))
        db.execute('UPDATE Personalities SET Personality=replace(Personality,?,?) WHERE FixtureTypeId=1848',
                   (fixed, XML))
        for table, in old.execute("SELECT name FROM sqlite_master WHERE type='table'"):
            query = 'SELECT * FROM [' + table + ']'
            assert old.execute(query).fetchall() == db.execute(query).fetchall(), table
        old.close()
        db.close()
        fx = ET.fromstring(result.read('Fixtures/Fixtures[Universe=1;Output=Dmx].xml'))
        assert not fx.findall('.//Control[@ID="Colour"]/Attribute/Value[@Function="21"]')
        heads = [item[47:] for item in records(result.read('CaptureShow.c2p'))[1] if item[5]==30]
        assert len(heads)==12
        for head in heads:
            cmds = read_modes(head,27049)[0][0][3][3]
            slots = {i:int(x) for lo,hi,x,_,func,*_ in cmds if func==31 for i in range(lo,hi+1)}
            assert slots == {i:min(15,1+i//8) for i in range(128)}
            assert slots[51]==7 and slots[102]==13


if __name__ == '__main__':
    with zipfile.ZipFile(V3) as source:
        files = {name:source.read(name) for name in source.namelist()}
    update(files)
    data = io.BytesIO()
    with zipfile.ZipFile(data,'w',zipfile.ZIP_DEFLATED) as dest:
        for name, blob in files.items():
            dest.writestr(name,blob)
    verify(data)
    with OUT.open('xb') as target:
        target.write(data.getvalue())
    print('Verified:', OUT)
