# Avolites Titan 模拟器入门教程（v11.1）

本项目使用 Titan PC Suite 11.1 和 Tiger Touch 面板。首次预演可直接加载演出版，核对推杆位置和 Cue 触发。第 3 至 5 节供练习配接、素材和编程时查阅。

## 1. 启动模拟器并打开演出版

1. 在 Windows 开始菜单打开 **Avolites → Titan Simulator**，选择 **Tiger Touch**。将虚拟面板（Virtual Panel）和触摸屏窗口并排显示。
2. 如有未保存的修改，先保存当前工程。按 **Disk → Load Show**，加载 `shows/xjc2_CueLists_v1.d4z` 的副本。保留控台原始备份，练习时另存工程。
3. 在 **RollerA 第 2 页**找到第 1 根推杆，确认名称为「02 黎明前线」、用户号为 2001。在 Playback View 中对照[全部节目编程清单](全部节目编程清单.md)检查触发和偏移。
4. 试播时先检查首条是否已随推杆启动，避免重复按 Go。正常速度下，第二条应在首条启动 13 秒后触发。

> 离线预演时请断开现场 DMX 输出。模拟器的 Offline 模式可能周期性输出随机 DMX 值。

---

## 2. 界面与基本操作约定

### 屏幕布局

- 顶部一排 **工作区窗口按钮**：用于打开 Patch、Fixture、Groups、Palettes、Playbacks 等窗口
- 屏幕上的按键区对应实体控台的按键，鼠标点击 = 按键
- 右下角的 **虚拟推杆/转轮** 可用鼠标拖动

### 常用按键（以 Tiger Touch 面板为例）

| 按键 | 功能 |
|---|---|
| Patch | 进入配灯菜单 |
| Locate | 定位灯具（点亮并回中） |
| Palette | 素材菜单（颜色/图案/位置等） |
| Group | 灯组 |
| Record | 记录程序 |
| Playback | 回放已录制的程序 |
| Clear | 清空编程器 |
| Copy / Move / Delete | 复制/移动/删除 |
| Time | 设置时间参数 |
| Open / View | 查看对象内容 |
| Exit | 退出当前菜单 |
| A–G 软键 | 屏幕两侧对应菜单项 |

### 鼠标替代操作

- 屏幕两侧竖排按钮 = 实体 **软键（Softkey）**，点击即可
- 编码轮（Encoder Wheel）区域：按住鼠标左键上下/左右拖动 = 转动转轮
- 推杆：鼠标拖动推杆帽上下

---

## 3. 配灯（Patch）

加载 xjc2 工程后，按 **Open/View → Patch** 打开 Patch View。对照 [xjc2 配接表](xjc2配接表.md)核对灯号、模式、DMX 线路和起始地址。工程已有 46 台灯具的配接，正常预演无需重新配灯。

### 3.1 在练习工程中新增灯具

1. 按 **Patch**，选择厂商、灯具型号和通道模式。
2. 设置 DMX 线路、起始地址、数量和用户编号。先确认所需通道没有被其他灯具占用。
3. 选择空闲灯具位置完成配接，返回 Patch View 复查。

### 3.2 自定义灯库

本项目的 3 个灯库文件保存在 [Personalities](../Personalities/) 中。若模拟器找不到对应型号，将所需文件复制到当前 Windows 用户的「文档」目录下的 `Titan\Personalities\`，再重启模拟器并核对型号与模式。

---

## 4. 控制灯具与素材

### 4.1 选灯与定位

1. 在 **Fixture** 窗口点击灯具，或数字键盘输入灯号 + **Enter**
2. 按 **Locate**：调用灯具的定位状态，观察亮度与方向
3. 鼠标拖动屏幕上的 **编码轮** 调整属性：Dimmer（亮度）、Pan/Tilt（XY）、Color（颜色）、Gobo（图案）……

### 4.2 属性切换

- 屏幕下方一排属性页：**Dimmer / Position / Colour / Gobo / Beam / Focus** 等
- 点击切换后，编码轮即控制该页属性

### 4.3 素材（Palette）

素材 = 存好的属性预设，方便快速调用。

1. 调好一个颜色（或位置、图案）
2. 按 **Palette** → **Record Palette** → 点击一个空白素材位
3. 素材分三类：**Shared**（同型号灯具通用）、**Normal**、**Global**
4. 使用：选灯 → 打开对应素材窗口（Colour / Position / Gobo）→ 点击素材

### 4.4 灯组（Group）

1. 选中若干灯 → 按 **Group** → **Record Group** → 点空白组位
2. 以后点这个组即可一键选中所有灯
3. 配合 **Fixture Order** 和 **Fan**（发散）可快速做对称效果

---

## 5. 录制程序（Cue / Chase）

### 5.1 记录单步场景（Cue）

1. 选灯、调效果
2. 按 **Record** → 屏幕出现记录选项：
   - **Record by Fixture**：按灯具记录
   - **Record by Channel**：按通道记录
3. 点击一个空 **Playback 推杆** 上方的按键 → 完成记录
4. 按 **Clear** 清空编程器
5. 推起该推杆 → 场景输出

### 5.2 编追逐效果（Chase）

1. 按 **Record → Create Chase**，选择空闲推杆。
2. 调好第一步效果，按该推杆的选择键保存。逐步调整灯光，重复按同一选择键保存后续步骤。
3. 按 **Exit** 结束录制，清空编程器后试播，调整速度和交叉淡化时间。

### 5.3 内置效果（Shapes）

- 按 **Shapes and Effects** → **Shape Generator** → **Create**
- 选灯后选形状：Circle（圆）、Pan Saw（摆动）、Rainbow（彩虹色）、Dimmer Spread（亮度追逐）……
- 调整 Size（幅度）、Speed（速度）、Spread（相位差）即可生成动态效果，同样可记录到推杆

### 5.4 编辑已存程序

- 按住推杆上方键不放，或 **Open/View** + 点推杆 → 查看/编辑步骤
- 可修改每步时间、删除步骤、插入步骤

---

## 6. 用 Capture Visualiser 预演

1. 在 **Open Workspace Window** 中打开 **Capture Visualiser**。
2. 检查灯具模型、位置和朝向是否与舞台相符。可通过 Capture Visualiser Settings 调整舞台和视角。
3. 选中一组灯具，检查亮度、颜色和位置。按 **Clear** 后回放节目，观察灯光变化与音乐标识是否对齐。

预演结果需在彩排时复核，尤其是光束方向、花纹和移动范围。

## 7. 保存与重新加载

- **保存**　按 **Disk → Save Show**，为练习工程取独立名称，保留原始工程和演出版。
- **复查**　通过 **Disk → Load Show** 重新打开刚保存的副本，核对推杆页、首条触发和末条停留状态。

## 8. 常见问题

**找不到节目推杆怎么办？**

先核对文件名。原始备份和素材版都没有这 24 个节目列表。打开演出版后，检查 RollerA 第 2–4 页，按用户号 2001–2024 查找。

**为什么列表会停在某一步？**

在 Playback View 中查看下一条 Cue 的触发设置。Wait For Go 需要人工触发。With Previous 按上一条的开始时间计算偏移。各节目的具体设置见[全部节目编程清单](全部节目编程清单.md)。

**找不到灯具型号怎么办？**

按第 3 节检查自定义灯库目录，重启模拟器后在 Patch 菜单中确认厂商、型号与通道模式。

---

通用操作参考 [Avolites Titan 系列手册](https://www.avolites.com/Portals/0/downloads/manuals/titansuite/TitanManualV11.0.pdf)中的模拟器、配接、Chase、Capture Visualiser 和用户灯库章节。项目的推杆位置和触发参数以演出版工程为准。
