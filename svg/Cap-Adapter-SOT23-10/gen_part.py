# -*- coding: utf-8 -*-
"""Generate **`Cap-Adapter-SOT23-10`** —— `SOT23-10` 转接小板 ＋ 板上已焊一只 `0603` 电容。

**为什么做成"一个整体件"** ✓（用户 2026-12-09 定 ✓，见 `data-acquisition.md` §10.24）：
Fritzing 的**面包板视图**没法把一只 SMD 件"贴"到另一只件的焊盘上 ✗ ——
把 `SOT23-10-Adapter` ＋ `C0603` 两个实例叠放画，只是位置重叠、挪一个就散 ✗。
⇒ 干脆把"板 ＋ 焊在上面的电容"做成**一个件**：器件画在丝印层、只暴露真正要用的两个孔 ✓。

```
        ●1（不用）            ●10（不用）
         ○ ┌────────────────┐ ○
         ○ │ ▮▮    ┌──┐    ▮▮ │ ○
         ○ │ ▮▮    │C4│    ▮▮ │ ○      ← 0603 焊在 `pin5`/`pin6` 那两个焊盘之间
         ○ │ ▮▮    └──┘    ▮▮ │ ○
        ●5 ───── 焊盘 ───── ●6         ← **这两只是连接器**（相距 7.62 mm = 3 × 2.54 ✓）
           └────────────────┘
              ← 10.16 mm →   ↑ 12.7 mm
```

★ 连接器只有 **2 只**（`connector0` = `pin5`、`connector1` = `pin6`），其余 8 个孔只当丝印画着 ✓
  —— 这样插到面包板上就是"一颗两端器件"，不会像 10 脚件那样留 8 个悬空脚 ✓。
★ 板尺寸 / 孔位 / 焊盘位与 `SOT23-10-Adapter` **完全一致**（10.16 × 12.7 mm，两列过孔 7.62 mm）✓
  ⇒ 换件时落点不动 ✓。

Follows the Fritzing part-dev-guide（`viewBox` 从 `0 0` 起算 ✓；schematic 脚名在框内、编号在框外 ✓）。
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "Cap-Adapter-SOT23-10"
VALUE = "254 pF"                 # ★ Phase B 定值后改这一个常量、重跑即可 ✓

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
# 真正接出去的两只（最下一排 ⇒ 与线圈内圈焊盘同一行 ✓）
CONN = [("connector0", "L", 4, "1"), ("connector1", "R", 4, "2")]

CAP_Y = PAD_Y[4]                 # 电容焊在第 5 排（最下一排）的两个焊盘之间 ✓


def breadboard_svg():
    s = '<?xml version="1.0" encoding="utf-8"?>\n'
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="10.16mm" height="12.7mm" '
          'viewBox="0 0 %.1f %.1f">\n' % (W, H))
    s += ' <g id="breadboard">\n'
    s += ('  <rect x="0" y="0" width="%.1f" height="%.1f" fill="#00aa44" '
          'stroke="#00772f" stroke-width="3"/>\n' % (W, H))
    # 铜箔走线：最下一排两个焊盘 → 两个过孔
    for side in ("L", "R"):
        s += ('  <path d="M %.1f,%.1f L %.1f,%.1f L %.1f,%.1f" fill="none" stroke="#0a9b46" '
              'stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>\n'
              % (PAD_X[side], CAP_Y, HOLE_X[side] + (30 if side == "L" else -30), CAP_Y,
                 HOLE_X[side], HOLE_Y[4]))
    # 其余 8 个孔不接线，只把 SMD 焊盘画出来 ✓
    for side, idx, _n in PIN_NUM:
        px, py = PAD_X[side], PAD_Y[idx]
        s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="#c9c9c9" '
              'stroke="#8c8c8c" stroke-width="2"/>\n'
              % (px - PAD_W / 2, py - PAD_H / 2, PAD_W, PAD_H))
    # 电容（0603：米色本体 ＋ 两端银电极，横放）焊在最下一排两个焊盘之间
    cx = (PAD_X["L"] + PAD_X["R"]) / 2.0
    s += ('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#b9b9b9" stroke-width="10"/>\n'
          % (PAD_X["L"], CAP_Y, PAD_X["R"], CAP_Y))
    s += ('  <rect x="%.1f" y="%.1f" width="56" height="30" rx="3" fill="#c9a26b" '
          'stroke="#8c6b3c" stroke-width="2"/>\n' % (cx - 28, CAP_Y - 15))
    s += ('  <rect x="%.1f" y="%.1f" width="13" height="30" rx="2" fill="#d8d8d8" '
          'stroke="#8c8c8c" stroke-width="2"/>\n' % (cx - 28, CAP_Y - 15))
    s += ('  <rect x="%.1f" y="%.1f" width="13" height="30" rx="2" fill="#d8d8d8" '
          'stroke="#8c8c8c" stroke-width="2"/>\n' % (cx + 15, CAP_Y - 15))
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
    s += ('  <text x="%.1f" y="130" font-family="OCRA" font-size="26" fill="#ffffff" '
          'text-anchor="middle" stroke="none">C4 %s</text>\n' % (W / 2, VALUE))
    s += '  <circle cx="%.1f" cy="26" r="7" fill="#ffffff" stroke="none"/>\n' % HOLE_X["L"]
    for side, idx, num in PIN_NUM:
        hx, hy = HOLE_X[side], HOLE_Y[idx]
        tx = hx + (36 if side == "L" else -36)
        s += ('  <text x="%.1f" y="%.1f" font-family="OCRA" font-size="20" fill="#ffffff" '
              'text-anchor="middle" stroke="none">%s</text>\n' % (tx, hy + 7, num))
    s += ' </g>\n</svg>\n'
    return s


def schematic_svg():
    """电容符号：两条极板 ＋ 两根引线（脚名在框内、编号在框外 ✓）"""
    s = ('<?xml version="1.0" encoding="utf-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="0.5in" height="0.4in" '
         'viewBox="0 0 100 80">\n')
    s += ' <g id="schematic">\n'
    s += ('  <rect x="20" y="10" width="60" height="60" fill="#FFFFFF" stroke="#000000" '
          'stroke-width="0.9"/>\n')
    # 极板
    s += '  <line x1="46" y1="28" x2="46" y2="52" stroke="#000000" stroke-width="2.2"/>\n'
    s += '  <line x1="54" y1="28" x2="54" y2="52" stroke="#000000" stroke-width="2.2"/>\n'
    # 引线（= 两只脚）
    s += ('  <line class="pin" id="connector0pin" connectorname="1" fill="none" '
          'stroke="#787878" stroke-width="0.75" stroke-linecap="round" '
          'x1="0" y1="40" x2="46" y2="40"/>\n')
    s += ('  <rect class="terminal" id="connector0terminal" x="0" y="40" width="0.0001" '
          'height="0.0001" stroke="none" stroke-width="0" fill="none"/>\n')
    s += ('  <line class="pin" id="connector1pin" connectorname="2" fill="none" '
          'stroke="#787878" stroke-width="0.75" stroke-linecap="round" '
          'x1="100" y1="40" x2="54" y2="40"/>\n')
    s += ('  <rect class="terminal" id="connector1terminal" x="100" y="40" width="0.0001" '
          'height="0.0001" stroke="none" stroke-width="0" fill="none"/>\n')
    s += ('  <text x="24" y="36" fill="#8C8C8C" font-family="DroidSans" font-size="7" '
          'text-anchor="start">1</text>\n')
    s += ('  <text x="76" y="36" fill="#8C8C8C" font-family="DroidSans" font-size="7" '
          'text-anchor="end">2</text>\n')
    s += ('  <text x="8" y="34" fill="#8C8C8C" font-family="DroidSans" font-size="7" '
          'text-anchor="middle">1</text>\n')
    s += ('  <text x="92" y="34" fill="#8C8C8C" font-family="DroidSans" font-size="7" '
          'text-anchor="middle">2</text>\n')
    s += ('  <text x="50" y="66" fill="#8C8C8C" font-family="DroidSans" font-size="6" '
          'text-anchor="middle">%s</text>\n' % VALUE)
    s += ' </g>\n</svg>\n'
    return s


def pcb_svg():
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="10.16mm" height="12.7mm" '
         'viewBox="0 0 10.16 12.7">\n')
    s += ' <g id="copper1">\n  <g id="copper0">\n'
    for cid, side, idx, _n in CONN:
        cx = HOLE_X[side] / 1000.0 * 25.4
        cy = HOLE_Y[idx] / 1000.0 * 25.4
        s += ('   <circle id="%spad" connectorname="%s" cx="%.3f" cy="%.3f" r="1.0" '
              'fill="none" stroke="#f7bf13" stroke-width="0.5"/>\n'
              % (cid, _n, cx, cy))
        s += '   <circle cx="%.3f" cy="%.3f" r="0.45" fill="#0d0d0d" stroke="none"/>\n' % (cx, cy)
    s += '  </g>\n </g>\n'
    s += ' <g id="silkscreen">\n'
    s += ('  <rect x="0.1" y="0.1" width="9.96" height="12.5" fill="none" stroke="#f0f0f0" '
          'stroke-width="0.12"/>\n')
    s += ('  <text x="5.08" y="2.2" font-family="OCRA" font-size="1.1" fill="#f0f0f0" '
          'text-anchor="middle" stroke="none">C4 %s</text>\n' % VALUE)
    s += ' </g>\n</svg>\n'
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
    s += '    <rect x="12.2" y="19.4" width="3.2" height="5" fill="#43597d"/>\n'
    s += '    <rect x="11.4" y="20.2" width="1.4" height="3.4" fill="#c9c9c9"/>\n'
    s += '    <rect x="15" y="20.2" width="1.4" height="3.4" fill="#c9c9c9"/>\n'
    s += '  </g>\n</svg>\n'
    return s


def fzp_xml():
    conns = []
    for cid, side, idx, name in CONN:
        hx, hy = HOLE_X[side], HOLE_Y[idx]
        conns.append(
            '  <connector id="%s" name="%s" type="male">\n'
            '   <description>Header hole %s at %.2f, %.2f</description>\n'
            '   <views>\n'
            '    <breadboardView><p layer="breadboard" svgId="%spin"/></breadboardView>\n'
            '    <schematicView><p layer="schematic" svgId="%spin" '
            'terminalId="%sterminal"/></schematicView>\n'
            '    <pcbView><p layer="copper0" svgId="%spad"/>'
            '<p layer="copper1" svgId="%spad"/></pcbView>\n'
            '   </views>\n'
            '  </connector>\n' % (cid, name, name, hx, hy, cid, cid, cid, cid, cid))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="0.9.9b" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>Cap on SOT23-10 Adapter</title>\n'
        ' <label>C</label>\n'
        ' <date>2026-12-09</date>\n'
        ' <tags><tag>capacitor</tag><tag>adapter</tag><tag>SOT23-10</tag>'
        '<tag>C0G</tag><tag>resonance</tag><tag>13.56MHz</tag></tags>\n'
        ' <properties>\n'
        '  <property name="family">Capacitor</property>\n'
        '  <property name="package">0603 on 10.16 x 12.7 mm carrier</property>\n'
        '  <property name="capacitance" showInLabel="yes">%s</property>\n'
        '  <property name="tolerance">±5%%</property>\n'
        '  <property name="dielectric">C0G/NP0</property>\n'
        '  <property name="voltage">50V</property>\n'
        '  <property name="part number">Cap-Adapter-SOT23-10</property>\n'
        ' </properties>\n'
        ' <description>0603 capacitor (C0G, %s) soldered on a SOT23-10 / MSOP-10 to '
        '2.54 mm breakout carrier. Only the two header holes of the bottom row '
        '(7.62 mm apart) are exposed as connectors.</description>\n'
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
        % (PART_ID, VALUE, VALUE, ICON_REF, BB_REF, SCHEM_REF, PCB_REF, "".join(conns)))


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
