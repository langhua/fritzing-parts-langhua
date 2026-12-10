# -*- coding: utf-8 -*-
"""Generate **`Cap-Adapter-SOT23-10-190pF`** —— `SOT23-10` 转接小板 ＋ 板上**两只 `0603`**（各自独立）。

★ **两只怎么接**（2026-12-10 台架实测定值 ✓）：板上**没有 bus** ——
  ① `1–10` = 160 pF、② `2–9` = 30 pF；`3/4/5/6/7/8` **空脚、无效** ✓（第 3 个焊位**空着没焊** ✓）。
  ★ 与 `254 pF` 那件（`Cap-Adapter-SOT23-10`）的差别**只在焊了几只、各多少 pF** ✓ ——
  几何、10 个过孔、10 个连接器**逐字节相同** ⇒ 两件可以互换、落点不动 ✓。
  并联（`190 pF`）是**面包板那两列 bus** 把同侧焊盘连起来做成的 ✓（板上不画铜箔 ✗）。
  ★ 而且 `.fzp` 里**一个 `<bus>` 都不许写** ✗✗ —— Fritzing 的 `<bus>` = "这几个脚**短接**"，
  写了之后点任意一只脚整块板 10 只全亮 ✗（用户截图指出 ✓）；电容不是短接，
  多脚件根本表达不了"两脚之间有一只电容" ✗ ⇒ 电容**只画、不建模** ✓。

**为什么做成"一个整体件"** ✓（见 `data-acquisition.md` §10.24）：
Fritzing 的**面包板视图**没法把 SMD 件"贴"到另一只件的焊盘上 ✗ ——
把 `SOT23-10-Adapter` ＋ 几只 `C0603` 叠放画，只是位置重叠、挪一个就散 ✗。
⇒ 干脆把"板 ＋ 焊在上面的电容"做成**一个件**：器件画在丝印层、只暴露真正要用的两个孔 ✓。

```
        ●1（不用）            ●10（不用）
         ○ ┌────────────────┐ ○
         ○ │▮▮▓ 160 ▓▮▮     │ ○      ← `1–10` = 160 pF（各行一对，互不相连 ✓）
         ○ │▮▮▓  30 ▓▮▮     │ ○      ← `2–9`  = 30 pF
         ○ │▮▮▓ 空  ▓▮▮     │ ○      ← `3–8`  空焊位（没焊东西 ✓）
        ●5 ───── 焊盘 ───── ●6         ← `4/5/6/7` 空脚（板上没接东西 ✓）
           └────────────────┘
              ← 10.16 mm →   ↑ 12.7 mm
```

★ 连接器 **10 只**（= 10 个过孔，`connector0`…`connector9` = 丝印 `1`…`10` ✓）
  —— ★ 2026-12-09 用户定（A 方案 ✓）：只留 2 只脚时，另外 8 个孔在 Fritzing 里
  **永远是金色、插不插面包板都不变** ✗（用户截图指出 ✓）；做成 10 只后插进去全都变绿 ✓。
  ★ **没有内部总线** ✗（见上）：10 只脚各自独立，Fritzing 里互不相连 ✓。
★ 板尺寸 / 孔位 / 焊盘位与 `SOT23-10-Adapter` **完全一致**（10.16 × 12.7 mm，两列过孔 7.62 mm）✓
  ⇒ 换件时落点不动 ✓。

Follows the Fritzing part-dev-guide（`viewBox` 从 `0 0` 起算 ✓；schematic 脚名在框内、编号在框外 ✓）。
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "Cap-Adapter-SOT23-10-190pF"
VALUE = "190 pF"                 # ★ 并联（`CAPS`）的和 ⇒ 定值后改这一处 ＋ `CAPS` 重跑 ✓
#   ★ `190 pF` 的来历（2026-12-10 台架实测 ✓，见 `bench-instruments.md` §B2c-9）：
#     `L = 0.695 µH`（四种电容四次读数互差 1%）、`D3` 自己 ≈10.3 pF
#     ⇒ 目标 `C4 ≈ 188 pF` ⇒ 手边 `160 ∥ 30 = 190 pF` 实测 `f0 = 13.48 MHz`（13.56 处 −0.3 dB）✓

BB_SVG = "svg.breadboard.%s_breadboard.svg" % PART_ID
ICON_SVG = "svg.icon.%s_icon.svg" % PART_ID
SCHEM_SVG = "svg.schematic.%s_schematic.svg" % PART_ID
PCB_SVG = "svg.pcb.%s_pcb.svg" % PART_ID
FZP = "part.%s.fzp" % PART_ID
FZPZ = "%s.fzpz" % PART_ID

BB_REF = "breadboard/%s_breadboard.svg" % PART_ID
ICON_REF = "icon/%s_icon.svg" % PART_ID
SCHEM_REF = "schematic/%s_schematic.svg" % PART_ID
PCB_REF = "pcb/%s_pcb.svg" % PART_ID

# ── 几何（单位 = 0.001 in；与 `SOT23-10-Adapter` 一致 ✓）──
W, H = 400.0, 500.0
HOLE_X = {"L": 50.0, "R": 350.0}
HOLE_Y = [50.0, 150.0, 250.0, 350.0, 450.0]
PAD_X = {"L": 141.0, "R": 259.0}
PAD_Y = [175.2, 212.6, 250.0, 287.4, 324.8]
PAD_W, PAD_H = 22.0, 46.0
R_OUT, R_HOLE = 32.0, 14.0

# 10 个通道的编号（只用于丝印 ✓）：左列上→下 1..5、右列上→下 10..6
PIN_NUM = [("L", 0, "1"), ("L", 1, "2"), ("L", 2, "3"), ("L", 3, "4"), ("L", 4, "5"),
           ("R", 4, "6"), ("R", 3, "7"), ("R", 2, "8"), ("R", 1, "9"), ("R", 0, "10")]
# ★ 2026-12-09 用户定（A 方案 ✓）：**10 个过孔全是真正的脚** ——
#   只留 2 只脚时，另外 8 个孔在 Fritzing 里"永远是金色、插不插面包板都不变" ✗（用户截图指出 ✓）；
#   做成 10 只脚后插进面包板全都变绿 ✓、点一下就亮网 ✓。
#   代价：原理图符号从"电容符号"变成**10 脚方框**（Fritzing 要求每只脚在每个视图里都有图形 ✗ 绕不开）。
CONN = [("connector0", "L", 0, "1"), ("connector1", "L", 1, "2"), ("connector2", "L", 2, "3"),
        ("connector3", "L", 3, "4"), ("connector4", "L", 4, "5"),
        ("connector5", "R", 4, "6"), ("connector6", "R", 3, "7"), ("connector7", "R", 2, "8"),
        ("connector8", "R", 1, "9"), ("connector9", "R", 0, "10")]
# ★★ 2026-12-09 用户再纠正 ✗✗：**板上没有 bus** —— 电容是**各自独立**的，
#   ① `1–10` = 160 pF、② `2–9` = 30 pF；**其余 6 只脚（3/4/5/6/7/8）是空的、无效** ✓。
#   ★★ 而且 **`.fzp` 里一个 `<bus>` 都不能写** ✗✗ —— Fritzing 的 `<bus>` 是"**这几个脚短接**"的意思 ✗：
#      写上 `1–10` 之后，点任意一只脚整块板 10 只全亮 ✗（用户截图指出 ✓）——
#      因为电容把左右两列并联起来，Fritzing 就当成"整块板是一个节点" ✗。
#      电容不是"短接"，**多脚件根本没法表达"两个脚之间有一只电容"** ✗（Fritzing 的网表只认连通关系）。
#   ⇒ 本件就是"**10 只各自独立的脚 ＋ 板上画着两只电容**"✓（板是板、电容是电容 —— 网表里不建电容 ✓）。
#     并联怎么做？**靠面包板那两列 bus** ✓（用户就是这么用的 ✓）。
CAP_PAIRS = [("cap_160", "160", "connector0", "connector9"),      # 1 – 10
             ("cap_30", "30", "connector1", "connector8")]        # 2 – 9
#   3 – 8（`connector2` / `connector7`）的那个焊位**空着** ✓（`CAPS` 只有两只 ⇒ 那一排不画 0603 ✓）
UNUSED = ("connector2", "connector3", "connector4", "connector5",
          "connector6", "connector7")                            # 3/4/5/6/7/8 = 空脚 ✓

CAP_Y = PAD_Y[4]                 # 电容焊在第 5 排（最下一排）的两个焊盘之间 ✓


# ── 板上两只 `0603`（160 + 30 ⇒ 190 pF）──
#   每只横跨两列焊盘（长轴沿 x）⇒ 两只在**前 2 排**并排，行距 0.95 mm > 0603 的 0.8 mm 宽 ✓
#   型号 + 落在第几排（PAD_Y 的下标）
CAPS = [("160", 0), ("30", 1)]
CAP_LEN, CAP_WID = 56.0, 28.0        # 0603 本体：1.6 × 0.8 mm ⇒ 56 × 28 单位 ✓
CAP_Y = PAD_Y[4]                     # 只用于"两条 bus 走线要下到最下一排" ✓


def breadboard_svg():
    s = '<?xml version="1.0" encoding="utf-8"?>\n'
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="10.16mm" height="12.7mm" '
          'viewBox="0 0 %.1f %.1f">\n' % (W, H))
    s += ' <g id="breadboard">\n'
    s += ('  <rect x="0" y="0" width="%.1f" height="%.1f" fill="#00aa44" '
          'stroke="#00772f" stroke-width="3"/>\n' % (W, H))
    # ★ 板上**没有 bus** ✓（用户纠正 ✗）：每只电容各自接一对焊盘 ——
    #   ① `1–10`（第 1 排）160 pF、② `2–9`（第 2 排）30 pF ✓（第 3 排空着 ✓）
    #   并联是**面包板那两列**把同侧焊盘连起来做成的 ✓ —— 图上不画板内 bus ✗
    for side in ("L", "R"):
        s += ('  <path d="M %.1f,%.1f L %.1f,%.1f L %.1f,%.1f" fill="none" stroke="#0a9b46" '
              'stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>\n'
              % (PAD_X[side], CAP_Y, HOLE_X[side] + (30 if side == "L" else -30), CAP_Y,
                 HOLE_X[side], HOLE_Y[4]))
    # 10 个 SMD 焊盘
    for side, idx, _n in PIN_NUM:
        px, py = PAD_X[side], PAD_Y[idx]
        s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="#c9c9c9" '
              'stroke="#8c8c8c" stroke-width="2"/>\n'
              % (px - PAD_W / 2, py - PAD_H / 2, PAD_W, PAD_H))
    # 两只 0603 并联（米色本体 ＋ 两端银电极 ＋ 两端焊锡搭到焊盘上 ✓）
    cx = (PAD_X["L"] + PAD_X["R"]) / 2.0
    for label, row in CAPS:
        cy = PAD_Y[row]
        for x1, x2 in ((PAD_X["L"], cx - CAP_LEN / 2), (cx + CAP_LEN / 2, PAD_X["R"])):
            s += ('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#b9b9b9" '
                  'stroke-width="10"/>\n' % (x1, cy, x2, cy))
        s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="#c9a26b" '
              'stroke="#8c6b3c" stroke-width="2"/>\n'
              % (cx - CAP_LEN / 2, cy - CAP_WID / 2, CAP_LEN, CAP_WID))
        for ex in (cx - CAP_LEN / 2, cx + CAP_LEN / 2 - 13):
            s += ('  <rect x="%.1f" y="%.1f" width="13" height="%.1f" rx="2" fill="#d8d8d8" '
                  'stroke="#8c8c8c" stroke-width="2"/>\n' % (ex, cy - CAP_WID / 2, CAP_WID))
        if label:
            s += ('  <text x="%.1f" y="%.1f" font-family="OCRA" font-size="17" fill="#4a3418" '
                  'text-anchor="middle" stroke="none">%s</text>\n' % (cx, cy + 6, label))
    # 过孔（10 个都画；只有最下一排两个是连接器 ✓）
    for side, idx, num in PIN_NUM:
        hx, hy = HOLE_X[side], HOLE_Y[idx]
        hit = next((c for c, s2, i2, d in CONN if s2 == side and i2 == idx), None)
        mark = (' id="%spin" connectorname="%s"' % (hit, next(d for c, s2, i2, d in CONN
                                                         if c == hit))) if hit else ""
        s += ('  <circle%s cx="%.1f" cy="%.1f" r="%.1f" fill="#f7bf13" stroke="#b98900" '
              'stroke-width="4"/>\n' % (mark, hx, hy, R_OUT))
        s += ('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="#eeeeee" stroke="#b98900" '
              'stroke-width="2"/>\n' % (hx, hy, R_HOLE))
    # 丝印
    s += ('  <text x="%.1f" y="40" font-family="OCRA" font-size="24" fill="#ffffff" '
          'text-anchor="middle" stroke="none">SOT23-10</text>\n' % (W / 2))
    s += ('  <text x="%.1f" y="112" font-family="OCRA" font-size="25" fill="#ffffff" '
          'text-anchor="middle" stroke="none">C4 %s</text>\n'
          % (W / 2, "+".join(v for v, _r in CAPS)))
    s += ('  <text x="%.1f" y="150" font-family="OCRA" font-size="25" fill="#ffffff" '
          'text-anchor="middle" stroke="none">= %s pF</text>\n' % (W / 2, VALUE.split()[0]))
    s += '  <circle cx="%.1f" cy="26" r="7" fill="#ffffff" stroke="none"/>\n' % HOLE_X["L"]
    for side, idx, num in PIN_NUM:
        hx, hy = HOLE_X[side], HOLE_Y[idx]
        tx = hx + (36 if side == "L" else -36)
        s += ('  <text x="%.1f" y="%.1f" font-family="OCRA" font-size="20" fill="#ffffff" '
              'text-anchor="middle" stroke="none">%s</text>\n' % (tx, hy + 7, num))
    s += ' </g>\n</svg>\n'
    return s


def schematic_svg():
    """**两只电容的原理图符号**（10 只脚照画，但画成"两对电容"而不是方框 ✓）

    ★ 用户 2026-12-09 指出 ✗：原理图原来是个 10 脚**方框**，Fritzing 只在里面拉几条
      "同网"的红线 ⇒ 看不出这是两只电容 ✗。⇒ 改成：
        · 左列 `1,2` 与右列 `10,9` 两个高度各画**一只电容符号**（极板 ＋ 引线）✓
        · `3/4/5`（左）`6/7/8`（右）只画一小段**空脚**（板上本来就没接 ✓）
        · 底部一行注解 `190 pF = 160(1-10) + 30(2-9)` ✓（由 `CAP_PAIRS` 生成，不写死 ✓）
      ⚠ 这一版**没有内部总线** ✓ ⇒ Fritzing 不会在三对脚之间画"同网提示线" ✓，
        也不会把整块板并成一个节点 ✓（点哪只脚只亮那一只 / 那一条面包板 bus ✓）。
    """
    ROWS = [18.0, 50.0, 82.0, 120.0, 150.0]              # 左列 1..5 / 右列 10..6 的高度 ✓
    PLATE_A, PLATE_B = 56.0, 64.0                        # 电容两块极板 ✓
    s = ('<?xml version="1.0" encoding="utf-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="0.6in" height="0.9in" '
         'viewBox="0 0 120 180">\n')
    s += ' <g id="schematic">\n'
    # ① 两只电容（`1-10` / `2-9`，落在第 0/1 行 ✓）
    for row, (label, _r) in enumerate(CAPS):
        y = ROWS[row]
        s += ('  <line x1="22" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000000" '
              'stroke-width="0.9"/>\n' % (y, PLATE_A, y))
        s += ('  <line x1="%.1f" y1="%.1f" x2="98" y2="%.1f" stroke="#000000" '
              'stroke-width="0.9"/>\n' % (PLATE_B, y, y))
        s += ('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000000" '
              'stroke-width="1.8"/>\n' % (PLATE_A, y - 10, PLATE_A, y + 10))
        s += ('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000000" '
              'stroke-width="1.8"/>\n' % (PLATE_B, y - 10, PLATE_B, y + 10))
        s += ('  <text x="60" y="%.1f" fill="#8C8C8C" font-family="DroidSans" '
              'font-size="6.5" text-anchor="middle">%s pF</text>\n' % (y + 20, label))
    # ② 10 只脚（每只都要有图形 ✓）；脚名 = 编号 ⇒ 只写一个号，写在引线上方 ✓
    for cid, side, idx, name in CONN:
        y = ROWS[idx]
        if side == "L":
            x_out, x_in, tx = 0.0, 22.0, 11.0
        else:
            x_out, x_in, tx = 120.0, 98.0, 109.0
        s += ('  <line class="pin" id="%spin" connectorname="%s" fill="none" '
              'stroke="#787878" stroke-width="0.75" stroke-linecap="round" '
              'x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>\n'
              % (cid, name, x_out, y, x_in, y))
        s += ('  <rect class="terminal" id="%sterminal" x="%.1f" y="%.1f" width="0.0001" '
              'height="0.0001" stroke="none" stroke-width="0" fill="none"/>\n'
              % (cid, x_out, y))
        s += ('  <text x="%.1f" y="%.1f" fill="#8C8C8C" font-family="DroidSans" '
              'font-size="6.5" text-anchor="middle">%s</text>\n' % (tx, y - 2.5, name))
    # ③ 注解（框外 ✓）
    s += ('  <text x="60" y="166" fill="#8C8C8C" font-family="DroidSans" font-size="6.5" '
          'text-anchor="middle">C4 = %s</text>\n' % VALUE)
    pin_no = dict((c, n) for c, _s, _i, n in CONN)
    s += ('  <text x="60" y="174" fill="#8C8C8C" font-family="DroidSans" font-size="6" '
          'text-anchor="middle">%s</text>\n'
          % " + ".join("%s(%s-%s)" % (v, pin_no[a], pin_no[b])
                       for _n, v, a, b in CAP_PAIRS))
    s += ' </g>\n</svg>\n'
    return s


def pcb_svg():
    """PCB 视图 = **两只 `0603` 的焊盘**（纵向排列对齐 ✓、**不做任何连线** ✓）

    ★ 用户 2026-12-09 定 ✓：「PCB 应是三个 0603 电容的焊盘，纵向排列对齐，但不做任何连线」
      ＋「PCB 不用写字的」＋「PCB 中，也不要黑框」✓
      —— 所以 **PCB 视图里只有两对焊盘** ✗：没有文字 ✗、没有走线 ✗、**连板框也不要** ✗。
      ⚠ 所以 PCB 视图里**没有 10 个过孔的焊盘** ✓（过孔只在面包板图上表达 ✓）；
        10 只脚在 `.fzp` 里也只有 breadboard/schematic 两个视图 ✓（本件不上 PCB ✓）。
    ★ 画布尺寸：★ 用户 2026-12-09 定 ✓「缩小整个画布尺寸」——
      只包住 4 块焊盘就够 ✓：**3.3 × 2.3 mm**（焊盘外沿再留 0.4 mm 边 ✓），
      ✗ 不再是整块转接板那么大的 10.16 × 12.7 mm（大半是空白 ✗）。
    ★ `0603` 焊盘规格：焊盘 **0.9 × 0.55 mm**、一对之间中心距 **1.6 mm** ✓、
      **两两之间中心距 0.96 mm** ✓（★ 用户 2026-12-09 定：「这个间距，跟 SOT23-10 上一模一样」✓
      —— `SOT23-10` 的焊盘行距就是 0.95~0.96 mm ✓），整体居中于画布 ✓。
    """
    PAD_W, PAD_H, PAD_DX = 0.9, 0.55, 0.8
    ROW_DY = 0.96                        # ★ 电容之间的中心距 = SOT23-10 的焊盘行距 ✓
    W = 3.3                              # ★ 画布只包住焊盘 ✓（左右/上下各留 0.4 mm ✓）
    H = round(PAD_H + (len(CAPS) - 1) * ROW_DY + 0.8, 1)  # 两只 ⇒ 2.3 mm ✓
    CX = W / 2.0
    Y0 = (H - (len(CAPS) - 1) * ROW_DY) / 2.0             # 竖向居中 ✓
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" '
         'viewBox="0 0 %.1f %.1f">\n' % (W, H, W, H))
    s += ' <g id="copper1">\n  <g id="copper0">\n'
    for i in range(len(CAPS)):
        cy = Y0 + i * ROW_DY
        for sx in (-1, 1):
            s += ('   <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" rx="0.08" '
                  'fill="#F7BF13" stroke="#B98900" stroke-width="0.06"/>\n'
                  % (CX + sx * PAD_DX - PAD_W / 2, cy - PAD_H / 2, PAD_W, PAD_H))
    s += '  </g>\n </g>\n</svg>\n'
    return s


def icon_svg():
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n')
    s += '  <g id="breadboard">\n'
    s += ('    <rect x="8" y="3" width="16" height="26" rx="1" ry="1" fill="#00aa44" '
          'stroke="#00772f" stroke-width="0.8"/>\n')
    for y in (7, 12, 17, 22, 27):
        s += '    <circle cx="10.6" cy="%.1f" r="1.6" fill="#f7bf13"/>\n' % y
        s += '    <circle cx="21.4" cy="%.1f" r="1.6" fill="#f7bf13"/>\n' % y
    for y in (11.0, 21.0):
        s += '    <rect x="12.2" y="%.1f" width="7.6" height="3.0" fill="#c9a26b"/>\n' % y
        s += '    <rect x="11.6" y="%.1f" width="1.6" height="3.0" fill="#d8d8d8"/>\n' % y
        s += '    <rect x="18.8" y="%.1f" width="1.6" height="3.0" fill="#d8d8d8"/>\n' % y
    s += '  </g>\n</svg>\n'
    return s


def fzp_xml():
    conns = []
    for cid, side, idx, name in CONN:
        hx, hy = HOLE_X[side], HOLE_Y[idx]
        pair = next((v for _n, v, a, b in CAP_PAIRS if cid in (a, b)), None)
        note = (" (spare: nothing on the board)" if cid in UNUSED
                else " (one plate of the %s pF on the board)" % pair)
        conns.append(
            '  <connector id="%s" name="%s" type="male">\n'
            '   <description>Header hole %s at %.2f, %.2f%s</description>\n'
            '   <views>\n'
            '    <breadboardView><p layer="breadboard" svgId="%spin"/></breadboardView>\n'
            '    <schematicView><p layer="schematic" svgId="%spin" '
            'terminalId="%sterminal"/></schematicView>\n'
            '   </views>\n'
            '  </connector>\n' % (cid, name, name, hx, hy, note, cid, cid, cid))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="0.9.9b" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>Cap 190 pF on SOT23-10 Adapter</title>\n'
        ' <label>C</label>\n'
        ' <date>2026-12-10</date>\n'
        ' <tags><tag>capacitor</tag><tag>adapter</tag><tag>SOT23-10</tag>'
        '<tag>C0G</tag><tag>resonance</tag><tag>13.56MHz</tag></tags>\n'
        ' <properties>\n'
        '  <property name="family">Capacitor</property>\n'
        '  <property name="package">0603 on 10.16 x 12.7 mm carrier</property>\n'
        '  <property name="capacitance" showInLabel="yes">%s</property>\n'
        '  <property name="composition">160 pF + 30 pF (two 0603 in parallel)</property>\n'
        '  <property name="tolerance">±5%%</property>\n'
        '  <property name="dielectric">C0G/NP0</property>\n'
        '  <property name="voltage">50V</property>\n'
        '  <property name="part number">%s</property>\n'
        ' </properties>\n'
        ' <description>Carrier board (SOT23-10 / MSOP-10 to 2.54 mm breakout) with two independent '
        '0603 C0G capacitors soldered on it: pins 1-10 = 160 pF, 2-9 = 30 pF (190 pF in parallel '
        'through the breadboard columns); pins 3, 4, 5, 6, 7, 8 are not connected on the board and '
        'the third capacitor site is left unsoldered. All ten header holes are connectors, '
        'but there is no internal bus in this part: the capacitors are drawn, not modeled, so '
        'each pin stays its own net in Fritzing (parallel them with the breadboard columns).'
        '</description>\n'
        ' <views>\n'
        '  <iconView>\n'
        '   <layers image="%s">\n'
        '    <layer layerId="icon"/>\n'
        '   </layers>\n'
        '  </iconView>\n'
        '  <breadboardView>\n'
        '   <layers image="%s">\n'
        '    <layer layerId="breadboard"/>\n'
        '   </layers>\n'
        '  </breadboardView>\n'
        '  <schematicView>\n'
        '   <layers image="%s">\n'
        '    <layer layerId="schematic"/>\n'
        '   </layers>\n'
        '  </schematicView>\n'
        '  <pcbView>\n'
        '   <layers image="%s">\n'
        '    <layer layerId="copper1"/>\n'
        '    <layer layerId="copper0"/>\n'
        '    <layer layerId="silkscreen"/>\n'
        '   </layers>\n'
        '  </pcbView>\n'
        ' </views>\n'
        ' <connectors>\n'
        '%s'
        ' </connectors>\n'
        '</module>\n'
        % (PART_ID, VALUE, PART_ID, ICON_REF, BB_REF, SCHEM_REF, PCB_REF, "".join(conns)))


def main():
    files = {BB_SVG: breadboard_svg(), ICON_SVG: icon_svg(),
             SCHEM_SVG: schematic_svg(), PCB_SVG: pcb_svg(), FZP: fzp_xml()}
    for name, content in files.items():
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("wrote", name)

    fzpz_dir = os.path.abspath(os.path.join(OUT_DIR, "..", "..", "fzpz"))
    os.makedirs(fzpz_dir, exist_ok=True)
    path = os.path.join(fzpz_dir, FZPZ)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in files:
            z.write(os.path.join(OUT_DIR, name), arcname=name)
    print("wrote", path)


if __name__ == "__main__":
    main()
