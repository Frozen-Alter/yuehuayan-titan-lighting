"""Titan 10.1 experiment for the exact Titan30s sample only."""
from pathlib import Path
import hashlib, re, sqlite3, struct, uuid, zipfile
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parent
source=root/'Titan30s.d4z'
out=root/'Palette60.d4z'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='afc7db806adfcc82af96bec09bc94433d551e0e4fb6056814c132365ee596519'
assert not out.exists()
with zipfile.ZipFile(source) as archive:
    files={n:archive.read(n) for n in archive.namelist()}
raw=files['show.d4b']
start=raw.index(b'SQLite format 3\0')
size=int.from_bytes(raw[start-8:start],'little')
work=root/(uuid.uuid4().hex+'.sqlite')
work.write_bytes(raw[start:start+size])
db=sqlite3.connect(work)
db.row_factory=sqlite3.Row

def clone(table,where,**changes):
    rows=db.execute('SELECT * FROM '+table+' WHERE '+where).fetchall()
    assert len(rows)==1
    row=dict(rows[0])
    assert changes.keys()<=row.keys()
    row.update(changes)
    db.execute('INSERT INTO '+table+' VALUES ('+','.join('?' for _ in row)+')',list(row.values()))

def once(data,old,new):
    assert data.count(old)==1,(old,data.count(old))
    return data.replace(old,new)

def part(data,pattern):
    matches=re.findall(pattern,data,re.S)
    assert len(matches)==1,(pattern,len(matches))
    return matches[0]

def append_copy(data,original,copy):
    return once(data,original,original+b'\r\n'+copy)

def fixture_blob(cue):
    return db.execute('SELECT Data FROM FixtureCues WHERE FixtureId=1691 AND CueId=?',(cue,)).fetchone()[0]

def number(value):
    return struct.pack('<I',value)

with db:
    assert db.execute('SELECT max(Id) FROM IdPool').fetchone()[0]<46484
    user=struct.pack('<iii',1,999,0)
    assert not db.execute('SELECT Id FROM PlaybackPalettes WHERE UserNumber=?',(user,)).fetchone()
    clone('IdPool','Id=5358',Id=46484)
    clone('IdPool','Id=5359',Id=46485)
    clone('PlaybackPalettes','Id=5358',Id=46484,Legend='AI Blue',IconId=0,UserNumber=user)
    clone('PlaybackPaletteCue','Id=5359',Id=46485,PlaybackId=46484)
    clone('Handles','TitanId=5358',TitanId=46484,HandleIndex=27)
    for fixture,blob in db.execute('SELECT FixtureId,Data FROM FixtureCues WHERE CueId=5359').fetchall():
        assert blob[12:16]==number(5359)
        db.execute('INSERT INTO FixtureCues VALUES (?,?,?)',(fixture,46485,blob[:12]+number(46485)+blob[16:]))
    # Same fixture in adjacent cues. Only colour, preview swatch and cue ID differ.
    first,blue=fixture_blob(39786),fixture_blob(39787)
    assert [j for j,(a,b) in enumerate(zip(first,blue)) if a!=b]==[12,26,27,28,157,158,159,163,184,185,186,188,192,215,216,217,221]
    data=first[:16]+blue[16:]
    ref=number(5358)+number(5359)
    assert data.count(ref)==3
    data=data.replace(ref,number(46484)+number(46485))
    dim=bytes.fromhex('100001000101')
    data=once(data,dim+struct.pack('<f',100),dim+struct.pack('<f',60))
    db.execute('UPDATE FixtureCues SET Data=? WHERE FixtureId=1691 AND CueId=39786',(data,))
    print('Fixture user number bytes',db.execute('SELECT hex(UserNumber) FROM Fixtures WHERE Id=1691').fetchone()[0])
db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
db.close()
newdb=work.read_bytes()
assert len(newdb)==size
title=b'Titan Palette Test'
files['show.d4b']=raw[:start]+newdb+once(raw[start+size:],b'Titan 30s Test 001',title)
xml=once(files['show.xml'],b'Titan 30s Test 001',title)
for kind,newid in [(b'Playback',b'46484'),(b'Cue',b'46485')]:
    ids=part(xml,b'<Entity Type="'+kind+b'" Ids="[^"]+')
    xml=once(xml,ids,ids+b','+newid)
old=part(xml,b'<Playback Id="5358" .*?</Playback>')
new=once(old,b'Id="5358" IconId="5360" UserNumber="10"',b'Id="46484" Legend="AI Blue" UserNumber="999"')
new=once(new,b'Id="5359" PlaybackId="5358"',b'Id="46485" PlaybackId="46484"')
xml=append_copy(xml,old,new)
old=part(xml,b'<handle>\\s*<paletteHandle titanId="5358">.*?</handle>')
xml=append_copy(xml,old,old.replace(b'5358',b'46484').replace(b'index="9"',b'index="27"'))
files['show.xml']=xml
shared=files['GlobalSharedFixtures.xml']
entries=re.findall(rb'<map cueId="5359" [^>]+/>|<Cue id="5359" .*?</Cue>',shared,re.S)
assert len(entries)==3
for entry in entries:
    shared=append_copy(shared,entry,entry.replace(b'="5359"',b'="46485"'))
files['GlobalSharedFixtures.xml']=shared
path='Fixtures/Fixtures[Universe=1;Output=Dmx].xml'
fixture=part(files[path],b'<Fixture Id="1691">.*?</Fixture>')
first=part(fixture,b'<Cue id="39786" .*?</Cue>')
blue=part(fixture,b'<Cue id="39787" .*?</Cue>')
updated=once(first,b'FFFF3211',b'FF153EFF')
for channel in (b'Red',b'Green',b'Blue'):
    pattern=b'<Control ID="'+channel+b'" .*?</Control>'
    updated=once(updated,part(first,pattern),part(blue,pattern).replace(b'5358.5359',b'46484.46485'))
dim=part(updated,b'<Control ID="Dimmer" .*?</Control>')
updated=once(updated,dim,once(dim,b'100.000',b'60.000'))
files[path]=once(files[path],fixture,once(fixture,first,updated))
import io
buffer=io.BytesIO()
with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED) as dest:
    for name,content in files.items():
        dest.writestr(name,content)
with zipfile.ZipFile(buffer) as check:
    assert check.testzip() is None
    show=ET.fromstring(check.read('show.xml'))
    assert show.find('.//Playback[@Id="46484"]').get('Legend')=='AI Blue'
    assert show.find('.//paletteHandle[@titanId="46484"]')[0].get('index')=='27'
    assert len(ET.fromstring(check.read('GlobalSharedFixtures.xml')).findall('.//Cue[@id="46485"]'))==2
    cue=ET.fromstring(check.read(path)).find('.//Fixture[@Id="1691"]//Cue[@id="39786"]')
    for key in ('Dimmer','Red','Green','Blue'):
        attr=cue.find('./Control[@ID="'+key+'"]/Attribute')
        print(key,attr.attrib)
        assert attr.get('Range')=='60.000' if key=='Dimmer' else attr.get('PaletteId')=='46484.46485'
    work.write_bytes(check.read('show.d4b')[start:start+size])
db=sqlite3.connect(work)
assert db.execute('pragma integrity_check').fetchone()==('ok',)
assert db.execute('select count(*) from FixtureCues where CueId=46485').fetchone()==(2,)
assert fixture_blob(39786)==data
assert struct.unpack_from('<f',data,70)[0]==60
db.close()
work.unlink()
with out.open('xb') as dest:
    dest.write(buffer.getvalue())
print(out.name)
