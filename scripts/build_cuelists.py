"""xjc2 (Titan 11.1) cue list generator — builds 21 cue lists from the gala cue sheets.
Input: xjc2_Palettes_v1.d4z (contains palettes from build_palettes.py). Output refuses to overwrite.
Every cue carries the COMPLETE intended state (F=面光71, T=33 pars, B=4 beams) — no tracking ambiguity.
"""
import hashlib, io, re, sqlite3, struct, uuid, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

script_dir = Path(__file__).resolve().parent
root = script_dir.parent
SOURCE = root / 'shows' / 'xjc2_Palettes_v1.d4z'
OUT = root / 'shows' / 'xjc2_CueLists_v1.d4z'
assert SOURCE.exists() and not OUT.exists()

with zipfile.ZipFile(SOURCE) as z:
    files = {n: z.read(n) for n in z.namelist()}

work = script_dir / (uuid.uuid4().hex + '.sqlite')
work.write_bytes(files['Show.d4b'])
db = sqlite3.connect(work)
db.row_factory = sqlite3.Row

DIM_FIX = 12922
PARS = [r[0] for r in db.execute('SELECT Id FROM Fixtures WHERE ModelId=1814 ORDER BY Id')]
BEAMS = [1863, 1864, 1866, 1868]          # user 31/32/34/36
TEMPLATE_CUE = 1895
PAR_OFF = {'Dimmer': 40, 'Shutter': 69, 'Red': 98, 'Green': 127, 'Blue': 156, 'White': 185}
DIM_OFF = 36
BEAM_DIM_OFF = 69

f32 = lambda v: struct.pack('<f', float(v))
u32 = lambda v: struct.pack('<I', v)
TIME = lambda s: struct.pack('<iq', 0, int(round(s * 10_000_000)))
T_ASIN = struct.pack('<iq', -3, 0)
T_GLOB = struct.pack('<iq', -2, 0)
T_NU = struct.pack('<iq', -1, 0)
MACRO = bytes.fromhex('400d41727261794f66737472696e670839687474703a2f2f736368656d61732e6d6963726f736f66742e636f6d2f323030332f31302f53657269616c697a6174696f6e2f41727261797309016929687474703a2f2f7777772e77332e6f72672f323030312f584d4c536368656d612d696e7374616e636501')
AUTOLOADS = bytes.fromhex('401a41727261794f664175746f6c6f6164496e666f726d6174696f6e083a687474703a2f2f736368656d61732e64617461636f6e74726163742e6f72672f323030342f30372f41766f6c697465732e4163772e546974616e09016929687474703a2f2f7777772e77332e6f72672f323030312f584d4c536368656d612d696e7374616e636501')

# palette name -> (playback id, cue id), read from input file
PALS = {r['Legend']: (r['Id'], r['Id'] + 1) for r in db.execute(
    "SELECT Id, Legend FROM PlaybackPalettes WHERE Id>=90001 AND Legend!=''")}
assert len(PALS) == 13, PALS.keys()

def Tlook(name_or_dict):
    """Return (values dict, palette ref or None)."""
    if isinstance(name_or_dict, str):
        assert name_or_dict in PALS, name_or_dict
        base = {'T白30': (76.5, 0, 0, 0, 100), 'T白60': (153.0, 0, 0, 0, 100),
                'T白100': (255.0, 0, 0, 0, 100), 'T红100': (255.0, 100, 0, 0, 0),
                'T蓝40': (102.0, 0, 0, 100, 0), 'T蓝亮': (127.5, 0, 0, 100, 0),
                'T粉100': (255.0, 100, 0, 100, 0), 'T橙60': (153.0, 100, 50, 0, 0),
                'T紫': (255.0, 50, 0, 100, 0), 'T青100': (255.0, 0, 100, 100, 0)}[name_or_dict]
        vals = dict(zip(('Dimmer', 'Red', 'Green', 'Blue', 'White'), base))
        return vals, PALS[name_or_dict]
    d = {'Dimmer': 255.0, 'Red': 0, 'Green': 0, 'Blue': 0, 'White': 0}
    d.update(name_or_dict)
    return d, None

T0 = {'Dimmer': 0.0}
EXTRA = {
    'T0': T0,
    'T蓝20': {'Dimmer': 51.0, 'Blue': 100},
    'T红偏粉': {'Dimmer': 255.0, 'Red': 100, 'Blue': 50},
    'T红60': {'Dimmer': 153.0, 'Red': 100},
    'T黄红交替': {'Dimmer': 255.0, 'Red': 100, 'Green': 40, 'Blue': 0},
    'T彩渐变': {'Dimmer': 255.0, 'Red': 60, 'Blue': 100},
    'T橙微亮': {'Dimmer': 76.5, 'Red': 100, 'Green': 50},
}
def Tresolve(spec):
    if spec in PALS:
        return Tlook(spec)
    return Tlook(EXTRA[spec])

FPAL = {0: 'F0 面光灭', 50: 'F50 面光半亮', 100: 'F100 面光全开'}

# ---- program data: (cue legend, fade s, F dimmer pct, T look, B dimmer) ----
PROGRAMS = {
'02 黎明前线': [
 ('演出开始',4,100,'T白30',0),('进鼓和吉他 0:15',1,100,'T白60',0),('失真吉他八度 0:29',1,100,'T白60',100),
 ('第一次主歌 0:43',2,100,'T白60',0),('第一次副歌 1:11',1,100,'T白60',100),('第二次主歌 1:39',2,100,'T白60',0),
 ('鼓消失间奏 2:22',4,100,'T白60',0),('第三次副歌 2:50',1,100,'T白60',100),('副歌结束终态 3:25',2,100,'T白60',0)],
'03 快乐合成器': [
 ('开场前',4,100,'T白60',0),('进bass 0:09',1,100,'T白60',100),('第一次主歌 0:25',2,100,'T白60',0),
 ('第一次副歌 0:55',1,100,'T白60',100),('第二次主歌 1:29',2,100,'T白60',0),('第二次副歌 1:59',1,100,'T白60',100),
 ('鼓消失 2:44',4,100,'T白60',0),('最后副歌 2:46',1,100,'T白60',100),('结束定格 3:52',2,100,'T白60',0)],
'04 少女ray': [
 ('开场前',2,100,'T白30',0),('pad消失笑声 0:10',0.5,100,'T0',0),('吉他鼓进入 0:12',1,100,'T白60',0),
 ('第一次主歌 0:24',2,100,'T白100',0),('第一次副歌 0:58',1,100,'T白100',100),('vocal停止 1:24',2,100,'T白30',0),
 ('第二次主歌 1:36',2,100,'T白60',0),('预副歌 1:49',2,100,'T白100',0),('第二次副歌 2:10',1,100,'T白100',100),
 ('副歌结束 2:36',2,100,'T0',0),('solo 2:50',2,100,'T白100',0),('第三次副歌 3:26',1,100,'T白100',100),
 ('钢鼓尾奏 3:58',2,100,'T白60',0),('咚咚咚结束 4:07',2,100,'T0',0)],
'05 若是夏天召唤我们': [
 ('开场暗',2,0,'T0',0),('背屏8秒渐亮 0:08',8,50,'T蓝40',0),('醒觉结束暗 2:53',1,0,'T0',0),
 ('全员上台渐亮 3:05',6,50,'T蓝40',0),('一二三后·蓝最低 3:19',2,50,'T蓝20',0),('若字回升 3:30',2,50,'T蓝40',0),
 ('背屏闪烁·蓝亮 3:45',2,50,'T蓝亮',0),('前行不停歇·蓝最暗 4:10',2,50,'T蓝20',0),('来吧·蓝亮 4:19',2,50,'T蓝亮',0),
 ('结束全场亮',3,100,'T白100',0)],
'06 人是猫': [
 ('开场渐亮 0:00',13,100,'T0',0),('主歌·灯束交替 0:13',1,100,'T白100',100),('二人追逐·彩随 0:26',1,100,'T白60',100),
 ('副歌·白固闪 0:39',1,100,'T白100',100),('快板间奏·彩闪 0:52',1,100,'T白100',100),('主歌·白随 1:05',1,100,'T白100',100),
 ('追逐·彩随 1:19',1,100,'T白60',100),('慢板渐暗 1:30',4,50,'T白100',100),('拿逗猫棒 1:40',2,50,'T白100',100),
 ('逗猫棒出现 1:42',3,50,'T白100',100),('尾奏·白随 1:57',2,50,'T白100',100),('渐暗出 2:13',5,0,'T0',0),
 ('结束后全场暗',1,0,'T0',0)],
'07 冠世一战': [
 ('音乐响 0:02',4,100,'T白60',100),('所谓天下第一 0:18',1,100,'T白60',100),('黍姐台中·汇集 0:43',2,100,'T白60',100),
 ('终于不再远了 0:51',1,100,'T白60',100),('飞雪连天·变亮 0:54',0.5,100,'T白60',100),('狭路相逢 1:05',1,100,'T白60',100),
 ('天之道·粉汇集 1:09',1,100,'T白60',100),('斗胆 1:18',1,100,'T白60',100),('谁逐鹿·快速 1:20',1,100,'T白60',100),
 ('此战·绿汇集 1:23',1,100,'T白60',100),('刀光剑影 1:31',1,100,'T白60',100),('纵使·紫汇集 1:36',1,100,'T白60',100),
 ('落子无悔 1:45',2,100,'T白60',100),('兵戈·白汇集 2:02',1,100,'T白60',100),('左右逢源 2:07',1,100,'T白60',100),
 ('阴与阳 2:33',1,100,'T白60',100),('此战两人·跟随 2:36',1,100,'T白60',100),('扇子舞·慢 2:58',2,100,'T白60',100),
 ('人声上场·粉 3:08',1,100,'T白60',100),('激烈滑音·蓝 3:19',1,100,'T白60',100),('戏腔·橙汇集 3:40',2,100,'T白60',100),
 ('冠世侠者·橙渐暗 3:51',4,100,'T白60',100),('忧·瞬间红 3:56',0,100,'T红100',100),('虽千万·蓝 3:59',1,100,'T白60',100),
 ('背屏切黑·全黑 4:20',0,0,'T0',0),('最后音·瞬间全亮 4:53',0,100,'T白100',100),('谢幕后黑灯',2,0,'T0',0)],
'08 公主预报': [
 ('开场 0:00',1,100,'T0',0),('心予报大字·渐入 0:15',12,100,'T白100',0),('背屏全粉 0:41',2,100,'T白100',0),
 ('副歌·白粉 1:05',1,100,'T粉100',0),('背屏变白走位 1:53',2,100,'T白100',0),('所以啊 2:08',2,100,'T白60',0),
 ('第二个啊·粉闪 2:27',0.5,100,'T粉100',0),('副歌 2:34',1,100,'T粉100',0),('歌词结束·粉左到右 3:04',1,100,'T粉100',0),
 ('第一首结束 3:17',2,100,'T白60',0),('第二首开始 3:30',2,100,'T白100',0),('嘿五人跳开 3:42',0.5,100,'T白100',0),
 ('主歌·白左到右 3:52',1,100,'T白100',0),('副歌·彩随 4:21',1,100,'T白100',0),('副歌结束粉 4:43',2,100,'T粉100',0),
 ('独特的思考 4:53',1,100,'T白100',0),('副歌 5:13',1,100,'T白100',0),('渐暗结束 5:37',3,100,'T白30',0)],
'10 呀啦啦啦': [
 ('开场前',2,100,'T白100',100),('前奏主歌一·红固 0:00',1,100,'T白100',100),('副歌一前·卡闪 0:40',0.5,100,'T红100',100),
 ('副歌一 0:43',1,100,'T红100',100),('后半主歌二·红白追踪 1:33',1,100,'T红100',100),('副歌二·红偏粉 1:53',1,100,'T红偏粉',100),
 ('尾奏渐暗 2:26',2,0,'T红60',0),('结束后全场暗',1,0,'T0',0)],
'11 蝴蝶耳机': [
 ('开场暗',1,0,'T0',0),('台中白代替聚光 0:01',2,50,'T白60',0),('钢琴完·蓝绿随 0:10',1,50,'T白100',100),
 ('主歌·绿固 0:27',1,50,'T0',100),('换人·蓝固 0:46',1,50,'T0',100),('副歌·蓝绿随 1:03',1,50,'T0',100),
 ('间奏·台中白 1:31',2,50,'T白60',0),('第二段副歌 1:49',1,50,'T白100',100),('钢琴独奏 2:41',2,50,'T白60',0),
 ('结束后全场暗',2,0,'T0',0)],
'13 Alea jacta est': [
 ('开场暗',1,0,'T0',0),('五人起身·蓝渐亮 0:17',5,50,'T蓝40',0),('c位转身·暗 0:27',0.5,0,'T0',0),
 ('背屏画面·蓝 0:32',1,50,'T蓝40',0),('长音下场·暗 1:57',1,0,'T0',0),('闪白变黑·蓝 2:21',1,50,'T蓝40',0),
 ('下场渐暗 2:48',5,0,'T0',0),('背屏画面·暗 2:53',1,0,'T0',0),('三声长音·蓝 3:12',1,50,'T蓝40',0),
 ('logo·全场亮 3:55',5,100,'T白100',0)],
'14 cos走秀': [
 ('上台·白稍暗 0:00',2,0,'T白100',100),('枪响·猛然亮 0:31',0,100,'T白100',100),('阿尔图·渐暗 1:04',4,100,'T白100',100),
 ('折卡·猛然亮 1:29',0,100,'T白100',100),('献花·渐暗 2:00',4,100,'T白100',100),('挥斧·变亮 2:23',0.5,100,'T白100',100),
 ('音乐停·灯灭台中 2:51',1,100,'T白100',0),('台词渐灭 2:54',2,100,'T白100',0),('台词渐强 3:05',3,100,'T白100',100),
 ('背屏红·秒切 3:10',0,100,'T红100',100),('背屏蓝·秒切 3:31',0,100,'T蓝亮',100),('红a台词 4:19',0,100,'T红100',100),
 ('爆炸·呼吸渐黑 5:22',6,100,'T红100',0),('谢幕·白亮 5:30',3,100,'T白100',100)],
'15a 仅予你的晴天': [
 ('开场暗',1,0,'T0',0),('前奏主歌一·蓝橙 0:00',8,50,'T橙微亮',0),('副歌一 0:57',1,100,'T白60',100),
 ('副歌二·白随 2:02',1,100,'T白60',100),('桥段·紫交替 2:33',3,50,'T白30',100),('最后副歌·白闪 2:47',1,100,'T白100',100),
 ('尾奏渐暗 3:09',3,50,'T白60',100),('结束后全场暗',2,0,'T0',0)],
'15b 怪兽的花之歌': [
 ('前奏主歌·蓝固 0:00',4,100,'T白60',100),('副歌一·红随 0:49',1,100,'T白100',100),('副歌二·红闪 1:44',1,100,'T白100',100),
 ('桥段·紫交替 2:11',3,50,'T白30',100),('副歌三·红随 2:38',1,100,'T白100',100),('尾声Coda·红固 3:06',2,100,'T白60',100),
 ('收尾渐暗 3:50',4,50,'T0',0),('结束后全场暗',1,0,'T0',0)],
'17a 一起拍手lapapa·第一首': [
 ('开场跳·彩闪 0:00',2,100,'T白60',100),('主歌一·彩固 0:16',1,100,'T白100',100),('副歌一·彩随 0:48',1,100,'T白100',100),
 ('间奏1·彩闪 1:11',1,100,'T白60',100),('主歌二·彩固 1:22',1,100,'T白100',100),('副歌二·彩随 1:44',1,100,'T白100',100),
 ('间奏2·彩闪 2:04',1,100,'T白60',100),('副歌三·彩随 2:30',1,100,'T白100',100),('尾奏·彩闪 2:56',1,100,'T白60',100),
 ('第一首结束渐暗 3:15',4,0,'T0',0)],
'17b 一起拍手lapapa·第二首': [
 ('开场鼓点·白闪 3:20',2,100,'T白60',100),('抬手yes·白浅紫固 3:28',1,100,'T白100',100),('间奏·紫蓝闪 3:41',1,100,'T白60',100),
 ('跳蹲主歌·粉深蓝固 3:54',1,100,'T白60',100),('围圈·白浅紫随 4:20',1,100,'T白60',100),('副歌一·紫随闪 4:34',1,100,'T白100',100),
 ('主歌二·橙浅蓝固 5:13',1,100,'T白60',100),('围圈·白浅紫随 5:39',1,100,'T白60',100),('副歌二·紫随闪 5:53',1,100,'T白100',100),
 ('念白solo·白闪 6:19',1,50,'T白60',100),('间奏副歌·白浅蓝固 6:34',1,50,'T白60',100),('副歌三·紫蓝随闪 6:47',1,100,'T白100',100),
 ('尾奏·白浅蓝固 7:15',1,100,'T白60',100),('渐暗结束 7:24',4,0,'T0',0)],
'18 新芽萌动时': [
 ('logo·蓝渐亮 0:00',5,50,'T蓝40',0),('音乐开始·白随机闪 0:05',1,50,'T蓝40',100),('字幕·蓝保持 0:12',1,50,'T蓝40',0),
 ('屏幕亮·全场亮 3:36',3,100,'T白100',0),('结束定格',1,100,'T白100',0)],
'19 海百合海底谭': [
 ('起音乐 0:00',1,100,'T白100',0),('间奏·蓝随 0:13',1,100,'T0',100),('走路画面 0:28',1,100,'T白60',0),
 ('副歌坠落·蓝随 1:03',1,100,'T0',100),('走路画面 1:34',1,100,'T白60',0),('副歌坠落·蓝随 2:09',1,100,'T0',100),
 ('安静眺望 2:25',1,100,'T白60',0),('流泪间奏·蓝随 2:41',1,100,'T白100',100),('小女孩 2:56',1,100,'T白60',0),
 ('小火车·蓝随 3:17',1,100,'T白100',100)],
'21a 梦回还': [
 ('开场暗',1,0,'T0',0),('鼓进·彩游走 0:06',0.5,100,'T黄红交替',100),('人声进·白固 0:24',1,100,'T白100',100),
 ('陪我看·白交替闪 0:51',1,100,'T白100',100),('转·副歌彩游走 1:00',1,100,'T黄红交替',100),('主歌二·白固 1:50',1,100,'T白100',100),
 ('副歌二·彩游走 2:20',1,100,'T黄红交替',100),('副歌结束·白固 3:50',2,100,'T白100',100),('第一曲结束暗',2,0,'T0',0)],
'21b This Fffire': [
 ('渐亮 0:00',30,100,'T白100',100),('burn·交替闪 0:33',0.5,100,'T白100',100),('副歌·彩游走 0:40',1,100,'T黄红交替',100),
 ('主歌二·白固 1:06',1,100,'T白100',100),('burn·交替闪 1:25',0.5,100,'T白100',100),('副歌·彩游走 1:42',1,100,'T黄红交替',100),
 ('人声停·红半亮 2:18',2,100,'T红60',100),('副歌·彩游走 2:45',1,100,'T黄红交替',100),('结束暗',2,0,'T0',0)],
'22 余味居收租': [
 ('开场暗',1,0,'T0',0),('全程常亮',3,100,'T白100',0),('大喊·瞬切红',0,100,'T红100',0),('切回常亮',0.5,100,'T白100',0)],
'23 宵宵古今': [
 ('开场暗·宁晚勿早',1,0,'T0',0),('伴奏响·渐亮 0:10',3,100,'T白100',100),('聚中间·关顶光 0:46',1,100,'T0',0),
 ('副歌·白快闪 0:53',1,100,'T白100',100),('喊词·顶光闪 1:10',0.5,100,'T白100',100),('副歌续 1:13',1,100,'T白100',100),
 ('全场灯暗 1:23',0.5,0,'T0',0),('间奏·红全亮 1:26',1,100,'T红100',100),('站V·白全亮 1:53',2,100,'T白100',0),
 ('副歌·白快闪 2:16',1,100,'T白100',100),('喊词·顶光闪 2:29',0.5,100,'T白100',100),('副歌续 2:32',1,100,'T白100',100),
 ('一前四后·关顶光 2:43',1,100,'T0',0),('手拉手·白交替 2:46',1,100,'T白100',100),('聚中间·关顶光 3:12',1,100,'T0',0),
 ('副歌·白快闪 3:24',1,100,'T白100',100),('喊词·顶光闪 3:38',0.5,100,'T白100',100),('副歌续 3:41',1,100,'T白100',100),
 ('全场灯暗 3:53',0,0,'T0',0),('间奏·红全亮 3:55',1,100,'T红100',100),('五人背身·关 快结束',1,100,'T0',0),
 ('烟花后全场暗',2,0,'T0',0)],
'24 小夜曲serenade': [
 ('开场·红全亮 0:00',1,100,'T红100',0),('人声·白半亮 0:08',1,100,'T白60',0),('白全亮 0:36',1,100,'T白100',0),
 ('副歌·蓝随 0:50',1,100,'T0',100),('分开·红随 1:06',1,100,'T0',100),('坐下·白微亮 1:27',2,100,'T白30',0),
 ('站起·白全亮 1:37',1,100,'T白100',0),('走位·白微亮 1:49',1,100,'T白30',0),('副歌·红随 1:56',1,100,'T白100',100),
 ('男生solo·彩随 2:10',1,100,'T0',100),('间奏结束·白左到右 2:24',1,100,'T0',100),('副歌·彩随 2:40',1,100,'T0',100),
 ('鼓点红闪四下 2:54',0.3,100,'T红100',0),('定格动·彩左到右 2:55',1,100,'T白100',100),('转身·渐暗 3:26',4,100,'T0',0)],
'25 空奏列车': [
 ('开场暗',1,0,'T0',0),('四字前·蓝渐亮 0:00',8,50,'T蓝40',0),('开棒后·蓝暗 0:19',1,50,'T蓝40',0),
 ('两人上台·c位白 1:26',1,50,'T蓝40',0),('c位下台·蓝暗 1:37',1,50,'T蓝40',0),('五人站定·蓝亮一档 2:54',2,50,'T蓝亮',0),
 ('music行结束·c位白 3:06',1,50,'T蓝亮',0),('结束·全场亮 3:12',3,100,'T白100',0)],
'26 爱言叶V': [
 ('音乐起·白渐亮 0:00',7,100,'T白100',0),('重鼓点·白交替 0:07',1,100,'T白100',100),('deco人声 0:21',1,100,'T白100',0),
 ('大跳副歌·白交替 1:02',1,100,'T白100',100),('三鼓主歌二 1:31',1,100,'T白100',0),('间奏·青全亮 2:02',1,100,'T青100',0),
 ('人声·白全亮 2:14',1,100,'T白100',0),('副歌二·彩渐变 2:30',1,100,'T彩渐变',100),('好好好·粉 2:59',1,100,'T粉100',100),
 ('无论旋律·白交替 3:19',1,100,'T白100',100),('鞠躬定格 3:38',2,100,'T白100',0),('结束后全场暗',1,0,'T0',0)],
}

ID_START = 91001
HANDLE_PAGE_START = 1   # display page 2 on RollerA (page 1 = original cues); max 10 handles per page
FIRST_GO_AT = 2.0       # operator presses Go at music 0:02, so first cue's actual start = 2 s

# AcwLinkType (from Avolites.Acw.Titan.dll): LinkWithPrevious=0, NoLink=1, LinkAfterPrevious=2
NO_LINK, WITH_PREV = 1, 0

def cue_time(legend):
    m = re.search(r'(\d+):(\d{2})\s*$', legend)
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None

def timing_plan(cues):
    """(db Trigger, xml Trigger, LinkOffsetTime seconds) per cue.
    Cue 1: Wait For Go. Later cues with a music timestamp: With Previous + time delta.
    Cues without a timestamp stay Wait For Go so the operator advances them manually."""
    plan, prev_start = [], None
    for i, (legend, fade, fval, tspec, bval) in enumerate(cues):
        t = cue_time(legend)
        if i == 0:
            plan.append((NO_LINK, 'NoLink', 0.0))
            prev_start = FIRST_GO_AT
        elif t is None:
            plan.append((NO_LINK, 'NoLink', 0.0))
        else:
            off = max(0.0, t - prev_start)
            plan.append((WITH_PREV, 'LinkWithPrevious', off))
            prev_start += off
    return plan

def user_pack(n):
    return struct.pack('<iii', 1, n, 0)

def fixture_order_blob(fixids):
    return b''.join(struct.pack('<IfffI', fid, 0.0, float(seq), -1.0, 0) for seq, fid in enumerate(fixids))

# ---- build everything ------------------------------------------------------
lists_created = []   # (name, pid, [cue ids], handle index)
next_id = ID_START
user_no = 2001
new_fixture_cues = {}  # cue_id -> list of (fixture_id, blob)

with db:
    max_id = db.execute('SELECT max(Id) FROM IdPool').fetchone()[0]
    assert max_id < ID_START, max_id
    hd_template = dict(db.execute('SELECT * FROM Handles WHERE TitanId=4361').fetchone())

    for li, (name, cues) in enumerate(PROGRAMS.items()):
        plan = timing_plan(cues)
        pid = next_id
        next_id += 1
        db.execute('INSERT INTO IdPool VALUES (?,?,?)', (pid, None, 1))
        db.execute('''INSERT INTO PlaybackCueLists VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                   (pid, name, 0, b'\0' * 16, user_pack(user_no), 60.0, b'\0' * 8, 0, 0, 891, 0,
                    T_GLOB, 1, 0, 50, 2, 0, 1, -1, 0, 4, T_ASIN, T_ASIN, 0, 0, 0, 1, 2, 0, 0, 1))
        user_no += 1
        cue_ids = []
        for ci, (legend, fade, fval, tspec, bval) in enumerate(cues):
            cid = next_id
            next_id += 1
            cue_ids.append(cid)
            db.execute('INSERT INTO IdPool VALUES (?,?,?)', (cid, None, 13))
            fixids = [DIM_FIX] + PARS + BEAMS
            trg_db, trg_xml, offset = plan[ci]
            db.execute('''INSERT INTO PlaybackCueListCue VALUES (''' + ','.join('?' * 49) + ''')''',
                       (cid, legend, 0, b'\0' * 16, None, pid, fixture_order_blob(fixids),
                        TIME(0), -1, -1, -1, -1, -1, 0, TIME(fade), 0, T_ASIN, 0, T_ASIN, 0,
                        1.0, 0, 0, 1.0, b'', b'', b'', MACRO, '', trg_db, -1.0, TIME(offset), float(ci + 1),
                        AUTOLOADS, T_NU, T_NU, T_NU, 0, 0, 1, 1, 0, 0, 0.0, 0, 0, 0, 0, 0))
            # fixture blobs
            blobs = []
            # dimmer 71
            blob = bytearray(db.execute('SELECT Data FROM FixtureCues WHERE FixtureId=? AND CueId=?',
                                        (DIM_FIX, TEMPLATE_CUE)).fetchone()[0])
            assert len(blob) == 58 and blob[12:16] == u32(TEMPLATE_CUE)
            blob[12:16] = u32(cid)
            blob[DIM_OFF:DIM_OFF + 4] = f32(fval)
            fpid, fcid = PALS[FPAL[fval]]
            blob[DIM_OFF + 4:DIM_OFF + 12] = u32(fpid) + u32(fcid)
            blobs.append((DIM_FIX, bytes(blob)))
            # pars
            vals, ref = Tresolve(tspec)
            for fid in PARS:
                blob = bytearray(db.execute('SELECT Data FROM FixtureCues WHERE FixtureId=? AND CueId=?',
                                            (fid, TEMPLATE_CUE)).fetchone()[0])
                assert len(blob) == 265 and blob[12:16] == u32(TEMPLATE_CUE)
                blob[12:16] = u32(cid)
                for attr in ('Dimmer', 'Red', 'Green', 'Blue', 'White'):
                    off = PAR_OFF[attr]
                    blob[off:off + 4] = f32(vals[attr])
                    if ref:
                        blob[off + 4:off + 12] = u32(ref[0]) + u32(ref[1])
                blobs.append((fid, bytes(blob)))
            # beams
            for fid in BEAMS:
                blob = bytearray(db.execute('SELECT Data FROM FixtureCues WHERE FixtureId=? AND CueId=?',
                                            (fid, TEMPLATE_CUE)).fetchone()[0])
                assert len(blob) == 379 and blob[12:16] == u32(TEMPLATE_CUE)
                blob[12:16] = u32(cid)
                blob[BEAM_DIM_OFF:BEAM_DIM_OFF + 4] = f32(bval)
                blobs.append((fid, bytes(blob)))
            new_fixture_cues[cid] = blobs
            db.executemany('INSERT INTO FixtureCues VALUES (?,?,?)', [(f, cid, b) for f, b in blobs])
        # handle: max 10 per page, so li=0..9 -> page 1 (display p2), li=10..19 -> page 2 (display p3)...
        hpage = HANDLE_PAGE_START + li // 10
        hidx = li % 10
        row = dict(hd_template)
        row.update(TitanId=pid, HandleGroup='RollerA', Page=hpage, HandleIndex=hidx,
                   Type='cueListHandle')
        db.execute('INSERT INTO Handles VALUES (' + ','.join('?' * len(row)) + ')', list(row.values()))
        lists_created.append((name, pid, cue_ids, (hpage, hidx), cues))

db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
db.close()
files['Show.d4b'] = work.read_bytes()

# ---- Show.xml --------------------------------------------------------------
xml = files['Show.xml']
text = xml.decode('utf-8-sig') if xml.startswith(b'\xef\xbb\xbf') else xml.decode('utf-8')

pids = [l[1] for l in lists_created]
cids = [c for l in lists_created for c in l[2]]
for kind, ids in [('Playback', pids), ('Cue', cids)]:
    m = re.search(r'<Entity Type="%s" Ids="([^"]*)"' % kind, text)
    text = text.replace(m.group(0), '<Entity Type="%s" Ids="%s,%s"' % (kind, m.group(1), ','.join(map(str, ids))), 1)

PB_TMPL = ('<Playback Id="{pid}" Legend="{name}" UserNumber="{un}" BPM="60" SpeedSource="None" SizeSource="0" '
 'StartupPlayback="False" TimecodeId="891" Release="False" ReleaseTime="Global" FirePalettes="True" '
 'ReleaseAttributeMask="Empty" Priority="50" ControlShapeSize="HTPFader" ControlShapeSpeed="False" '
 'ForwardTrack="True" EffectTracking="FollowPlaybackTracking" ShapeLTP="Global" OutputStream="NoStream" '
 'FlashInTime="AsIn" FlashOutTime="AsIn" XFadeHTP="False" ExcludeFromTimeline="False" ReleaseBetweenCues="False" '
 'StopOnFinalStep="True" FaderControl="KillByFader" Timecode="False" MoveInDark="Global" GoOnFire="True" '
 'PlaybackType="PlaybackTypeCueList">{cues}</Playback>')
CUE_TMPL = ('<Cue Id="{cid}" Legend="{legend}" PlaybackId="{pid}" Delay="0" DelayPalette="-1" FadePalette="-1" '
 'DelayOutPalette="-1" FadeOutPalette="-1" FixtureOverlapPalette="-1" DelaySource="NoSource" Fade="{fade}" '
 'FadeSource="NoSource" DelayOut="AsIn" DelayOutSource="NoSource" FadeOut="AsIn" FadeOutSource="NoSource" '
 'FixtureOverlap="1" FixtureOverlapSource="NoSource" SpeedMultiplier="1" Notes="" Trigger="{trigger}" '
 'StartCueOffset="-1" LinkOffsetTime="{offset}" CueNumber="{n}" AutoloadDelay="NotUsed" AutoloadFade="NotUsed" '
 'AutoloadFadeOut="NotUsed" Disabled="False" Timecode="0" TimecodeDisabled="True" TimecodeFrameRate="Fps25" '
 'Tracking="Global" MoveInDark="Global" MoveInDarkTrigger="0" MoveInDarkInhibit="False" MoveInDarkDelay="0" '
 'MoveInDarkDelaySource="NoSource" MoveInDarkFade="0" MoveInDarkFadeSource="NoSource" '
 'CueAttributeGroup="I, P, C, G, B, E, S"><FixtureLocations>{fl}</FixtureLocations><MacroLinks />'
 '<BlockedShapeIds Ids="" /></Cue>')

new_pbs, new_hds = [], []
for li, (name, pid, cue_ids, hidx, cues) in enumerate(lists_created):
    cue_xml = ''
    plan = timing_plan(cues)
    for ci, (cid, (legend, fade, fval, tspec, bval)) in enumerate(zip(cue_ids, cues)):
        fl = ''.join('<FixtureLocation id="%d" x="%d" y="-1" />' % (f, i)
                     for i, f in enumerate([DIM_FIX] + PARS + BEAMS))
        trg_db, trg_xml, offset = plan[ci]
        cue_xml += CUE_TMPL.format(cid=cid, legend=legend, pid=pid, fade='%.4g' % fade, n=ci + 1, fl=fl,
                                   trigger=trg_xml, offset='%.4g' % offset)
    new_pbs.append(PB_TMPL.format(pid=pid, name=name, un=2001 + li, cues=cue_xml))
    new_hds.append('<handle><cueListHandle titanId="%d"><acwHandleLocation group="RollerA" page="%d" index="%d" />'
                   '<property id="lockState">Unlocked</property></cueListHandle></handle>' % (pid, hidx[0], hidx[1]))

anchor = re.search(r'<Playback Id="4361".*?</Playback>', text, re.S).group(0)
text = text.replace(anchor, anchor + ''.join(new_pbs), 1)
hd_anchor = re.search(r'<handle><paletteHandle titanId="5007">.*?</paletteHandle></handle>', text, re.S).group(0)
text = text.replace(hd_anchor, hd_anchor + ''.join(new_hds), 1)
files['Show.xml'] = b'\xef\xbb\xbf' + text.encode('utf-8')

# ---- Fixtures XML ----------------------------------------------------------
def esc(v):
    return '%.3f' % v

def rebuild_cue(tpl, cid, controls, refs):
    cue = tpl.replace('<Cue id="%d"' % TEMPLATE_CUE, '<Cue id="%d"' % cid, 1)
    for attr, val in controls.items():
        pat = re.compile(r'<Control ID="%s"[^>]*><Attribute><Value[^>]*/>\s*(?:<Backup[^>]*/>)?</Attribute></Control>' % attr)
        m = pat.search(cue)
        assert m, (attr, tpl[:200])
        ref = (' PaletteId="%d.%d"' % refs[attr]) if refs and attr in refs else ''
        block = ('<Control ID="%s" CellIndex="-1"><Attribute><Value Function="1" Range="%s" FadeType="flag_2" '
                 'Source="SourcePlayback"%s /><Backup DataDuplication="AsOriginal" /></Attribute></Control>'
                 % (attr, esc(val), ref))
        cue = cue[:m.start()] + block + cue[m.end():]
    return cue

for fx_path, group_fixtures in [('Fixtures/Fixtures[Universe=0;Output=Dmx].xml', [DIM_FIX] + PARS),
                                ('Fixtures/Fixtures[Universe=1;Output=Dmx].xml', BEAMS)]:
    fxraw = files[fx_path]
    fx = fxraw.decode('utf-8-sig') if fxraw.startswith(b'\xef\xbb\xbf') else fxraw.decode('utf-8')
    bom = fxraw.startswith(b'\xef\xbb\xbf')
    for fid in group_fixtures:
        m = re.search(r'<Fixture Id="%d">(.*?)</Fixture>' % fid, fx, re.S)
        body = m.group(1)
        tpl = re.search(r'<Cue id="%d".*?</Cue>' % TEMPLATE_CUE, body, re.S).group(0)
        inserts = ''
        for li, (name, pid, cue_ids, hidx, cues) in enumerate(lists_created):
            for ci, (legend, fade, fval, tspec, bval) in enumerate(cues):
                cid = cue_ids[ci]
                if fid == DIM_FIX:
                    fpid, fcid = PALS[FPAL[fval]]
                    inserts += rebuild_cue(tpl, cid, {'Dimmer': fval}, {'Dimmer': (fpid, fcid)})
                elif fid in PARS:
                    vals, ref = Tresolve(tspec)
                    refs = {a: ref for a in vals} if ref else None
                    inserts += rebuild_cue(tpl, cid, vals, refs)
                else:
                    inserts += rebuild_cue(tpl, cid, {'Dimmer': float(bval)}, None)
        fx = fx.replace(m.group(0), '<Fixture Id="%d">%s%s</Fixture>' % (fid, body, inserts), 1)
    files[fx_path] = (b'\xef\xbb\xbf' + fx.encode('utf-8')) if bom else fx.encode('utf-8')

# ---- repack & verify -------------------------------------------------------
buffer = io.BytesIO()
with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as dest:
    for name, content in files.items():
        dest.writestr(name, content)

with zipfile.ZipFile(buffer) as check:
    assert check.testzip() is None
    show = ET.fromstring(check.read('Show.xml'))
    for name, pid, cue_ids, hidx, cues in lists_created:
        pb = show.find('.//Playback[@Id="%d"]' % pid)
        assert pb is not None and pb.get('Legend') == name and pb.get('PlaybackType') == 'PlaybackTypeCueList', name
        assert pb.get('StopOnFinalStep') == 'True' and pb.get('GoOnFire') == 'True'
        assert len(pb.findall('Cue')) == len(cues), name
        hd = show.find('.//cueListHandle[@titanId="%d"]' % pid)
        assert hd is not None and hd[0].get('index') == str(hidx[1]) and hd[0].get('page') == str(hidx[0]), name
    fx0 = ET.fromstring(check.read('Fixtures/Fixtures[Universe=0;Output=Dmx].xml'))
    fx1 = ET.fromstring(check.read('Fixtures/Fixtures[Universe=1;Output=Dmx].xml'))
    for name, pid, cue_ids, hidx, cues in lists_created:
        for cid in cue_ids:
            assert fx0.find('.//Fixture[@Id="%d"]//Cue[@id="%d"]' % (DIM_FIX, cid)) is not None, cid
            assert fx0.find('.//Fixture[@Id="%d"]//Cue[@id="%d"]' % (PARS[0], cid)) is not None, cid
            assert fx1.find('.//Fixture[@Id="%d"]//Cue[@id="%d"]' % (BEAMS[0], cid)) is not None, cid
    work.write_bytes(check.read('Show.d4b'))
db = sqlite3.connect(work)
assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
for name, pid, cue_ids, hidx, cues in lists_created:
    assert db.execute('SELECT Legend FROM PlaybackCueLists WHERE Id=?', (pid,)).fetchone()[0] == name
    assert db.execute('SELECT count(*) FROM PlaybackCueListCue WHERE PlaybackId=?', (pid,)).fetchone()[0] == len(cues)
    for ci, cid in enumerate(cue_ids):
        assert db.execute('SELECT count(*) FROM FixtureCues WHERE CueId=?', (cid,)).fetchone()[0] == 38, (name, cid)
        row = db.execute('SELECT CueNumber, "Trigger", Fade, Legend, LinkOffsetTime FROM PlaybackCueListCue WHERE Id=?', (cid,)).fetchone()
        trg_db, trg_xml, offset = timing_plan(cues)[ci]
        assert row[0] == ci + 1 and row[1] == trg_db and struct.unpack('<iq', row[2])[1] == int(round(cues[ci][1] * 1e7)) and row[3] == cues[ci][0]
        assert struct.unpack('<iq', row[4])[1] == int(round(offset * 1e7)), (name, cid, row[4], offset)
db.close()
work.unlink()
with OUT.open('xb') as dest:
    dest.write(buffer.getvalue())
total = sum(len(l[2]) for l in lists_created)
print('OK ->', OUT.name, len(buffer.getvalue()), 'bytes')
print(len(lists_created), 'cue lists,', total, 'cues')
for name, pid, cue_ids, hidx, cues in lists_created:
    print('  RollerA page %d fader %d  user %d  %s  (%d cues)' % (hidx[0] + 1, hidx[1] + 1, 2001 + lists_created.index((name, pid, cue_ids, hidx, cues)), name, len(cues)))
