"""xjc2 (Titan 11.1) palette generator — Stage 1.
Creates intensity palettes for dimmer fixture 71 and colour palettes for 33 Dovefen DF354-B pars.
Input: 'xjc2 [Initial Version].d4z' (SHA256 checked). Output refuses to overwrite.
"""
import hashlib, io, re, sqlite3, struct, uuid, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

script_dir = Path(__file__).resolve().parent
root = script_dir.parent
SOURCE = root / 'shows' / 'xjc2 [Initial Version].d4z'
OUT = root / 'shows' / 'xjc2_Palettes_v1.d4z'
EXPECT = '736a6dd51332bb05b28d86e488c7a30ce543af46f111fad660b15eca152c3946'
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == EXPECT
assert not OUT.exists()

with zipfile.ZipFile(SOURCE) as z:
    files = {n: z.read(n) for n in z.namelist()}

work = script_dir / (uuid.uuid4().hex + '.sqlite')
work.write_bytes(files['Show.d4b'])
db = sqlite3.connect(work)
db.row_factory = sqlite3.Row

ID_START = 90001
DIM_FIX = 12922                      # fixture user 71, Generic Dimmer
PARS = [r[0] for r in db.execute('SELECT Id FROM Fixtures WHERE ModelId=1814 ORDER BY Id')]
assert len(PARS) == 33
TEMPLATE_CUE = 1895                  # every target fixture has this cue blob

# ---- palette definitions -------------------------------------------------
# dimmer palettes: fixture 71, Dimmer percent at blob offset 36
# colour palettes: 33 pars, Dimmer raw 0-255 @40, R@98 G@127 B@156 W@185 (percent)
PALETTES = [
    # (name, group, fixtures, values dict attr->float, dimmer_raw)
    ('F0 面光灭',   'Beams', [DIM_FIX], {'Dimmer': 0.0}),
    ('F50 面光半亮', 'Beams', [DIM_FIX], {'Dimmer': 50.0}),
    ('F100 面光全开','Beams', [DIM_FIX], {'Dimmer': 100.0}),
    ('T白30',  'Colours', PARS, {'Dimmer': 76.5,  'Red': 0, 'Green': 0, 'Blue': 0, 'White': 100}),
    ('T白60',  'Colours', PARS, {'Dimmer': 153.0, 'Red': 0, 'Green': 0, 'Blue': 0, 'White': 100}),
    ('T白100', 'Colours', PARS, {'Dimmer': 255.0, 'Red': 0, 'Green': 0, 'Blue': 0, 'White': 100}),
    ('T红100', 'Colours', PARS, {'Dimmer': 255.0, 'Red': 100, 'Green': 0, 'Blue': 0, 'White': 0}),
    ('T蓝40',  'Colours', PARS, {'Dimmer': 102.0, 'Red': 0, 'Green': 0, 'Blue': 100, 'White': 0}),
    ('T蓝亮',  'Colours', PARS, {'Dimmer': 127.5, 'Red': 0, 'Green': 0, 'Blue': 100, 'White': 0}),
    ('T粉100', 'Colours', PARS, {'Dimmer': 255.0, 'Red': 100, 'Green': 0, 'Blue': 100, 'White': 0}),
    ('T橙60',  'Colours', PARS, {'Dimmer': 153.0, 'Red': 100, 'Green': 50, 'Blue': 0, 'White': 0}),
    ('T紫',    'Colours', PARS, {'Dimmer': 255.0, 'Red': 50, 'Green': 0, 'Blue': 100, 'White': 0}),
    ('T青100', 'Colours', PARS, {'Dimmer': 255.0, 'Red': 0, 'Green': 100, 'Blue': 100, 'White': 0}),
]
# blob attribute offsets
PAR_OFF = {'Dimmer': 40, 'Shutter': 69, 'Red': 98, 'Green': 127, 'Blue': 156, 'White': 185}
DIM_OFF = 36

def clone_row(table, where, **changes):
    row = dict(db.execute('SELECT * FROM ' + table + ' WHERE ' + where).fetchone())
    assert changes.keys() <= row.keys(), (table, changes.keys() - row.keys())
    row.update(changes)
    db.execute('INSERT INTO ' + table + ' VALUES (' + ','.join('?' * len(row)) + ')', list(row.values()))
    return row

def user_pack(n):
    return struct.pack('<iii', 1, n, 0)

f32 = lambda v: struct.pack('<f', v)
u32 = lambda v: struct.pack('<I', v)

def fmt(v):
    return ('%.3f' % v).rstrip('0').rstrip('.') if False else '%.3f' % v

created = []          # (playback_id, cue_id, name, group, index)
next_id = ID_START
user_no = 1001
handle_idx = {'Beams': 0, 'Colours': 0}

with db:
    assert db.execute('SELECT max(Id) FROM IdPool').fetchone()[0] < ID_START
    pb_template = db.execute('SELECT * FROM PlaybackPalettes WHERE Id=4361').fetchone()
    pc_template = db.execute('SELECT * FROM PlaybackPaletteCue WHERE Id=4362').fetchone()
    hd_template = db.execute('SELECT * FROM Handles WHERE TitanId=4361').fetchone()

    for name, group, fixids, values in PALETTES:
        pid, cid = next_id, next_id + 1
        next_id += 2
        assert not db.execute('SELECT 1 FROM IdPool WHERE Id=?', (pid,)).fetchone()
        db.execute('INSERT INTO IdPool VALUES (?,?,?)', (pid, None, 1))
        db.execute('INSERT INTO IdPool VALUES (?,?,?)', (cid, None, 13))
        # playback palette
        row = dict(pb_template)
        row.update(Id=pid, Legend=name, UserNumber=user_pack(user_no))
        user_no += 1
        db.execute('INSERT INTO PlaybackPalettes VALUES (' + ','.join('?' * len(row)) + ')', list(row.values()))
        # palette cue
        fo = b''.join(struct.pack('<IfffI', fid, 0.0, float(seq), -1.0, 0)
                      for seq, fid in enumerate(fixids))
        row = dict(pc_template)
        row.update(Id=cid, PlaybackId=pid, FixtureOrder=fo)
        db.execute('INSERT INTO PlaybackPaletteCue VALUES (' + ','.join('?' * len(row)) + ')', list(row.values()))
        # handle
        row = dict(hd_template)
        idx = handle_idx[group]
        handle_idx[group] += 1
        row.update(TitanId=pid, HandleGroup=group,
                   Page=0, HandleIndex=idx, Type='paletteHandle')
        db.execute('INSERT INTO Handles VALUES (' + ','.join('?' * len(row)) + ')', list(row.values()))
        # fixture cue blobs
        for fid in fixids:
            blob = bytearray(db.execute('SELECT Data FROM FixtureCues WHERE FixtureId=? AND CueId=?',
                                        (fid, TEMPLATE_CUE)).fetchone()[0])
            assert blob[12:16] == u32(TEMPLATE_CUE)
            blob[12:16] = u32(cid)
            if fid == DIM_FIX:
                assert len(blob) == 58
                blob[DIM_OFF:DIM_OFF + 4] = f32(values['Dimmer'])
            else:
                assert len(blob) == 265
                for attr, off in PAR_OFF.items():
                    if attr in values:
                        blob[off:off + 4] = f32(values[attr])
            db.execute('INSERT INTO FixtureCues VALUES (?,?,?)', (fid, cid, bytes(blob)))
        created.append((pid, cid, name, group, fixids, values))
db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
db.close()
newdb = work.read_bytes()
files['Show.d4b'] = newdb

# ---- Show.xml --------------------------------------------------------------
xml = files['Show.xml']
xml = xml.replace(b'\xef\xbb\xbf', b'', 1)          # handle BOM uniformly at re-pack
text = xml.decode('utf-8')

# Entity ID pools
for kind, ids in [('Playback', [c[0] for c in created]), ('Cue', [c[1] for c in created])]:
    m = re.search(r'<Entity Type="%s" Ids="([^"]*)"' % kind, text)
    pool = m.group(1)
    text = text.replace(m.group(0), '<Entity Type="%s" Ids="%s%s"' % (kind, pool, ',' + ','.join(map(str, ids))), 1)

# Playback elements (clone structure of palette 4361)
tpl_pb = re.search(r'<Playback Id="4361".*?</Playback>', text, re.S).group(0)
tpl_hd = re.search(r'<handle><paletteHandle titanId="5007">.*?</paletteHandle></handle>', text, re.S).group(0)
new_pbs, new_hds = [], []
for pid, cid, name, group, fixids, values in created:
    fl = ''.join('<FixtureLocation id="%d" x="%d" y="-1" />' % (f, i) for i, f in enumerate(fixids))
    pb = tpl_pb
    pb = pb.replace('Id="4361" UserNumber="1"', 'Id="%d" Legend="%s" UserNumber="%d"' % (pid, name, 1001 + [c[0] for c in created].index(pid)), 1)
    pb = pb.replace('<Cue Id="4362" PlaybackId="4361"', '<Cue Id="%d" PlaybackId="%d"' % (cid, pid), 1)
    pb = re.sub(r'<FixtureLocations>.*?</FixtureLocations>',
                '<FixtureLocations>' + fl + '</FixtureLocations>', pb, flags=re.S)
    new_pbs.append(pb)
    hd = tpl_hd.replace('titanId="5007"', 'titanId="%d"' % pid)
    hd = hd.replace('group="Positions" page="0" index="1"', 'group="%s" page="0" index="%d"' % (group, created.index((pid, cid, name, group, fixids, values)) - (3 if group == 'Colours' else 0)))
    new_hds.append(hd)
anchor = re.search(r'<Playback Id="4361".*?</Playback>', text, re.S).group(0)
text = text.replace(anchor, anchor + ''.join(new_pbs), 1)
anchor_hd = tpl_hd
text = text.replace(anchor_hd, anchor_hd + ''.join(new_hds), 1)
files['Show.xml'] = b'\xef\xbb\xbf' + text.encode('utf-8')

# ---- Fixtures XML ----------------------------------------------------------
fx_path = 'Fixtures/Fixtures[Universe=0;Output=Dmx].xml'
fx = files[fx_path].decode('utf-8-sig') if files[fx_path].startswith(b'\xef\xbb\xbf') else files[fx_path].decode('utf-8')
bom = files[fx_path].startswith(b'\xef\xbb\xbf')

def patch_fixture_cues(fx, fid):
    m = re.search(r'<Fixture Id="%d">(.*?)</Fixture>' % fid, fx, re.S)
    body = m.group(1)
    tpl = re.search(r'<Cue id="%d".*?</Cue>' % TEMPLATE_CUE, body, re.S)
    assert tpl, ('no template cue', fid)
    tpl = tpl.group(0)
    inserts = ''
    for pid, cid, name, group, fixids, values in created:
        if fid not in fixids:
            continue
        cue = tpl.replace('<Cue id="%d"' % TEMPLATE_CUE, '<Cue id="%d"' % cid, 1)
        cue = cue.replace('ControlGroup="I"', 'ControlGroup="%s"' % ('I' if fid == DIM_FIX else 'C'))
        cue = cue.replace('CueType="PlaybackTypeCue"', 'CueType="PlaybackTypePalette"')
        cue = cue.replace('Source="SourcePlayback"', 'Source="SourcePalette"')
        for attr, val in values.items():
            pat = re.compile(r'(<Control ID="%s"[^>]*><Attribute><Value[^>]*Range=")[^"]*(")' % attr)
            cue = pat.sub(lambda mm: mm.group(1) + ('%.3f' % val) + mm.group(2), cue)
        inserts += cue
    return fx.replace(m.group(0), '<Fixture Id="%d">%s%s</Fixture>' % (fid, body, inserts), 1)

for fid in {f for c in created for f in c[4]}:
    fx = patch_fixture_cues(fx, fid)
files[fx_path] = (b'\xef\xbb\xbf' + fx.encode('utf-8')) if bom else fx.encode('utf-8')

# ---- repack & verify -------------------------------------------------------
buffer = io.BytesIO()
with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as dest:
    for name, content in files.items():
        dest.writestr(name, content)

with zipfile.ZipFile(buffer) as check:
    assert check.testzip() is None
    show = ET.fromstring(check.read('Show.xml'))
    for pid, cid, name, group, fixids, values in created:
        pb = show.find('.//Playback[@Id="%d"]' % pid)
        assert pb is not None and pb.get('Legend') == name, name
        hd = show.find('.//paletteHandle[@titanId="%d"]' % pid)
        assert hd is not None, name
    fxx = ET.fromstring(check.read(fx_path))
    for pid, cid, name, group, fixids, values in created:
        for fid in fixids:
            cue = fxx.find('.//Fixture[@Id="%d"]//Cue[@id="%d"]' % (fid, cid))
            assert cue is not None, (fid, cid)
    work.write_bytes(check.read('Show.d4b'))
db = sqlite3.connect(work)
assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
for pid, cid, name, group, fixids, values in created:
    n = db.execute('SELECT count(*) FROM FixtureCues WHERE CueId=?', (cid,)).fetchone()[0]
    assert n == len(fixids), (name, n)
    blob = db.execute('SELECT Data FROM FixtureCues WHERE FixtureId=? AND CueId=?', (fixids[0], cid)).fetchone()[0]
    assert blob[12:16] == struct.pack('<I', cid)
    if fixids[0] == DIM_FIX:
        assert struct.unpack_from('<f', blob, DIM_OFF)[0] == values['Dimmer'], name
    else:
        assert struct.unpack_from('<f', blob, PAR_OFF['Dimmer'])[0] == values['Dimmer'], name
db.close()
work.unlink()
with OUT.open('xb') as dest:
    dest.write(buffer.getvalue())
print('OK ->', OUT.name, len(buffer.getvalue()), 'bytes,', len(created), 'palettes')
for c in created:
    print('  ', c[0], c[2], c[3], len(c[4]), 'fixtures')
