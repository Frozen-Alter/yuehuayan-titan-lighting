"""Render the Visualiser file as a portable layout and cue-state inspector."""
import json
import zipfile
import xml.etree.ElementTree as ET
from build_visualiser import OUTPUT

with zipfile.ZipFile(OUTPUT) as show:
    root = ET.fromstring(show.read('Show.xml'))
    patch = {e.get('Id'): int(e.get('UserNumber')) for e in
             ET.fromstring(show.read('ServerFixtures.xml')).iter('Fixture') if e.get('UserNumber')}
    points = [[patch[e.get('LinkedTitanId')], float(e.get('PositionX')), float(e.get('PositionZ')),
               e.get('ThrowsLight') == 'True'] for e in root.iter('PhysicalFixture')]
    groups = {}
    for line in (0, 1):
        doc = ET.fromstring(show.read(f'Fixtures/Fixtures[Universe={line};Output=Dmx].xml'))
        for fixture in doc.findall('Fixture'):
            group = 'beam' if line else ('front' if patch[fixture.get('Id')] == 71 else 'par')
            for cue in fixture.findall('.//Cue'):
                if int(cue.get('id')) < 91002:
                    continue
                state = {e.get('ID'): float(e.find('Attribute/Value').get('Range')) for e in cue.findall('Control')
                         if e.get('ID') in ('Dimmer', 'Red', 'Green', 'Blue', 'White')}
                values = groups.setdefault(cue.get('id'), {})
                assert values.setdefault(group, state) == state, 'Group contains different levels'
    lists = []
    for pb in root.iter('Playback'):
        if pb.get('PlaybackType') != 'PlaybackTypeCueList':
            continue
        cues = []
        for cue in pb.findall('Cue'):
            g = groups[cue.get('Id')]
            par = g['par']
            rgb = [round(2.55 * min(100, par[k] + par['White'])) for k in ('Red', 'Green', 'Blue')]
            cues.append([cue.get('Legend'), round(par['Dimmer']/2.55), g['beam']['Dimmer'], g['front']['Dimmer'], rgb])
        lists.append([pb.get('Legend'), cues])
assert len(points) == 51 and len(lists) == 24 and sum(len(l[1]) for l in lists) == 276

html = """<!doctype html><html lang="zh-CN"><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>月华宴 · 灯位与 Cue 核对</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:4vh 4vw;background:#0a101c;color:#e9edf7;font:16px/1.65 "Microsoft YaHei",sans-serif;max-width:1380px}
main{display:grid;grid-template-columns:2.25fr 1fr;gap:4%;align-items:center}
small,footer,p{color:#9eafc7}h1{font-size:28px;margin:4px 0 18px}svg{width:100%;font:600 16px sans-serif}
select,button{width:100%;background:#162335;color:inherit;border:1px solid #43516a;padding:10px;border-radius:7px;font-size:16px;margin:6px 0 16px}
button{width:47%;cursor:pointer}button+button{float:right}button:hover{background:#294460}
aside{min-width:0}b{float:right}i{display:block;background:#34435a;height:6px;margin:5px 0 18px;border-radius:4px}
footer{font-size:14px;margin-top:24px;border-top:1px solid #29374a;padding-top:14px}
@media(max-width:810px){main{display:block}body{padding:18px}aside{margin-top:10px}}
</style>
<small>YUEHUAYAN　/　TITAN 11.1　·　V1</small><h1>月华宴　灯位与 Cue 核对</h1>
<main><svg viewBox="0 0 820 640" role="img" aria-label="观众视角的舞台俯视图"></svg>
<aside><label>节目<select id="show"></select></label><label>步骤<select id="cue"></select></label>
<button id="prev">← 上一步</button><button id="next">下一步 →</button>
<div id="levels"></div><p>圆形为顶光，方形为光束灯，带斜线的灰框为不可用灯具。面光共用一路。</p></aside></main>
<footer>取自 xjc2_Visualiser_v1.d4z 的静态目标值。颜色按 RGBW 合成示意，坐标为估算。此页不连接控台，不模拟渐变、运动、图案或实际照度。</footer>
<script>
const [points,lists]=DATA;
const el=id=>document.getElementById(id), S=el('show'), Q=el('cue');
lists.forEach(([name],i)=>S.add(new Option(name,i)));
function change(){Q.length=0;lists[S.value][1].forEach(([name],i)=>Q.add(new Option((i+1)+'　'+name,i)));draw()}
function draw(){
const [,par,beam,front,rgb]=lists[S.value][1][Q.value],colors=['rgb('+rgb.join(',')+')','#79e3ff','#ffdfaa'];
el('levels').innerHTML=['顶光','光束','面光'].map((n,i)=>{let v=[par,beam,front][i];return n+'<b>'+v+'%</b><i style="background:linear-gradient(to right,'+colors[i]+' '+v+'%,#34435a '+v+'%)"></i>'}).join('');
let svg='<rect x="40" y="48" width="740" height="384" rx="6" fill="#152132" stroke="#415169"/><path d="M225 45H595" stroke="#9aabca" stroke-width="6"/>';
function label(x,y,t,color='#a6bad2'){svg+='<text x="'+x+'" y="'+y+'" fill="'+color+'" text-anchor="middle">'+t+'</text>'}
label(410,28,'背 屏');label(410,460,'台 口');label(410,624,'观 众 席');
for(let z of new Set(points.map(p=>p[2]))){let y=48+z*48;svg+='<path d="M55 '+y+'H765" stroke="#40516b" stroke-width="3"/>'}
for(let [n,x,z,on] of points){
let cx=410+61*x,cy=48+48*z,k=n===71?2:n>=26&&n<=37?1:0,val=[par,beam,front][k],col=on?colors[k]:'#526176';
let shape=k===0?'<circle r="19"':'<rect x="-19" y="-19" width="38" height="38" rx="6"';
svg+='<g transform="translate('+cx+' '+cy+')"><title>'+n+' 号　X '+x.toFixed(2)+'　Z '+z+'　'+(on?val+'%':'不可用')+'</title>'+shape+' fill="#101827"/>'+shape+' fill="'+col+'" fill-opacity="'+(on?val/100:0)+'" stroke="'+col+'" stroke-width="2"/>';
if(!on)svg+='<path d="M-19 19L19 -19" stroke="#697b95"/>';
label(0,6,n,!on?'#98a7bf':val>60&&(k||rgb[1]>130)?'#0b1220':'white');svg+='</g>'}
document.querySelector('svg').innerHTML=svg}
function step(d){Q.selectedIndex=Math.max(0,Math.min(Q.length-1,Q.selectedIndex+d));draw()}
S.onchange=change;Q.onchange=draw;el('prev').onclick=()=>step(-1);el('next').onclick=()=>step(1);change()
</script></html>"""
OUTPUT.with_suffix('.html').write_text(html.replace('DATA', json.dumps([points, lists], ensure_ascii=False).replace('<', r'\u003c')), 'utf8')
