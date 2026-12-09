# -*- coding: utf-8 -*-
"""Generate a Fritzing part for the **SOT23-10 / MSOP-10 → 2.54 mm 转接小板**（9.5 × 12.7 mm）。

用户手上的现货（2026-12-09 实拍 ✓）：绿油小板，中间是 **0.95 mm 间距的两列 SMD 焊盘**
（每列 5 个 ⇒ 共 10 个通道），两侧各一列 **2.54 mm 过孔**，丝印写着 `SOT23-10` 与 `0.95mm`：

        ●1                      ●10      ← 2.54 mm 过孔（插面包板 / 焊线）
         ○ ┌──────────────┐ ○
         ○ │ ▮▮         ▮▮ │ ○           ← 0.95 mm 间距的 SMD 焊盘（焊芯片 / 焊电容 ✓）
         ○ │ ▮▮         ▮▮ │ ○
         ○ │ ▮▮         ▮▮ │ ○
         ○ └──────────────┘ ○
        ●5                      ●6

    ← 9.5 mm →   ↑ 12.7 mm

★ 编号（照实物丝印 ✓）：**左列上→下 = `1 2 3 4 5`、右列上→下 = `10 9 8 7 6`** ⇒
  对角的两只（`1` 与 `10`）在**同一排、隔着芯片本体**，中心距 ≈ 1.9 mm ⇒ 正好跨接一只 `0603` ✓。

台架上的用法（当 `C4` 的载体）：`0603` 焊在 `1` 与 `10` 两个焊盘之间，再从 `1`/`10` 两孔各引一根
短线到线圈的两个焊盘 ⇒ 电气上就是 `COIL_A ∥ COIL_B` 之间的谐振电容 ✓。

Follows the Fritzing part-dev-guide:
  - 只做 **breadboard + icon** 两个视图（台面转接板，永不进 PCB ✓ —— 同 `nanoDLA` 的做法 ✓）
  - `breadboardView` 的 `viewBox` 从 `0 0` 起算（★ 负原点会让接线点系统性偏移 ✗，见 §10.18）
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "SOT23-10-Adapter"

BB_SVG = "svg.breadboard.%s_breadboard.svg" % PART_ID
ICON_SVG = "svg.icon.%s_icon.svg" % PART_ID
FZP = "part.%s.fzp" % PART_ID
FZPZ = "%s.fzpz" % PART_ID

BB_REF = "breadboard/%s_breadboard.svg" % PART_ID
ICON_REF = "icon/%s_icon.svg" % PART_ID
SCHEM_REF = "schematic/%s_schematic.svg" % PART_ID
PCB_REF = "pcb/%s_pcb.svg" % PART_ID

SCHEM_SVG = "svg.schematic.%s_schematic.svg" % PART_ID
PCB_SVG = "svg.pcb.%s_pcb.svg" % PART_ID

# ── 几何（单位 = 0.001 in；10.16 mm = 400.0、12.7 mm = 500.0）──
# ★★ 2026-12-09 修 ✗（用户截图：右列过孔落在两列**中间** ✗）：两列过孔的间距**必须是
#   2.54 mm 的**整数倍** ✓ —— 第一版画成 9.5 mm 宽、两列相距 6.45 mm（= 2.54 格的 2.54 倍 ✗）
#   ⇒ 一列插进去、另一列必然卡在两列之间 ✗。改 **10.16 mm 宽、两列相距 7.62 mm（3 格 ✓）**。
W, H = 400.0, 500.0
HOLE_X = {"L": 50.0, "R": 350.0}                 # 距边 1.27 mm；两列相距 7.62 mm = 3 × 2.54 ✓
HOLE_Y = [50.0, 150.0, 250.0, 350.0, 450.0]      # 2.54 mm 间距（100 单位 ✓）
PAD_X = {"L": 141.0, "R": 259.0}                 # 0.95 mm 间距的两列 SMD 焊盘（居中 ✓）
PAD_Y = [175.2, 212.6, 250.0, 287.4, 324.8]      # 0.95 mm 间距（37.4 单位 ✓）
PAD_W, PAD_H = 22.0, 46.0

# 10 个通道：左列上→下 1..5、右列上→下 10..6（照实物丝印 ✓）
PINS = [("1", "L", 0), ("2", "L", 1), ("3", "L", 2), ("4", "L", 3), ("5", "L", 4),
        ("6", "R", 4), ("7", "R", 3), ("8", "R", 2), ("9", "R", 1), ("10", "R", 0)]

R_OUT, R_HOLE = 32.0, 14.0                       # 金环 / 暗孔（与 `nanoDLA` 同口径 ✓）


def breadboard_svg():
    s = '<?xml version="1.0" encoding="utf-8"?>\n'
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="10.16mm" height="12.7mm" '
          'viewBox="0 0 %.1f %.1f">\n' % (W, H))
    s += ' <g id="breadboard">\n'
    s += ('  <rect x="0" y="0" width="%.1f" height="%.1f" fill="#00aa44" '
          'stroke="#00772f" stroke-width="3"/>\n' % (W, H))
    # 铜箔走线（SMD 焊盘 → 过孔；绿油下略深）
    for i, (name, side, idx) in enumerate(PINS):
        hx, hy = HOLE_X[side], HOLE_Y[idx]
        px, py = PAD_X[side], PAD_Y[idx]
        mid = 96.0 if side == "L" else 304.0
        s += ('  <path d="M %.1f,%.1f L %.1f,%.1f L %.1f,%.1f L %.1f,%.1f" fill="none" '
              'stroke="#0a9b46" stroke-width="10" stroke-linecap="round" '
              'stroke-linejoin="round"/>\n' % (px, py, mid, py, mid, hy, hx, hy))
    # SMD 焊盘（0.95 mm 间距）
    for name, side, idx in PINS:
        px, py = PAD_X[side], PAD_Y[idx]
        s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="#c9c9c9" '
              'stroke="#8c8c8c" stroke-width="2"/>\n'
              % (px - PAD_W / 2, py - PAD_H / 2, PAD_W, PAD_H))
    # 过孔焊盘（金环 + 暗孔；接线点 = 圆心 ✓）
    for i, (name, side, idx) in enumerate(PINS):
        hx, hy = HOLE_X[side], HOLE_Y[idx]
        s += ('  <circle id="connector%spin" connectorname="%s" cx="%.1f" cy="%.1f" r="%.1f" '
              'fill="#f7bf13" stroke="#b98900" stroke-width="4"/>\n'
              % (i, name, hx, hy, R_OUT))
        s += ('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="#eeeeee" stroke="#b98900" '
              'stroke-width="2"/>\n' % (hx, hy, R_HOLE))
    # 丝印：`SOT23-10` / `0.95mm` / 编号 / 1 脚圆点
    s += ('  <text x="%.1f" y="40" font-family="OCRA" font-size="24" fill="#ffffff" '
          'text-anchor="middle" stroke="none">SOT23-10</text>\n' % (W / 2))
    s += ('  <text x="%.1f" y="482" font-family="OCRA" font-size="24" fill="#ffffff" '
          'text-anchor="middle" stroke="none">0.95mm</text>\n' % (W / 2))
    s += '  <circle cx="%.1f" cy="26" r="7" fill="#ffffff" stroke="none"/>\n' % (HOLE_X["L"])
    for name, side, idx in PINS:
        hx, hy = HOLE_X[side], HOLE_Y[idx]
        tx = hx + (36 if side == "L" else -36)
        s += ('  <text x="%.1f" y="%.1f" font-family="OCRA" font-size="22" fill="#ffffff" '
              'text-anchor="middle" stroke="none">%s</text>\n' % (tx, hy + 8, name))
    s += ' </g>\n</svg>\n'
    return s


def schematic_svg():
    """10 脚符号：左 1–5、右 10–6（长方形 ＋ 引脚线 ＋ 端点亮块，与核心件同口径 ✓）"""
    s = ('<?xml version="1.0" encoding="utf-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="0.5in" height="0.6in" '
         'viewBox="0 0 100 120">\n')
    s += ' <g id="schematic">\n'
    s += ('  <rect x="20" y="10" width="60" height="100" fill="#FFFFFF" stroke="#000000" '
          'stroke-width="0.9"/>\n')
    for i, (name, side, idx) in enumerate(PINS):
        y = 20.0 + 20.0 * idx
        if side == "L":
            x1, x2 = 0.0, 20.0
            tx, anchor = 24.0, "start"          # 脚名画在**框内**、贴着自己的边 ✓
        else:
            x1, x2 = 100.0, 80.0
            tx, anchor = 76.0, "end"
        s += ('  <line class="pin" id="connector%dpin" connectorname="%s" fill="none" '
              'stroke="#787878" stroke-width="0.75" stroke-linecap="round" '
              'x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>\n' % (i, name, x1, y, x2, y))
        s += ('  <rect class="terminal" id="connector%dterminal" x="%.1f" y="%.1f" '
              'width="0.0001" height="0.0001" stroke="none" stroke-width="0" fill="none"/>\n'
              % (i, x1, y))
        s += ('  <text x="%.1f" y="%.1f" fill="#8C8C8C" font-family="DroidSans" '
              'font-size="7" text-anchor="%s">%s</text>\n' % (tx, y + 3, anchor, name))
        # 编号画在**框外**、贴着自己的引线 ✓（`schem_check` 的两条判据各要一个 ✓）
        nx, na = (8.0, "middle") if side == "L" else (92.0, "middle")
        s += ('  <text x="%.1f" y="%.1f" fill="#8C8C8C" font-family="DroidSans" '
              'font-size="7" text-anchor="%s">%s</text>\n' % (nx, y - 3, na, name))
    s += ('  <text x="50" y="114" fill="#8C8C8C" font-family="DroidSans" font-size="6" '
          'text-anchor="middle">SOT23-10</text>\n')
    s += ' </g>\n</svg>\n'
    return s


def pcb_svg():
    """过孔件：10 个 2.0 mm 焊盘 / 1.0 mm 孔，2.54 mm 脚距；丝印 9.5×12.7 外廓 ✓"""
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="10.16mm" height="12.7mm" '
         'viewBox="0 0 9.5 12.7">\n')
    s += ' <g id="copper1">\n  <g id="copper0">\n'
    for i, (name, side, idx) in enumerate(PINS):
        cx = HOLE_X[side] / 1000.0 * 25.4
        cy = HOLE_Y[idx] / 1000.0 * 25.4
        s += ('   <circle id="connector%dpad" connectorname="%s" cx="%.3f" cy="%.3f" r="1.0" '
              'fill="none" stroke="#f7bf13" stroke-width="0.5"/>\n' % (i, name, cx, cy))
        s += '   <circle cx="%.3f" cy="%.3f" r="0.45" fill="#0d0d0d" stroke="none"/>\n' % (cx, cy)
    s += '  </g>\n </g>\n'
    s += ' <g id="silkscreen">\n'
    s += ('  <rect x="0.1" y="0.1" width="9.3" height="12.5" fill="none" stroke="#f0f0f0" '
          'stroke-width="0.12"/>\n')
    s += ('  <text x="5.08" y="2.2" font-family="OCRA" font-size="0.9" fill="#f0f0f0" '
          'text-anchor="middle" stroke="none">SOT23-10</text>\n')
    s += ' </g>\n</svg>\n'
    return s


def icon_svg():
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n')
    s += '  <g id="breadboard">\n'
    s += ('    <rect x="9" y="3" width="14" height="26" rx="1" ry="1" fill="#00aa44" '
          'stroke="#00772f" stroke-width="0.8"/>\n')
    for y in (6, 11, 16, 21, 26):
        s += '    <circle cx="11.4" cy="%.1f" r="1.5" fill="#f7bf13"/>\n' % y
        s += '    <circle cx="20.6" cy="%.1f" r="1.5" fill="#f7bf13"/>\n' % y
    for y in (13, 15.5, 18):
        s += '    <rect x="14.6" y="%.1f" width="1.6" height="1.2" fill="#c9c9c9"/>\n' % y
    s += '  </g>\n</svg>\n'
    return s


def fzp_xml():
    conns = []
    for i, (name, side, idx) in enumerate(PINS):
        hx, hy = HOLE_X[side], HOLE_Y[idx]
        conns.append(
            '  <connector id="connector%d" name="%s" type="male">\n'
            '   <description>Channel %s (header hole at %.2f, %.2f)</description>\n'
            '   <views>\n'
            '    <breadboardView><p layer="breadboard" svgId="connector%dpin"/></breadboardView>\n'
            '    <schematicView><p layer="schematic" svgId="connector%dpin" '
            'terminalId="connector%dterminal"/></schematicView>\n'
            '    <pcbView><p layer="copper0" svgId="connector%dpad"/>'
            '<p layer="copper1" svgId="connector%dpad"/></pcbView>\n'
            '   </views>\n'
            '  </connector>\n' % (i, name, name, hx, hy, i, i, i, i, i))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="0.9.9b" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>SOT23-10 Adapter</title>\n'
        ' <label>U</label>\n'
        ' <date>2026-12-09</date>\n'
        ' <tags><tag>adapter</tag><tag>SOT23-10</tag><tag>MSOP10</tag>'
        '<tag>breakout</tag><tag>2.54mm</tag><tag>through-hole</tag></tags>\n'
        ' <properties>\n'
        '  <property name="family">breakout board</property>\n'
        '  <property name="package">THT 2x5-pin (2.54mm)</property>\n'
        '  <property name="size">10.16 x 12.7 mm</property>\n'
        '  <property name="pitches">0.95 mm (SMD) to 2.54 mm (header)</property>\n'
        '  <property name="part number">SOT23-10-Adapter</property>\n'
        ' </properties>\n'
        ' <description>SOT23-10 / MSOP-10 to 2.54 mm breakout carrier, 10.16 x 12.7 mm. '
        'Five 2.54 mm holes on each side (left top-to-bottom 1-2-3-4-5, right top-to-bottom '
        '10-9-8-7-6) and two columns of 0.95 mm SMD pads in the middle.</description>\n'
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
        % (PART_ID, ICON_REF, BB_REF, SCHEM_REF, PCB_REF, "".join(conns)))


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
