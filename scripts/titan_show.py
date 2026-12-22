"""Offline editor for archived Titan samples with a lowercase show.xml entry.

Only the two reference samples identified by DEMO and TEST can be edited.
The xjc2 production shows use a different layout and are not supported.
Python 3.9+, standard library."""
import argparse
import hashlib
import io
from decimal import Decimal
from pathlib import Path
import re
import sqlite3
import struct
import uuid
import xml.etree.ElementTree as ET
import zipfile

DEMO = '33c97327af98022781b121080aefb46edfc9e63414b99c32a4770e03bd0bfc26'
TEST = 'afc7db806adfcc82af96bec09bc94433d551e0e4fb6056814c132365ee596519'
TICKS = 10_000_000
TIME = struct.Struct('<iq')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inspect(archive):
    require(archive.testzip() is None, 'ZIP CRC error')
    root = ET.fromstring(archive.read('show.xml'))
    print('Show:', root.find('Show').attrib)
    locations = {}
    for handle in root.findall('.//cueListHandle'):
        locations.setdefault(handle.get('titanId'), []).extend(
            item.attrib for item in handle.findall('acwHandleLocation'))
    for playback in root.findall('.//Playback'):
        if playback.get('PlaybackType') != 'PlaybackTypeCueList':
            continue
        print('List:', playback.get('Id'), playback.get('Legend'),
              'user', playback.get('UserNumber'), locations.get(playback.get('Id')))
        for cue in playback.findall('Cue'):
            print(' ', {key: cue.get(key) for key in
                  ('Id','CueNumber','Legend','Trigger','Delay','Fade','LinkOffsetTime')})
    print('Fixture data:', [p for p in archive.namelist() if p.startswith('Fixtures/')])
    return root


def database_span(raw):
    start = raw.index(b'SQLite format 3\0')
    size = int.from_bytes(raw[start-8:start], 'little')
    require(start == 56 and size == 15785984, 'Unexpected sample database layout')
    return start, start + size


def make_offsets(starts):
    require(starts[0] == 0, 'Start at zero')
    offsets = [Decimal(0)] + [b-a-2 for a,b in zip(starts,starts[1:])]
    require(all(t.is_finite() and 0 <= t <= 86400 and t == t.quantize(Decimal('.001'))
                for t in offsets), 'Allow 2s per fade. Use millisecond precision.')
    return offsets


def edit(archive, offsets, folder, label):
    raw = archive.read('show.d4b')
    start, end = database_span(raw)
    path = folder / 'working.sqlite'
    path.write_bytes(raw[start:end])
    db = sqlite3.connect(path)
    try:
        with db:
            db.execute('UPDATE PlaybackCueLists SET Legend=?, StopOnFinalStep=1 WHERE Id=39784',
                       (label,))
            for index, seconds in enumerate(offsets):
                db.execute('UPDATE PlaybackCueListCue SET LinkOffsetTime=? WHERE Id=?',
                           (TIME.pack(0,int(seconds*TICKS)),39786+index))
        db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
    finally:
        db.close()
    data = path.read_bytes()
    require(len(data) == end-start, 'Database size changed')
    title = b'Titan 30s Test 001' if label == 'TEST 30s' else b'Titan Custom Cues1'
    tail = raw[end:]
    xml = archive.read('show.xml')
    for old in (b'Avolites Demo Show',b'Titan 30s Test 001'):
        require(len(old)==len(title), 'Title length mismatch')
        tail = tail.replace(old,title)
        xml = xml.replace(b'ShowName="'+old+b'"',b'ShowName="'+title+b'"')

    def change(match):
        tag = match.group()
        if tag.startswith(b'<Playback '):
            tag = re.sub(rb' Legend="[^"]*"',b' Legend="'+label.encode()+b'"',tag)
            return tag.replace(b'StopOnFinalStep="False"',b'StopOnFinalStep="True"')
        index = int(re.search(rb' CueNumber="(\d)"',tag)[1])-1
        value = format(offsets[index],'f').encode()
        return re.sub(rb' LinkOffsetTime="[^"]*"',b' LinkOffsetTime="'+value+b'"',tag)

    xml = re.sub(rb'<(?:Playback Id="39784"|Cue Id="3978[6-9]")[^>]*>',change,xml)
    return {'show.xml':xml, 'show.d4b':raw[:start]+data+tail}


def verify(result, source, offsets, folder, label):
    root = inspect(result)
    require(result.namelist()==source.namelist(),'Archive members changed')
    for name in source.namelist():
        if name not in ('show.xml','show.d4b'):
            require(result.read(name)==source.read(name),'Changed '+name)
    raw = result.read('show.d4b')
    start,end = database_span(raw)
    path = folder/'reopened.sqlite'
    path.write_bytes(raw[start:end])
    db = sqlite3.connect(path)
    try:
        require(db.execute('PRAGMA integrity_check').fetchall()==[('ok',)],'SQLite integrity')
        playback = root.find('.//Playback[@Id="39784"]')
        require(playback.get('Legend')==label and playback.get('StopOnFinalStep')=='True'
                and playback.get('GoOnFire')=='True','Playback options')
        row = db.execute('SELECT Legend,StopOnFinalStep,GoOnFire FROM PlaybackCueLists WHERE Id=39784').fetchone()
        require(row==(label,1,1),'Database playback options')
        cues = playback.findall('Cue')
        require(len(cues)==4,'Expected four cues')
        elapsed = Decimal(0)
        for cue,offset in zip(cues,offsets):
            row = db.execute('SELECT Legend,"Trigger",Delay,Fade,LinkOffsetTime FROM PlaybackCueListCue WHERE Id=? AND PlaybackId=39784',(cue.get('Id'),)).fetchone()
            require(row[:2]==(cue.get('Legend'),2) and cue.get('Trigger')=='LinkAfterPrevious','Trigger')
            for key,blob,seconds in zip(('Delay','Fade','LinkOffsetTime'),row[2:],(0,2,offset)):
                require(Decimal(cue.get(key))==seconds and TIME.unpack(blob)==(0,int(seconds*TICKS)),key)
            elapsed += offset
            print(elapsed,'s',cue.get('Legend'))
            elapsed += 2
        print('End of final fade:',elapsed,'s. Static checks only. Test in Titan.')
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--out',type=Path,help='Create a NEW d4z from a supported sample')
    parser.add_argument('--starts',nargs=4,type=Decimal,default=list(map(Decimal,[0,10,20,28])))
    args = parser.parse_args()
    content = args.source.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    print('SHA256',digest)
    with zipfile.ZipFile(io.BytesIO(content)) as source:
        if args.out is None:
            inspect(source)
            return
        require(digest in (DEMO,TEST),'Read-only for other shows. Inspect the actual project first.')
        require(args.out.suffix.lower()=='.d4z','Use .d4z')
        offsets = make_offsets(args.starts)
        label = 'TEST 30s' if offsets==[0,8,8,6] else 'TEST Custom'
        folder = args.out.parent / ('titan-' + uuid.uuid4().hex)
        folder.mkdir(mode=0o755)
        try:
            changes = edit(source,offsets,folder,label)
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED) as output:
                for name in source.namelist():
                    output.writestr(name,changes[name] if name in changes else source.read(name))
            with zipfile.ZipFile(buffer) as result:
                verify(result,source,offsets,folder,label)
            with args.out.open('xb') as dest:
                dest.write(buffer.getvalue())
            print(args.out)
        finally:
            for file in folder.iterdir():
                file.unlink()
            folder.rmdir()


if __name__=='__main__':
    main()
