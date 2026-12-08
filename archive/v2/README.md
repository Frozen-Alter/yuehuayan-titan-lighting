# Avolites Tiger Touch 演出编程与 AI 交接指南

适用样本为 Windows 上的 Titan Simulator 10.1.87.2，模拟面板选 Tiger Touch。现场实体控台版本待确认。把本目录整体交给下一位 AI，它可以读取样例、重排时间、分析现场工程并按下列步骤扩展。

## 1　直接复制给下一位 AI

> 先阅读 README.md 和 titan_show.py。目标是交付能由指定版本 Titan 加载的独立 .d4z 演出工程。先识别我提供的现场工程、版本、灯具和可用回放，保留原工程，另存新文件。根据节目音乐或时间表整理每个 Cue 的开始时间、渐变、灯组、颜色、位置和结束动作。优先用匹配版本的模拟器编程并保存。若用脚本，应从实际工程读取 ID、映射和计时格式，做修改前后差异检查。请交付工程、启动方法、推杆位置、预期时间表和验证结果。分别报告文件检查、模拟器试播、实体控台验证。缺少环境就明确说明卡在哪一步。现场加载、启动输出和修改运行中工程须由现场人员安排。

## 2　先跑通随包示例

| 文件 | 用途 |
|---|---|
| Titan30s.d4z | 以 Avolites Demo Show 为底稿的测试副本，沿用演示灯具、场景及其他回放 |
| titan_show.py | Python 3.9 以上，仅用标准库。默认只读，指定输出才生成新文件 |

本次验证了 ZIP、XML、内嵌 SQLite 以及四段时间计算。模拟器接口曾返回 Titan is unavailable，尚未验证实际加载、颜色输出、推杆启动和停止。样例保留演示工程的配接，只适合先在离线模拟器试验。

1. 备份正在编辑的工程。把样例放进 Windows 文档目录下的 Titan/Shows，或复制到 U 盘根目录。保持 .d4z 完整。
2. 在虚拟面板按 Disk，在触摸屏选 Load Show，选磁盘并找 Titan30s 或内部名称 Titan 30s Test 001。
3. 找 TEST 30s，用户编号 5。样例映射为 RollerA、page 0、index 7，通常对应第 1 页第 8 个推杆。若布局不同，用 Show Library 或 Playback View 按名称查找。
4. 在隔离的模拟器中打开 Playback View 和 Channel Grid。有舞台模型时再打开 Capture Visualiser。确认列表停在开头，按 Clear 清空测试编程器，推起该重放。样例设置 GoOnFire=True，先观察第一步是否已启动，避免重复按 Go 跳步。
5. 对照下表计时。最后保持绿色，需要熄灯时拉下并释放该重放，检查其他重放的亮度贡献。若要自动熄灯，另录一条明确写入目标灯具亮度 0 的结束 Cue。
6. 在 Titan 内 Save As 另存，再加载、复播。记录软件版本和结果。

| Cue | 开始 | 渐变结束 | 前一步渐变结束后等待 | 预期场景 |
|---|---:|---:|---:|---|
| 1 | 0 s | 2 s | 0 s | Orange Look 橙 |
| 2 | 10 s | 12 s | 8 s | Blue 蓝 |
| 3 | 20 s | 22 s | 8 s | Magenta 品红 |
| 4 | 28 s | 30 s | 6 s | Green 绿 |

30 秒指最后一次渐变完成。列表设置 StopOnFinalStep=True。实际效果还取决于跟踪、单属性时间、速度倍率和其他活动重放。

## 3　从现场取得可用底稿

在实体控台插 U 盘，Disk → Save Show → Removable Disk，输入独立名称并确认。复制生成的完整 .d4z。另记控台型号、Titan 完整版本、舞台左右方向、灯位图、节目音频最终版、起点、结束时要保持亮灯还是熄灯。已有定位素材时请注明主唱、舞台中心等名称。

同型号灯具可能使用不同通道模式。核对灯具型号、模式、数量、DMX 线路与起始地址、灯组、位置素材、总控、已有回放和空闲推杆。单个灯库文件只描述灯具的通道能力。现场定位和编排依赖实际工程。优先用与现场相同版本的 Titan，较新版本保存的工程可能无法回载到旧控台。

## 4　用模拟器制作新节目

Touch Display 负责选择灯具、查看属性和菜单。Virtual Panel 提供 Patch、Record、Clear、Disk、Go 和推杆。Avo 是组合键，Avo + Exit 返回主菜单。若窗口最小化先恢复。自动操作时每次切换菜单后重新读取界面。遇到权限等级不同导致操作失败，记录具体待手动完成的步骤。

1. Disk → Load Show 打开现场副本，再 Save As。完全从零练习才使用 New Show，它会清空当前配接和编程。
2. 缺少灯具时，Patch → Fixtures，选择厂家、型号、模式、线路、地址和数量，点空灯具格。练习也可只配接 Dimmer。按灯位建立 Groups。
3. 选灯或灯组，在离线环境用 Locate 检查默认状态。I 调亮度，P 调方向，C 调颜色，G 调图案，B 调光束。Shapes + Effects 可编动态效果。常用颜色和位置存为 Palette，便于现场统一修正。
4. 调好第一幕，Record → Create Cue List，按空闲推杆的蓝色选择键。按屏幕提示确认记录模式，检查第一条是否已写入。继续调下一幕，按同一选择键追加，结束后 Exit。给列表和每一步命名。
5. 在 Playback View 编辑 Link、Link Offset、Delay、Fade。第一步设置明确的初始状态。Titan 跟踪模式会继承前面写入的值，换场时显式处理要关闭的亮度和动态效果。Clear 清理编程器后从头试播。
6. 需要整场自动播放时，设置首步启动方式和后续链接，再设置末步停止。检查速度倍率为正常速度。若希望推杆一推就启动，核对 Go On Fire。若选择人工启动，推起重放后按 Go。
7. Disk → Save Show 或 Save As 保存，重新加载试播。上台前备份现场当前演出，并核对 Load Show 的 DMX 输出设置选项。加载整个演出会切换当前工程。

## 5　把音乐时间点转换成 Cue

先记录每个目标开始时刻 S、Delay 和 Fade。以同一个音乐零点计时。建议让 AI 输出列为「序号、开始秒、灯组、亮度、颜色素材、位置素材、效果、渐变秒、触发方式、偏移秒、备注」的表。

- Wait For Go 等待人工指令，适合主持、台词和临时延长。
- Link With Previous 从上一条开始计时。偏移秒 = 本条开始 − 上条开始。
- Link After Previous 从上一条 Delay In 和 Fade In 完成后计时。偏移秒 = 本条开始 − 上条开始 − 上条 Delay In − 上条 Fade In。这里按普通秒值、正常速度计算。算出负数时，可缩短渐变或改用 With Previous 并检查重叠。
- 要让颜色在重拍时已经到位，将渐变开始时刻提前。固定间隔自动播放需要人工对齐起点。若必须跟随音乐暂停、跳转，使用控台支持的外部时间码，核对源、帧率、偏移和重新定位行为。Titan 10.1 可按 Cue List 编排，图形化 Timeline 从 v15 引入。

## 6　另一位 AI 怎样实际运行脚本

在解压目录打开终端，以下相对文件名均以该目录为准。Windows 可将 python 换为 py -3 或 Python 解释器完整路径。

~~~powershell
python titan_show.py Titan30s.d4z
python titan_show.py Titan30s.d4z --out Repeat30.d4z
python titan_show.py Titan30s.d4z --starts 0 4 9.5 14 --out Custom16.d4z
python titan_show.py "Avolites Demo Show.d4z" --out FromDemo.d4z
python titan_show.py "Stage.d4z"
~~~

最后两条分别需要用户提供原版 Demo 和现场 Stage 文件。只读命令列出工程信息、可识别的 Cue List、映射、时间和灯具数据文件路径。现场工程结构若不同，先检查归档目录。脚本没有自动还原完整配接表。

写入仅支持两个已核对 SHA256 的输入，即随包样例和本机对应版本的原始 Demo。每次从其中一个输入重新生成，使用新输出名。四个时间为开始秒，首个为 0，相邻至少 2 秒，支持毫秒。颜色沿用样例，每条渐变固定 2 秒。自定义结果内部名称为 Titan Custom Cues1，推杆名 TEST Custom，建议在 Titan 里另存为唯一名称。多次生成的内部名称可能重复。

实测原版 Demo 可生成 30 秒结构，自定义例子在 16 秒结束。输出路径已存在会拒绝覆盖。SHA256 不匹配时先进行只读分析，按实际版本另写适配逻辑。

## 7　工程内部结构与扩展方法

以下来自本机样例的逆向观察，适用范围为这个文件结构。Avolites 可能在不同版本改变存储方式。

| 位置 | 本例含义 |
|---|---|
| show.xml | 演出元数据、Playback、Cue、手柄映射等 |
| show.d4b | 二进制容器，包含 SQLite 和其他数据段 |
| Fixtures/*.xml | 按线路等组织的灯具数据，可按 Fixture Id、Cue id、Control ID 对照属性 |
| ServerFixtures.xml、GlobalSharedFixtures.xml | 相关灯具数据 |
| CaptureShow.c2p | 样例中的 Capture 场景 |

### 已经实现的修改

1. 读取 ZIP，检查 CRC 和输入摘要。保留归档根目录结构、其余成员内容及二进制容器前后数据。
2. 样例内 SQLite 文件头出现在 show.d4b 字节偏移 56，前 8 字节的小端长度值为 15785984。提取副本，用 sqlite3 修改。不同工程必须重新定位并确认边界。
3. 从 XML 的 cueListHandle.titanId 关联 Playback.Id，再以 PlaybackId 和 Cue.Id 对应数据库记录。样例列表内部 ID 为 39784，四条 Cue 为 39786 至 39789。用户编号 5、推杆序号 8、内部 ID 各有用途。
4. 修改 PlaybackCueLists 的 Legend 和 StopOnFinalStep，以及 PlaybackCueListCue 的 LinkOffsetTime。样例 Trigger=2 对应 LinkAfterPrevious。普通秒值在本例编码为 12 字节，Python 表达式为 struct.pack('<iq', 0, 秒数乘以一千万后的整数)。AsIn、Global、百分比等特殊值需独立分析。
5. 提交并完成 WAL checkpoint，关闭连接后重新读取数据库。当前实现检查长度相同，再放回原位置。同步修改 show.xml 对应属性以及样例二进制尾部的等长 ASCII 工程名。其他长度的名称建议交由模拟器另存处理。
6. 重新解包输出文件，从成品提取 SQLite，做 integrity_check，逐条比对 XML 与数据库中的名称、触发方式及时间，并检查其他归档成员内容。最后在目标软件加载验证。

### 扩展到真正的新场景

最稳妥的做法是在目标版本 Titan 中制作一个小样。先保存 A，然后只改一个参数再保存 B。例如把一台灯的亮度从 20% 改为 60%。对比两份工程的 XML、SQLite 表和二进制段，排除自动保存时间等噪声。分别为颜色、位置、调光、增加 Cue、停止效果和新推杆建立对照。

重点核对 Fixtures、FixtureCues(FixtureId,CueId,Data)、PlaybackCueLists、PlaybackCueListCue、ID 分配、手柄映射和素材引用。FixtureCues.Data 属于二进制数据。仅改 Legend 只能更改名称。要新增灯光内容，优先让 Titan 原生 Record 写入，再做时间调整。复制复杂 Cue 时需处理跟踪、形状、自动加载和引用依赖。未知字段原样保留。

### 可选的本机 Web API

模拟器正在运行时，可在运行它的电脑上只读测试。127.0.0.1 指该电脑自身。远程操作需要目标主机的实际地址和对应版本支持。下列路径参考较新版文档，逐项核实 10.1 的响应。

~~~powershell
curl.exe --noproxy "*" --max-time 5 http://127.0.0.1:4430/titan/get/Show/ShowName
curl.exe --noproxy "*" --max-time 5 http://127.0.0.1:4430/titan/handles/Playbacks/0
~~~

先核对返回的工程名称、句柄组和页码。若返回 Titan is unavailable，记录服务可达、引擎读取失败，改用模拟器界面。HTTP 成功也要检查正文。远程触发一次回放与把动作写入可随 U 盘移植的工程是两项独立验证。需要独立运行时，在 Titan 保存完整 Cue List，关闭外部脚本后重载试播。

## 8　交付验收

- 文件检查：记录源文件摘要、版本、输出名、改动字段、时间表和未解析项。
- 模拟器检查：加载、核对配接和推杆、从头播放、检查亮度与效果、末步停止、再次启动、保存后重新加载。
- 现场检查：由操作员在排练时备份原工程，确认输出线路和灯位，核对实际时间及结束状态，准备恢复原工程。若只完成文件检查，标注“待试加载”。

官方参考：[Cue 列表计时](https://manual.avolites.com/docs/12.0/cue-lists/cue-list-timing/) · [工程保存与加载](https://manual.avolites.com/docs/13.0/titan-basics/loading-and-saving-shows/) · [Web API](https://api.avolites.com/14.0/) · [Titan PC Suite 各版本](https://www.avolites.com/support/all-titan-pc-suite-downloads/)。手册版本与现场可能不同，按实际菜单核对。

## 9　新增颜色素材和修改单灯的实验

附加文件 palette_test.py 和 Palette60.d4z。脚本以同目录原始 Titan30s.d4z 为唯一输入，使用普通 Python 运行，保留断言。复现时将脚本和输入复制到新目录再运行 python palette_test.py，已有输出会阻止覆盖。此新样例可用 titan_show.py 只读检查。

新增 Colours 第 1 页第 28 格 AI Blue，用户编号 999。克隆蓝色素材 10 的 Global/Shared 数据，保留相同颜色，分配独立 Playback 46484 和 Cue 46485。同步新增 IdPool、Handles、PlaybackPalettes、PlaybackPaletteCue、两条 FixtureCues，以及 show.xml 和 GlobalSharedFixtures.xml 对应条目。测试推杆仍为 TEST 30s。

在列表用户编号 5 的第一步，仅改灯具用户编号 20（内部 1691，Robe Robin 600 LED Wash）。亮度 60%，RGB 为 0、19.33、100，引用新素材。亮度直接记录到 Cue。其他灯仍沿用原场景。第 2 步本来就是蓝色，请在前 10 秒观察区别。

本样例对比同一灯具相邻两条 Cue 的 BLOB 和 XML，确认差异集中在 Cue ID、颜色显示和 RGB 值及引用。Dimmer 在本条记录偏移 70 处为小端 float32，RGB 引用为两个连续小端 uint32。偏移取决于记录内容，不能直接套用到其他灯具。下次应通过目标工程的对照样本确认通道、Function、色彩模型、素材作用范围和编码。

已重新读取 ZIP、XML、SQLite 数据并核对目标记录。尚待离线模拟器验证加载、素材调用、实际输出和另存重开。建议单独选中 20 号灯并调亮后调用 AI Blue，再清空编程器并测试列表。此样例只演示从已有蓝色克隆独立素材并在 Cue 中引用，任意新颜色及其他型号仍需进一步验证。

## 10　给接手 AI 的写入步骤

从本节和 palette_test.py 开始。完整复现时，在新目录放入 Titan30s.d4z 和 palette_test.py，运行 python palette_test.py。默认输出 Palette60.d4z，包内已有上次生成的样本。使用普通 Python 运行，保留 assert。脚本绑定原始样例的 SHA256，现场工程请另写适配代码。

### 先分清编号

|对象|界面编号或位置|内部 ID|
|---|---|---|
|目标灯 Robe Robin 600 LED Wash|灯号 20|Fixture 1691|
|TEST 30s 列表|用户编号 5，第一页第八推杆|Playback 39784|
|要改的第一步、提供蓝色的第二步|Cue 1、Cue 2|39786、39787|
|原蓝色素材|10|Playback 5358，内部 Cue 5359|
|新增 AI Blue|999，Colours 第一页第 28 格|Playback 46484，内部 Cue 46485|

### 新建独立 Palette

1. 按灯具类型、属性组和素材作用范围选模板。样例沿用 Global/Shared 蓝色，复制后有独立编号，颜色与源素材相同。
2. 查询 IdPool 和 XML ReservedIds，分配两个空闲 ID。检查用户编号和目标格空闲。克隆 PlaybackPalettes、PlaybackPaletteCue、Handles 和两条共享 FixtureCues，更新关联键。样例的两个共享记录对应 873、1645，内部 Cue ID 也写在各自 Data 的第 12 字节偏移处。
3. 同步 show.xml 的 ID 池、Playback、子 Cue 和 paletteHandle。GlobalSharedFixtures.xml 同步场景映射及两条素材 Cue。保留源素材供原节目使用。
4. 要创建全新色值，建议在模拟器选目标灯，设置颜色，以只含 Colour 的属性掩码录到空素材格，再将它应用到目标 Cue。若继续研究文件写入，分别对红、绿、蓝做单变量另存对照，定位共享素材本体、引用灯具的缓存值及预览色。按实际灯具区分 RGB、RGBW、CMY 和色轮。

### 给指定 Cue 写颜色和亮度

定位 FixtureCues 中同时满足 FixtureId=1691、CueId=39786 的记录。比较同灯第二步，确认非颜色属性一致后，借用第二步颜色数据，保留第一步身份。将三处素材引用指向新增素材，亮度单独写入 Cue。同步对应线路 XML 中同一 Fixture、Cue 的 Dimmer、Red、Green、Blue 和 CueColour。

以下偏移从本例单条 Data 的第 0 字节计算。每项均为小端，其他记录须重新定位。

|字段|偏移|编码与写入值|
|---|---:|---|
|内部 Cue ID|12|uint32，39786|
|Dimmer|70|float32，60.0|
|红、绿、蓝|155、184、213|float32，0、19.33、100|
|各颜色素材引用|159、188、217|每处两个 uint32，46484 和 46485|

XML 中 Dimmer 的 Range 为 60.000，RGB 的 PaletteId 为 46484.46485。CueColour 只负责颜色显示。要改为其他亮度，例如 35%，在脚本副本中同时调整 struct.pack 的目标值、XML 的目标 Range、回读断言和输出文件名。保留原始 100% 匹配条件。切勿全局替换数字。

### 换成用户现场工程

按实际编号解析灯具型号、模式、DMX、目标 Cue 和素材。检查该步是显式记录还是继承前步。缺少属性记录时优先在 Titan 中先录出对应属性作为模板。比较二进制前后差异，保留位置、图案、其他灯和其他 Cue。核对后续跟踪影响。若新增整条 Cue，还需处理顺序、时间、引用和 ID 分配。

交付时分别注明静态检查、模拟器加载、实机试播状态。随包案例已有此前的文件检查记录，模拟器和实体控台播放待验证。本次文档更新未重跑测试。

### 可直接发给下一位 AI

> 阅读第 9、10 节和 palette_test.py。请先列出我的现场工程中灯具、Palette、Cue 和推杆之间的实际对应关系，再按要求新增独立素材并写入指定灯具的颜色和亮度。输出新的 .d4z、修改清单和播放方法。样例的固定偏移、ID 和共享记录仅供对照。对未知编码优先使用 Titan 原生录制。说明哪些结果已验证。
