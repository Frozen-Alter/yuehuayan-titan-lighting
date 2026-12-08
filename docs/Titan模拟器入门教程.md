# Avolites Titan 模拟器中文入门教程（v10.1）

> 适用软件：Titan PC Suite v10.1（已安装于 `C:\Program Files (x86)\Avolites\`）
> 适用场景：无实体控台，用电脑学习 Titan 系统、预编演出、配合 Visualiser 预演

---

## 目录

1. 启动与激活
2. 界面与基本操作约定
3. 配灯（Patch）
4. 控制灯具与素材（Palette / Group）
5. 编程序（Cue / Chase）
6. Visualiser 3D 预演
7. 保存与加载演出（Show）
8. 常见问题

---

## 1. 启动与激活

### 启动顺序（重要）

1. 开始菜单 → **Avolites** → **Titan Simulator**
2. 稍等片刻，任务栏会先出现一个 **Titan Mobile 窗口** —— 这个窗口**不能关闭**，使用期间必须一直开着，否则模拟器会输出随机乱码 DMX
3. 随后出现 Titan 启动界面，选择要模拟的控台面板：
   - **Tiger Touch**（老虎触摸，国内最常用，推荐新手）
   - **Pearl Expert**（珍珠专家）
   - **Titan Mobile**（无屏幕的面板）
   - **Sapphire Touch**（蓝宝石）
   - **Arena** / **Quartz** 等
4. 用鼠标点击面板上的按键和屏幕即可操作，也可以用实体键盘快捷键

### 首次激活

- 首次运行会弹出 **Authenticator** 激活窗口
- 联网激活：输入 Avolites 官网账号密码即可（需先在 avolites.com 免费注册）
- 手动激活：记下窗口中的机器码（形如 XXXX-XXXX-XXXX），到官网登录后换取激活码填回
- 激活后保持系统日期时间正确，以后离线也能用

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
| Playback | 回放缓存（推杆程序） |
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

配灯 = 告诉控台"接了哪些灯、各在什么地址"。

### 3.1 进入配灯

1. 按 **Patch** 键 → 屏幕菜单选 **Patch Fixtures**（配接灯具）
2. 厂商列表中选择灯具厂商，如 **Generic**（通用）→ **Dimmer**（调光），或具体厂商如 Martin、Robe、Clay Paky 等
3. 选择具体型号和通道模式（Mode），如 16bit / Standard

### 3.2 设置参数

- **DMX Line**：DMX 线路，默认 Line 1
- **Address**：起始地址，如 1、17、33……（按灯具通道数间隔）
- **数量**：一次可配多台灯（连续排地址）
- **User Number**：用户编号（选灯时用的号码），一般保持默认自动编号

### 3.3 完成配灯

- 点击屏幕右下角 **Patch Fixture** 确认
- 按 **Exit** 返回，打开 **Fixture** 窗口可看到已配的灯具列表

### 3.4 找不到的灯具（灯库导入）

- 下载 `.d4` / `.r20` 灯库文件，放入 `C:\Program Files (x86)\Avolites\Titan\FixtureLibrary`
- 或用开始菜单的 **Personality Builder** 自己编写灯库
- 重启模拟器后即可在 Patch 列表中找到

---

## 4. 控制灯具与素材

### 4.1 选灯与定位

1. 在 **Fixture** 窗口点击灯具，或数字键盘输入灯号 + **Enter**
2. 按 **Locate**：灯具点亮、光路回中（Pan/Tilt 归零、亮度开满）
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

## 5. 编程序（Cue / Chase）

### 5.1 记录单步场景（Cue）

1. 选灯、调效果
2. 按 **Record** → 屏幕出现记录选项：
   - **Record by Fixture**：按灯具记录（推荐，换灯号不影响）
   - **Record by Channel**：按通道记录
3. 点击一个空 **Playback 推杆** 上方的按键 → 完成记录
4. 按 **Clear** 清空编程器
5. 推起该推杆 → 场景输出

### 5.2 编追逐效果（Chase）

1. 做好第一步效果 → **Record** → 点推杆键，记录为第 1 步
2. 改效果（比如换个位置/颜色）→ **Record** → 屏幕选 **Append Step**（追加步骤）→ 同一推杆
3. 重复追加多步
4. 推起推杆，灯按步骤循环跑动
5. 调整跑速：推杆上方转轮 / **Time** 菜单设置 Speed、Xfade（交叉淡化）

### 5.3 内置效果（Shapes）

- 按 **Shapes and Effects** → **Shape Generator** → **Create**
- 选灯后选形状：Circle（圆）、Pan Saw（摆动）、Rainbow（彩虹色）、Dimmer Spread（亮度追逐）……
- 调整 Size（幅度）、Speed（速度）、Spread（相位差）即可生成动态效果，同样可记录到推杆

### 5.4 编辑已存程序

- 按住推杆上方键不放，或 **Open/View** + 点推杆 → 查看/编辑步骤
- 可修改每步时间、删除步骤、插入步骤

---

## 6. Visualiser 3D 预演

Visualiser（Capture 内核）可以在电脑里建一个虚拟舞台，实时看到灯光效果。

### 6.1 打开 Visualiser

1. 点击工作区右上方的 **打开工作区窗口**（Open Workspace Window）
2. 翻页（Next）找到 **Visualiser**，点击调出窗口
3. 窗口右上角 **!** 号按钮可切换视图布局：左上/右上/全屏/四分屏等

### 6.2 灯具自动出现

- 配好灯（Patch）后，灯具会**自动**出现在 Visualiser 里
- 选中灯具后可拖动改变排列位置、朝向，模拟真实舞台吊挂

### 6.3 视角操作

- 鼠标左键拖动：旋转视角
- 右键拖动 / 滚轮：平移、缩放
- 常用视角：Front（正面）、Top（顶视）、Camera 预设位

### 6.4 实时联动

- 控台里做的任何操作（Locate、跑 Chase、Shapes）都会实时反映在 Visualiser 中
- 无实体灯光时，这就是最好的编程验证工具

### 6.5 外部可视化软件

- 也可通过 **Art-Net / sACN** 把 DMX 输出到 Capture、WYSIWYG、LightConverse 等专业软件
- 注意：无硬件时模拟器会周期性发送随机干扰值（spoiler），干扰过后再继续编程

---

## 7. 保存与加载演出（Show）

### 保存

- 按 **Disk**（或菜单里的 Show 选项）→ **Save Show**
- 输入演出名 → 确认，保存为 `.d4z` 文件
- 建议另存一份到 U 盘：演出文件可直接拷到任何 Titan 实体控台加载

### 加载

- **Disk** → **Load Show** → 选择演出文件
- 控台演出文件在模拟器与实体控台（Tiger Touch、Pearl Expert 等）之间完全通用

---

## 8. 常见问题

**Q：打开软件后输出乱码 / 灯具不受控乱跳？**
A：检查任务栏的 Titan Mobile 窗口是否被关了；或者被 spoiler 干扰，等几秒恢复。正确启动顺序见第 1 节。

**Q：提示 Dongle Not Found？**
A：模拟器模式可忽略；若接了 T1/T2/Mobile 硬件，打开 **Usb Expert Console** → Service → Update Now 更新固件。

**Q：找不到某品牌灯具？**
A：到 Avolites 官网下载 Fixture Library 灯库包，或用 Personality Builder 自写灯库，放入 FixtureLibrary 目录后重启软件。

**Q：推杆推起来没反应？**
A：先按 **Clear** 清空编程器；确认推杆页（Page）没翻错；确认程序记录时选的是该推杆。

**Q：模拟器能控制真灯吗？**
A：可以。通过网口 Art-Net / sACN 节点输出 DMX；接 Editor AvoKey / T1 / T2 后无干扰输出。

---

*教程整理：基于 Avolites Titan v10.1 官方手册及国内控台教学资料*
