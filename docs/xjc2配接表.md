# xjc2 晚会灯光工程 — 配接表与工程信息

> 来源：`xjc2 [Initial Version].d4z`（SHA256: 736a6dd5…c3946）
> 控台：Tiger Touch Titan ｜ 软件版本：**Titan v11.1.26.5** ｜ 演出名：xjc2
> 提取日期：2026-12-05

## ⚠️ 版本兼容性警告

本工程由 **Titan v11.1** 保存，本机模拟器为 **v10.1.87.2**。
Titan 规则：旧版本软件**无法加载新版本保存的工程**。
→ 本机需安装 Titan PC Suite v11.1（与控台一致）才能直接加载此工程。

## 一、灯具配接表（共 46 台，两条 DMX 线路）

### Line 1（Universe 0）：Dovefen DF354-B 帕灯 × 33 + 调光 × 1

| 灯号 | DMX 地址 | 灯具 | 通道模式 |
|---:|---:|---|---|
| 1 | 1 | Dovefen DF354-B | 8CH |
| 2 | 9 | Dovefen DF354-B | 8CH |
| 3 | 17 | Dovefen DF354-B | 8CH |
| 4 | 25 | Dovefen DF354-B | 8CH |
| 5 | 33 | Dovefen DF354-B | 8CH |
| 6 | 41 | Dovefen DF354-B | 8CH |
| 7 | 49 | Dovefen DF354-B | 8CH |
| 8 | 57 | Dovefen DF354-B | 8CH |
| 9 | 65 | Dovefen DF354-B | 8CH |
| 10 | 73 | Dovefen DF354-B | 8CH |
| 11 | 81 | Dovefen DF354-B | 8CH |
| 12 | 89 | Dovefen DF354-B | 8CH |
| 13 | 97 | Dovefen DF354-B | 8CH |
| 14 | 105 | Dovefen DF354-B | 8CH |
| 15 | 113 | Dovefen DF354-B | 8CH |
| 17 | 121 | Dovefen DF354-B | 8CH |
| 54–70 | 129–257（每台+8） | Dovefen DF354-B ×17 | 8CH |
| 71 | 300 | Generic Dimmer | 1CH |

### Line 2（Universe 1）：GTD-230 BEAM 摇头光束灯 × 12

| 灯号 | DMX 地址 | 灯具 | 通道模式 |
|---:|---:|---|---|
| 26 | 1 | GTD-230 BEAM | Standard 15CH |
| 27 | 16 | GTD-230 BEAM | Standard 15CH |
| 28 | 31 | GTD-230 BEAM | Standard 15CH |
| 29 | 46 | GTD-230 BEAM | Standard 15CH |
| 30 | 61 | GTD-230 BEAM | Standard 15CH |
| 31 | 76 | GTD-230 BEAM | Standard 15CH |
| 32 | 91 | GTD-230 BEAM | Standard 15CH |
| 33 | 106 | GTD-230 BEAM | Standard 15CH |
| 34 | 121 | GTD-230 BEAM | Standard 15CH |
| 35 | 136 | GTD-230 BEAM | Standard 15CH |
| 36 | 151 | GTD-230 BEAM | Standard 15CH |
| 37 | 166 | GTD-230 BEAM | Standard 15CH |

> 注：DF354-B 用户灯库原厂为 Dovefen（自定义 .d4）；GTD-230 BEAM 为 GTD Lighting 自定义灯库（15 通道，含 100 个通道功能定义）。

## 二、已有回放（当前手动模式）

- **24 个单步 Cue**（用户编号 1–10、18、19、26–30、32、34–39）：往年手动操作的推杆程序
- **8 个素材 Palette**（用户编号 1–3 及若干内置）：颜色/位置/光束预设
- **1 个 Keyframes 动态效果**
- **无 Cue List**：尚未建立自动化程序列表 → 这正是本次改造要新增的

## 三、自定义灯库文件（已从工程中导出）

| 文件 | 内容 |
|---|---|
| `Dovefen_DF354-B.d4` | 多芬 8 通道帕灯（Dimmer + 颜色通道组） |
| `GTD Lighting_GTD-230 BEAM.d4` | 230W 光束灯 15 通道完整定义 |
| `Generic_Dimmer.D4` | 通用调光（随工程携带） |

已安装到：`C:\Users\froze\Documents\Titan\Personalities\`
重启模拟器后 Patch 菜单可选 Dovefen / GTD Lighting 厂商。

## 四、下一步

1. 升级本机至 Titan PC Suite **v11.1**（与控台版本一致），加载 xjc2 工程进行离线编程
2. 或保持 v10.1，用以上配接表在新工程中重建配接（灯库已就位）
3. 提供节目效果表 + 音乐时间点 → 生成逐节目 Cue List
