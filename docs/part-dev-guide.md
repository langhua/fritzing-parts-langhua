# Fritzing 自定义部件开发指南

本文档总结了为 `fritzing-parts-langhua` 部件库制作 `NFC Coil`（通孔电感）和 `BAT54S`（SOT-23 贴片肖特基双二极管）部件过程中踩过的问题和验证过的做法（最初源自 Aurora Tessellation 项目）。**做下一个部件（TS3A44159 等）时，先读本文，按清单操作，避免重复出问题。**

---

## 1. 核心原则

1. **不要凭空设计 SVG，先抄官方部件**。官方部件（`Fritzing安装目录/fritzing-parts/svg/core/`）的每个视图都是经过验证的格式，直接仿照能避开 90% 的问题。
2. **`.fzpz` 是最终交付物**，Fritzing 通过导入 `.fzpz` 使用部件。`.fzp` + 4 个视图 SVG 是它的内部构成。
3. **连接器（connector）是灵魂**。图标/符号/焊盘画得再好，连接器定义不对，就无法连线/布线。

---

## 2. 文件结构与打包

### 2.1 部件由 5 个文件组成

| 文件 | 作用 |
|---|---|
| `part.<id>.fzp` | 部件清单：元数据 + 视图引用 + 连接器定义 |
| `svg.breadboard.<id>_breadboard.svg` | 面包板视图 |
| `svg.schematic.<id>_schematic.svg` | 原理图符号 |
| `svg.pcb.<id>_pcb.svg` | PCB 焊盘/走线 |
| `svg.icon.<id>_icon.svg` | 部件库图标 |

### 2.2 `.fzpz` 打包规则（已验证）

- `.fzpz` 本质是 zip，**内部文件平铺**，不放子目录。
- 但 `.fzp` 里的 `image=` 引用**必须用子目录路径**：`icon/xxx.svg`、`breadboard/xxx.svg`、`schematic/xxx.svg`、`pcb/xxx.svg`。

```xml
<iconView><layers image="icon/NFC_Coil_xxx_icon.svg">...</layers></iconView>
<pcbView><layers image="pcb/NFC_Coil_xxx_pcb.svg">...</layers></pcbView>
```

> ⚠️ **注意**：`.fzp` 里如果直接写 `svg.icon.xxx.svg`（平铺名），Fritzing 找不到视图 → 部件库图标空白、视图缺失。这是 NFC Coil 第一版"空白方格"的根因。

**仓库目录约定**：
- 源文件（`.fzp` + 4 个 `svg.*` + 生成脚本）放在 `svg/<部件名>/`。
- 打包好的 `.fzpz` 输出到仓库顶层 `fzpz/` 目录（生成脚本里 `OUT_DIR/../../fzpz`），与其他部件一致。
- `.fzpz` 是给 Fritzing 导入的最终交付物。

### 2.3 同一元件的多版本：`<部件名>_rev_N/`（2026-09-16，TX-AH-R900PNR_rev_1）

**「保留原版 + 另开一个 rev 目录」，不要就地改原版**（用户 2026-09-16 定）：

- 目的是让 Fritzing 部件库里**两个版本并存**，旧的工程不受影响；`_rev_N` 目录是**独立部件**
  （自己的 `moduleId`/`PART_ID`、自己的 `.fzpz`），不是原版的补丁。
- **只新生成有差异的视图**，其余视图**复用原版**：在 rev 的 `gen_part.py` 里用 `SRC_DIR` 指向
  `../<原版目录>/`，`reuse_view()` 把原版的 `svg.<view>.<原版id>_<view>.svg` **逐字节复制**
  成 `svg.<view>.<rev id>_<view>.svg`（`.fzp` 的 `image=` 仍写子目录路径）。
- ⚠ **顺序**：面包板视图会**内嵌**本部件的 icon（`_module_icon_group()` 读 `OUT_DIR/ICON_SVG`）
  ⇒ `main()` 里必须**先复制 icon**，再生成面包板，否则 `FileNotFoundError`。
- 标题带 `(rev.N)`；`<date>` 用版本日期。改完两版都要各跑一次
  `tools/fzp_check.py svg/<目录>`（原版也要能过，证明"就地改过又还原"没留下痕迹）。

---

## 3. `.fzp` 文件关键写法

### 3.1 pcbView 层声明

**通孔元件**必须声明 `copper0`、`copper1`、`silkscreen` 三层：

```xml
<pcbView>
  <layers image="pcb/NFC_Coil_xxx_pcb.svg">
    <layer layerId="silkscreen"/>
    <layer layerId="copper0"/>
    <layer layerId="copper1"/>
  </layers>
</pcbView>
```

### 3.2 连接器定义（通孔元件）

每个 connector 在 `pcbView` 里**同时映射 copper0 和 copper1**，Fritzing 才会生成过孔（via）连接上下层：

```xml
<connector id="connector0" name="inner" type="male">
  <views>
    <breadboardView><p layer="breadboard" svgId="connector0pin"/></breadboardView>
    <schematicView><p layer="schematic" svgId="connector0pin" terminalId="connector0terminal"/></schematicView>
    <pcbView>
      <p layer="copper0" svgId="connector0pin"/>
      <p layer="copper1" svgId="connector0pin"/>
    </pcbView>
  </views>
</connector>
```

> ⚠️ **注意**：如果只映射 `copper1`，切到底层视图看不到焊盘、也无法在底层布线。

### 3.3 SMD（贴片）元件 —— BAT54S 验证

**贴片元件只有一层铜**，与通孔元件不同：

```xml
<pcbView>
  <layers image="pcb/BAT54S_xxx_pcb.svg">
    <layer layerId="silkscreen"/>
    <layer layerId="copper1"/>
  </layers>
</pcbView>
```

connector 的 `pcbView` 也只映射 `copper1`（不加 `copper0`）：

```xml
<pcbView><p layer="copper1" svgId="connector0pin"/></pcbView>
```

> ⚠️ **注意**：贴片件若照抄通孔件的 `copper0` + `copper1` 映射，会错误生成过孔。

### 3.4 `type` 属性必须用 Fritzing 标准下拉值

`<property name="type">` 会进入 Fritzing 的属性下拉框，**必须用标准值**（diode 家族：`Schottky`、`Zener`、`LED`…）。自定义值（如 `Schottky dual series`）不在下拉列表里，Fritzing 加载时会回退显示成第一个标准值（如 `Zener`）。

> ⚠️ **注意**：BAT54S 曾写成 `Schottky dual series`，属性面板类型显示成了 `Zener`。改成标准值 `Schottky` 后正常。

---

## 4. 各视图规范与注意点

### 4.1 schematic（原理图符号）

**直接复用官方符号**，不自己画弧线。NFC Coil 用的就是官方 `svg/core/schematic/inductor.svg` 原样内容。

结构要点：

```svg
<g id='schematic'>
  ...符号身体（弧线/图形）...
  <line class='pin' id='connector0pin' connectorname='1' x1='..' y1='..' x2='..' y2='..' stroke='#787878' .../>
  <rect class='terminal' id='connector0terminal' x='..' y='..' .../>
</g>
```

> ⚠️ **注意（关键）**：`connectorXpin` 必须带 `class='pin'` 和 `connectorname`，`connectorXterminal` 必须带 `class='terminal'`。**缺少这些属性，导线无法吸附到端子**（原理图里连不上线）。这是 NFC Coil 第二版"原理图无法连线"的根因。
>
> `terminal`（端子）是导线吸附点，必须放在引脚线的最外端。

**SMD 多脚器件的符号**参考 Sparkfun 双二极管（`sparkfun-discretesemi-bav99-.fzp`）的"封装框"画法：白色矩形封装框内画内部电路（两只串联二极管），脚 1 左 / 脚 2 右 / 脚 3 下引出。

> ⚠️ **注意（关键）**：`terminal` 矩形必须是非零尺寸（`width="0.0001" height="0.0001"`）。写成 `0×0` 时 Fritzing 算不出接线点，导线会接到**引脚中间**而不是外端（BAT54S 第一版就这样）。

### 4.2 breadboard（面包板视图）

参考：官方 `svg/core/breadboard/inductor_leg.svg`、`svg/molding_power_inductors/SHC0420/*_breadboard.svg`。

要点：
- 整个视图在 `<g id='breadboard'>` 内。
- `connectorXpin` 是**有填充的实心矩形**（如 `#8C8C8C` 灰色），可以加切面多边形模拟金属质感（SHC0420 风格）。
- 引脚间距**必须是 2.54mm 的整数倍**（标准面包板孔距），例如 7×2.54 = 17.78mm。
- ★★ **连接点要「同相位 ＋ 互相同格」**（2026-12-21 用户定 ✓，`SH1.0-3P-cable` 连踩三次，详见
  `AGENTS.md` §5c）：Fritzing 拖件时的吸附 = 把**某一个 connector** 吸到 9 单位（2.54mm）格点
  （`SketchWidget::findAlignmentAnchor()/alignLoc()`），**不是**吸原点 ⇒ 所有 `connectorNpin`
  必须全都落在 9 格点上；**多头件（线缆等）两头之间的间距 Δ 也必须是整格**（Δx ≡ Δy ≡ 0 mod 9），
  否则新拖一个出来只能一头对孔，另一头差 (Δ mod 9)。验证：`Fritzing.exe -svg <目录>`
  （★ 参数是**目录**，不认文件）导出的 `*_breadboard.svg` 里 `connectorNpin` 圆 vs 孔圆 d = 0.00。
- SVG 的 viewBox/灰框尺寸应**与 PCB 视图一致**，避免部件在面包板上看起来过大/过小。

> ⚠️ **注意**：引脚（leg/pin）不要画到板体外；如果部件是"板载元件"，引脚应在板体轮廓内。

**开发板上的排针 / 跳线区要"能接线"（2026-09-16，TX-AH-R900PNR 的 J4/J5）**：

- 光把焊盘画出来（`<circle>` 无 `id`）**接不了线** —— 每个要接线的焊盘都得是**独立 connector**：
  `.fzp` 里加 `<connector … type="male">` + 只有 `breadboardView` 的 `<p layer="breadboard" svgId="connectorNpin"/>`，
  SVG 里对应元素给同一个 `id`（并写 `connectorname`，便于 Inkscape 里核对）。
- **被跳线帽盖住的焊盘**：帽体是**实心**圆角矩形，会挡住下面的焊盘圈（Fritzing 按光标下最上层元素找 connector）
  ⇒ 把 connector 的 `id` 挂在**帽的内孔**那一圈上（内孔是最上层），这样**点帽心就能接线**，
  下面的焊盘圈就**不要再挂同一个 id**（同一个 id 只能出现一次，两处都挂 = 重复 id）。
- 与模组脚**同名不同写法**的丝印（J4/J5 的丝印 `A10/A11/A12/A13` vs 模组脚名 `IOA10/IOA11/…`）：
  **先量再并**。名字对不上光靠同名归并不行（AGENTS §5 要显式 tie），一开始我就是用 `<buses>` tie 的；
  但**用户 2026-09-16 用万用表实测这两处不通**（中间有串阻/未连接）⇒ 最终**拆成 4 个独立网**。
  ⚠ 教训：`tie` 的前提是"**确实是同一根线**" —— 不通就不要 tie；
  错误的 tie 会让你在图上引一根线却"看不见地"连到了模组脚上（比不连更难发现）。
- 位置常量与「(列, 行) → (connector idx, 名字)」映射表放**模块级单一源**，
  `gen_fzp()` 与 `breadboard_svg()` 共用 —— 别在两处各写一遍坐标（各自漂移看不出来）。

**SOT-23 等贴片芯片**参考 Sparkfun `sparkfun-discretesemi_sot23_breadboard.svg`：

- 芯片横跨面包板中央槽，三个连接器落在面包板网格上：脚1/脚2 同行相距 2.54mm，脚3 在脚2 正上方 3 排（7.62mm）。
- **芯片本体按真实尺寸画**（SOT-23 = 2.9×1.3mm）。别用统一 `matrix(0.5,...)` 缩放——会把芯片压成 1.5mm 宽、看起来"尺寸不对"；要放大就用非均匀缩放或按毫米折算。
- `id="label"` 文字字号要能容纳最长标签（如 `BAT54S`），用居中 + 合适字号，否则标签被替换后会溢出/被裁剪。
- 芯片丝印（如 `KL4`）画在本体上，脚1 圆点放在**脚1 正上方**。

### 4.3 pcb（PCB 视图）—— 通孔元件最容易错的地方

参考：官方 `svg/core/pcb/inductor_400mil.svg`。

**正确结构（嵌套）**：

```svg
<g id="copper0">            <!-- 底层（外层） -->
  <g id="copper1">          <!-- 顶层（嵌套在内） -->
    ...走线/焊盘...
    <circle ... id="connector0pin" .../>   <!-- 每个连接器 id 只出现一次 -->
    <circle ... id="connector1pin" .../>
  </g>
</g>
<g id="silkscreen">...</g>
```

> ⚠️ **注意 1（关键）**：`connectorXpin` 每个 id **只能在 SVG 里出现一次**。如果 copper0、copper1 各画一次，Fritzing 把它当成两个独立 SMD 焊盘，不会生成过孔 → 上下层不通。
>
> ⚠️ **注意 2**：不要把预布线（stub/引出线）画进 PCB 视图，布线是用户自己的事，否则底部会多出一根"幽灵导线"。
>
> ⚠️ **注意 3**：焊盘要小，阵列排列时避免与相邻元件焊盘短路。用 `circle`（环形，fill=none + stroke）比实心方块更好——不"盖住"旁边的铜线。
>
> ⚠️ **注意 4（关键，2026-10-10 定 ✓）**：`<g id="silkscreen">` **必须是铜组的兄弟** —— 放 `<svg>` 根下、与
> `<g id="copper1">`（通孔件还有 `copper0`）**平级** ✓，**绝不许嵌进铜组** ✗。
> 根因：`.fzp` 的 `pcbView` **只声明图层**（`copper1` / `silkscreen` ✓）、**不声明"哪块图形属于哪层"** ✗ ——
> 归属是 Fritzing 读 SVG 时**按组的 id** 认的 ✓ ⇒ 嵌进铜组 ⇒ 那几条丝印线**被当铜导出** ✗
> （用户 2026-10-10 实测：`SH-1.0-3P-V` 的 7 条 **0.12 mm** 丝印线漏进 `*_copperBottom.gbl` ⇒ 与旁边
> 24 mil 走线只隔 **0.0906 mm = 3.57 mil < 5 mil** ✗ ⇒ 整批 Gerber **不可送板** ✗）。
> 对照件 `WS2812B-1010`：丝印与铜**平级** ✓ ⇒ 没这问题 ✓。
> **自检**：`py -3.13 -X utf8 tools\silk_nest_check.py`（判据 = 丝印组必须**直接挂在 `<svg>` 下** ✓；
> **无白名单** ✗；**已进 `tools/tests/run_all.py`** ✓）。★ 2026-10-10 第二轮已把本仓**原有 7 件**
> 老写法（`Crystal-3215/3225`、`FPC-05F-12P-H15`、`MX-1.25-2P-H`、`MX-1.25-3P-V`、`PH-2.0-3P-V`、
> `USB-B01` ✓）**全部修好** ✓（改**生成器**、**只挪层级** ✓）、`KNOWN` 台账**清空** ✓。

**SMD 器件**：封装就是一层 `copper1` 的铜焊盘（参考官方 `svg/core/pcb/SMD_SOT-23.svg`），丝印层只画外框 + 脚1 标记点即可。

**★ 封装尺寸必须有出处，不许照抄另一个元件（2026-09-17 遇到的问题，CH340N）**

CH340N（**SOP-8**）的 pcb 当初直接沿用了 `svg/CH340C`（**SOP-16**）的 `row=3.7` 与焊盘 `0.7×2.2`，
只把本体长改成 4.9 —— 结果**焊盘中心跑到引脚末端之外 0.7mm**（用户一眼看出不对）。
“同是 150mil 就照抄”不成立：真正要保证的是「焊盘中心跨距 = 引脚末端跨距」。

取尺寸的顺序：

1. **器件手册的封装表/机械图**。CH340 手册第 1 页只给了「CH340N = SOP-8、塑体宽 3.9mm、脚距 1.27mm」。
2. **厂商官方 PCB 工程**：`D:\Downloads\CH340PCB.ZIP` → `SERIAL/TTL/CH340N4T-R0/…SchDoc`
   里写着 `ModelName=SOP8`、`Description=SOP8`（即 WCH 自己用的就是标准 SOP-8 封装）。
3. **标准 land pattern（IPC-7351）**：SOP-8/150mil 即 `SOIC127P600X175-8N` ——
   脚距 **1.27**、焊盘中心跨距 **6.00**（row=±3.0）、焊盘 **0.60×1.75**、本体 **3.9×4.9**。

自洽校验（写脚本时自检）：丝印本体框必须与焊盘**零相交** ——
SOP-8 框 4.9×3.9（框边 y=±1.95、x=±2.45）vs 焊盘（y 2.125..3.875、x ±(1.905±0.3)）→ 不相交 ✓；
icon 里的引脚伸出长度也要对得上（本例引脚伸 1.05mm → 端点 ±3.0 = 焊盘中心跨距 6.00 的一半 ✓）。

> ✔ **最终口径（2026-09-17 用户给全套嘉立创封装后定稿）：焊盘几何一律以
> 「嘉立创/立创EDA 导出的封装 svg」为准** —— 用户板上的封装就是立创的。
> 立创把焊盘中心放在**引脚中点附近**、焊盘做得更长，所以**焊盘中心跨距比 IPC-7351
> （中心 = 引脚端点）小 0.3~0.7mm**；封装名里的 `LS`（引脚端点跨距）
> **不等于**焊盘中心跨距。两边都能焊，但以用户实际用的那个为准。
>
> 取样即：用户从立创EDA 导出封装 svg → 脚本解析 `c_origin / c_width / c_height`
> （1 单位 = 0.254mm）→ 直接得到「焊盘尺寸 + 焊盘中心跨距」。已按此对齐：
>
> | 元件 | 立创封装名 | 焊盘 | 焊盘中心跨距 | 脚距 |
> |---|---|---|---|---|
> | CH340N | `SOP-8-L4.9-W3.9-P1.27-LS6.0-BL` | 0.630 × 1.865 | **5.364** | 1.27 |
> | CH340C | `SOP-16-L10.0-W3.9-P1.27-LS6.0-BL` | 0.560 × 1.745 | **5.744** | 1.27 |
> | SY8089 | `SOT-23-5-L3.0-W1.7-P0.95-LS2.8-BR` | 1.100 × 0.600 | **2.600** | 0.95 |
> | CN3165 | `DFN-8-L3.0-W3.0-P0.50-BL-EP` | 0.280 × 0.665 | **2.814**（散热盘 2.45×1.65）| 0.50 |
>
> 取证顺序（**第 1 条优先**）：
> 1. **嘉立创/立创EDA 的封装**（用户板子上真正用的）—— 有就直接用，别再自己推；
> 2. 器件手册的封装表/机械图（给的是**芯片**尺寸：本体/脚距/LS，不是 land pattern）；
> 3. IPC-7351 标准盘 —— **只在没有立创封装时**才用（并注明是标准值）。
>
> **元件内交叉校验依然要做**，但要注意：立创口径下 **pcb 焊盘中心跨距 < icon 引脚端点跨距
> 是正常的**（焊盘中心在引脚内侧）；若**反过来大很多**（焊盘中心超出引脚端点）就要怀疑抄错了。
>
> 历史教训：CH340N 曾照抄 CH340C 的 `row=3.7`（两者共用 150mil 族但 SOP-8 ≠ SOP-16），
> 焊盘中心为此跑到引脚末端之外 0.7mm；后来一度按 IPC-7351 改成 3.0 —— 两步都不对，
> **最终按立创定稿 2.6825**。教训：**同族 ≠ 可照抄；有文件出处也不等于跟用户手上的一致**，
> 要拿**用户真正用的那份**封装来对。

### 4.4 icon（图标）

- 32×32 视口。
- 建议用**面包板视图的图形缩小版**，让部件库里的图标和实际外观一致。
- 图标通常不需要 connector 定义。
- 贴片芯片可在图标上画出丝印标记（如 `KL4`，银色）和脚1 圆点，贴近实物。
- **手工微调版（2026-09-24，MX-1.25-3P-V 起）**：抄厂商图纸 + 上色做出来的 icon，最后
  一手往往要在 Inkscape 里自己修（形状 / 颜色 / 该留白的地方）。做法：改
  `svg/<部件>/svg.icon.<部件>_icon_byHand.svg`（草稿、`.gitignore` 已忽略），跑
  `py -3.13 tools/byhand_icon.py svg\<部件>` 导出 `byHand_icon.py`（纯数据），
  `gen_part.py` **逐字**采用它（整段原样搬进 `<g id="icon">`）——
  **重跑生成器不会覆盖手工改动** ✓。
  （手工版里挪过元素的话会有**嵌套 group + transform**，取图层必须按 `<g>` 标签配平扫描，
  否则非贪婪正则会只截到第一个 `</g>` ✗）；改“版式/位置”的 icon 手工版走另一条：
  `byhand_export.py … icon` → `byHand_tables.py`，见 `tools/README.md`。）

---

## 5. 已验证的问题速查表

| # | 症状 | 根因 | 解决 |
|---|---|---|---|
| 1 | 部件库图标空白、视图缺失 | `.fzp` 里 `image=` 用了平铺文件名 | 改用子目录路径 `icon/...`、`pcb/...` |
| 2 | 原理图里导线连不上端子 | `connectorXpin` 缺 `class='pin'`/`connectorname`；`terminal` 缺 `class='terminal'` | 加属性，端子放引脚外端 |
| 3 | 焊盘只在一层、底层无法布线 | connector 的 pcbView 只映射了 `copper1` | 同时映射 `copper0` + `copper1` |
| 4 | 上下层焊盘不通（缺 via） | `connectorXpin` 在 SVG 两层各画一次 | 只在嵌套 `copper0>copper1` 里画一次 |
| 5 | 底部多一根导线 | PCB 视图里预画了 stub | 删掉，只留焊盘 |
| 6 | 焊盘太大、相邻短路 | 焊盘过大/实心 | 用环形小焊盘（circle, r≈0.55） |
| 7 | 面包板引脚间距不符 | 引脚间距不是 2.54 整数倍 | 取 7×2.54 等整数倍 |
| 8 | 符号形状怪异 | 自己画弧线 | 复用官方 `svg/core/schematic/inductor.svg` |
| 9 | 贴片件出现多余过孔 | 照抄通孔件 `copper0`+`copper1` 映射 | SMD 只映射 `copper1` |
| 10 | 导线接到引脚中间 | terminal 是 `0×0` 退化矩形 | terminal 用 `0.0001×0.0001` 并放引脚外端 |
| 11 | 属性"类型"显示 Zener | type 用了非标准自定义值 | type 用 Fritzing 标准值（如 `Schottky`） |
| 12 | 面包板标签溢出或过小 | 标签字号/位置不当 | 居中 + 字号适配最长标签 |
| 13 | 芯片在面包板上过窄 | 芯片本体被统一 0.5 缩放 | 按真实尺寸（SOT-23=2.9×1.3mm）画 |
| 14 | 焊盘跑到引脚外面 / 跨距偏大 | **照抄了另一个元件的 pcb 参数**（CH340N 抄 CH340C 的 row=3.7） | 按标准 land pattern 取：SOP-8(150mil) = `SOIC127P600X175-8N`（脚距 1.27、跨距 6.00、盘 0.60×1.75）；并用丝印框与焊盘「零相交」自检 |
| 15 | **底铜多出 0.12 mm 细线** ✗ ⇒ 整批 Gerber 判**不可送板**（与旁边走线只隔 3.57 mil ✗） | pcb svg 把 `<g id="silkscreen">` **嵌在** `<g id="copper1">` **里** ✗ —— `.fzp` 的 `pcbView` 只声明**图层**、不声明"图形归属" ✗ ⇒ 归属按**组 id** 认 ⇒ 丝印线**被当铜导出** ✗（`SH-1.0-3P-V`，2026-10-10 踩到 ✓；同病**另有 7 件** ✓ 2026-10-10 第二轮一并修好 ✓） | **丝印组必须与铜组平级** ✓（放 `<svg>` 根下，与 `WS2812B-1010` 那件一样 ✓）；写完跑 `py -3.13 -X utf8 tools\silk_nest_check.py` 自检 ✓（**无白名单** ✗、已进 `run_all.py` ✓） |
| 16 | 线缆/插头「从元件箱新拖一个出来」时只有**一头**落在面包板孔上（另一头差 1～3 单位） | 连接点不在 9 单位格点上，或**两头间距不是整格**（`SH1.0-3P-cable`：Δ=(74,402)≡(2,6)）⇒ Fritzing 只把**某一个 connector** 吸到格点 | 6 个锚点全 ≡0 mod 9 **且** Δ 取整格（(72,405)=8×45 格）；草图另一侧整体平移 (dx,dy) 保持全局位置（`AGENTS.md` §5c） |

---

## 6. 建议工作流

1. **定位参考部件**：找官方或库里功能最接近的部件（电感→inductor，通孔二极管→SOD-123，**SOT-23 贴片双二极管→Sparkfun BAV99**，开关→SHC0420 等），读它的 `.fzp` 和 4 个 SVG。
2. **复制 `.fzp` 结构**，改 `moduleId`、`title`、`properties`、`connectors`（数量/名称）。
3. **逐个做视图**：schematic → breadboard → pcb → icon，每个都对照参考文件的属性。
4. **打包 `.fzpz`**：zip 平铺 5 个文件。
5. **在 Fritzing 实测**（必须实测，不能只靠看代码）：
   - 导入后图标是否显示；
   - 面包板/原理图能否连线；
   - PCB 能否布线、上下层是否通、是否短路。

> 💡 强烈建议用**脚本生成**（如 `gen_part.py`），参数化几何（尺寸、引脚间距），改参数重跑即可，避免手改 SVG 出错。脚本与 SVG 放同一目录。

### 6.1 芯片类元件固定工作流（2026-08-29 用户制定）

画**新芯片**（如 CD74HC4067）时按此顺序，**以英文 datasheet 为唯一依据**（避免中文二手资料的引脚/封装错误）：

1. **先画 icon svg**：按 datasheet 的**封装外形图**（如 TSSOP-24 的 PW0024A outline）画芯片图标——芯片体 + 引脚 + pin-1 索引 + 型号丝印，通常 32×32。
2. **把 icon 应用到面包板 svg**：面包板视图复用 icon 的芯片图形（按面包板比例/孔位网格摆放）。
3. **画原理图 svg**：按 datasheet 的引脚功能表排引脚（按板子/功能命名优先）。
4. **画 PCB svg**：按 datasheet 封装尺寸画焊盘与丝印（SMD 只映射 copper1，通孔映射 copper0+copper1）。

> 例：CD74HC4067 的 icon 按 `D:\Downloads\cd74hc4067.pdf` 第 20 页 PW0024A（TSSOP-24）封装图绘制（芯片体 7.8×4.4mm、每侧 12 引脚 0.65mm 间距、引脚宽 0.30mm、pin-1 索引 + 型号丝印，3 单位/mm 缩放到 32×32）。

**芯片引脚序号逆时针排列**（2026-09-01 用户定）：所有视图（面包板转接板/原理图/PCB）的引脚序号
从 pin1 起按**逆时针**排布（与 IC 标准编号一致）。例：CH340C（SOP16）转接板排针 =
下排 1→8（左→右）、上排 16→9（右→左），路径 1(左下)→8(右下)→9(右上)→16(左上) 为逆时针。

---

## 7. 生成脚本模板要点

- 输出目录 = `os.path.dirname(os.path.abspath(__file__))`，让部件文件夹自包含、可拷走复用。
- 用 `zipfile` 打包 `.fzpz`，内部平铺。
- 几何参数集中定义在文件顶部（外径、内径、匝数、线宽、焊盘半径、引脚间距等）。
- 运行后打印 `wrote <file>` 便于确认。
