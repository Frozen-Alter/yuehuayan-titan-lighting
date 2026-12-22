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
