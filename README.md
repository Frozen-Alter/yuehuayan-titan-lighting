# 月华宴 · Avolites Titan 灯光工程

将晚会灯光从 Tiger Touch 控台手动现场操作改造为「编程自动执行」的完整项目：现场工程备份、AI 离线生成的素材与 Cue List、全部节目编程清单，以及可复用的工程生成脚本。

- 控台：Avolites Tiger Touch（Titan v11.1），离线制作使用 Titan PC Suite v11.1 模拟器
- 演出工程：`shows/xjc2_CueLists_v1.d4z` —— 24 个 Cue List、276 个 Cue，覆盖 21 个节目
- 操作方式：每个节目第一条 Cue 手动 Wait For Go（音乐 0:02 按 Go），后续带时间戳的 Cue 按音乐时间 With Previous + Link Offset 自动运行，最后一条自动停止；无时间戳的步骤保留手动 Go

## 目录结构

| 目录 | 内容 |
|---|---|
| `shows/` | 演出工程：控台原始备份、素材版、Cue List 版（演出用） |
| `docs/` | 灯光总表（Excel）、[配接表](docs/xjc2配接表.md)、[全部节目编程清单](docs/全部节目编程清单.md)、[模拟器入门教程](docs/Titan模拟器入门教程.md) |
| `scripts/` | `build_palettes.py` 生成素材，`build_cuelists.py` 生成节目列表。`titan_show.py` 仅用于归档示例，不适用于 xjc2 工程。 |
| `Personalities/` | 自定义灯库：Dovefen DF354-B 帕灯、GTD-230 BEAM 光束灯、Generic Dimmer |

早期试验和格式参考工程已移至仓库同级的 `yuehuayan-titan-lighting-archive/`，分别位于 `archive/v2/` 和 `references/`。《黎明前线》单曲旧稿归档在同一目录下的 `docs/`，演出时统一查阅总清单。归档中的 `SHA256SUMS.txt` 可用于校验文件。

## Capture Visualiser 离线预演

[现场灯位与照片](docs/现场灯位.md)集中记录现场信息及估算参数。[灯位与 Cue 核对页](shows/xjc2_Visualiser_v1.html)下载后可在浏览器中离线打开，切换节目与步骤查看目标值。

| Titan 本机名称 | 项目文件 | 用途 |
|---|---|---|
| YHYVisV31 | [V3.1 色轮修正版](shows/xjc2_Visualiser_v3_1.d4z) | 沿用 V3 场景，仅校正副本内 GTD Colour 的全范围 Raw DMX 输入。继续使用 [V3 档位表](shows/xjc2_Visualiser_v3.html)。 |
| YHYVisV3 | [光束灯预演](shows/xjc2_Visualiser_v3.d4z) | 保留 V2 的 RGBW 顶光和白色面光，为光束灯增加 15 通道摇头、色轮和图案轮映射。[色位与替代图案对照页](shows/xjc2_Visualiser_v3.html) |
| YHYVisV2 | [RGBW 预演](shows/xjc2_Visualiser_v2.d4z) | 使用 Capture LED 模型的 RGBW+I 控制定义，按 DF354-B 的 Dimmer、Red、Green、Blue、White 顺序排列。保留 V1 的外形、位置和光束角。 |
| YHYVisV1 | [亮度预演](shows/xjc2_Visualiser_v1.d4z) | Generic Profile Zoom 单通道模型，供比较或回退。 |

各版均保留演出配接及节目数据。V1 和 V2 的光束灯仅读取亮度粗通道。仅供离线预演，场景禁光不会屏蔽实际 DMX。打开方式及颜色检查见[模拟器教程第 6 节](docs/Titan模拟器入门教程.md#6-用-capture-visualiser-预演)。

生成 V3.1 时，保留 V3，运行 `python scripts/build_visualiser_v3_1.py`。脚本只修改副本内嵌的灯库和控制缓存，外部 .d4 和演出版仍使用原始范围。

生成 V3 时，保留已验证的 V2，运行 `python scripts/build_visualiser_v3.py`。需要本机 Titan 11.1 的 GTD 230 II Beam 模型及同级归档目录的 `references/Avolites Demo Show.d4z`。脚本校验输入版本，借用示例工程的可动灯体外形和连接结构，使用 GTD Standard Mode 控制定义，按用户灯库调整色序与雾化档位。图案轮采用自制替代遮片。脚本也会生成 HTML 对照页。预演角度、焦点和颜色仍需实灯校准。

生成 V2 时，保留 V1，运行 `python scripts/build_visualiser_v2.py`。需要本机 Titan 11.1 的 Capture 灯库。脚本校验原始 V1 场景、33 盏帕灯的通道映射、276 条 Cue 和四个测试素材，并拒绝覆盖同名文件。实际渲染需在模拟器中确认。

如需重新生成 V1，先移走旧 V1 副本，再依次运行 `python scripts/build_visualiser.py` 和 `python scripts/preview_visualiser.py`。生成器只适用于本项目的原始 Capture 模板，修改现场表格格式后需同步核查解析规则。若修改 V1 几何布局，V2 的模板校验会阻止直接沿用旧偏移量。

## 工程版本关系

1. `xjc2 [Initial Version].d4z`：从实体控台导出的原始工程（46 台灯具配接 + 24 个手动单 Cue），SHA256 `736a6dd5…c3946`，请勿覆盖
2. `xjc2_Palettes_v1.d4z`：原始工程 + 13 个素材（10 个顶光颜色、3 个面光亮度）
3. `xjc2_CueLists_v1.d4z`：素材版 + 24 个 Cue List，位于 RollerA 第 2–4 页（用户号 2001–2024）

## 重新生成

```powershell
python scripts/build_palettes.py    # shows/原始工程 -> shows/素材版
python scripts/build_cuelists.py    # shows/素材版 -> shows/Cue List 版
```

输出已存在时脚本拒绝覆盖，修改节目前请先备份并删除旧输出。脚本内置 ZIP CRC、SQLite integrity_check、XML/数据库一致性、逐 Cue 时间回读等静态校验。

## 验证状态

- 素材与 Cue List 已通过模拟器加载验证（推杆位置、触发方式、时间链）
- 光束灯的移动 / 花样 / 频闪等动态效果不在离线生成范围，需现场用 Shapes + Effects 补录到对应 Cue
- 实机彩排前请备份控台当前工程，并逐项核对[彩排通用确认清单](docs/全部节目编程清单.md#彩排通用确认清单)
