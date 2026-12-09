# -*- coding: utf-8 -*-
"""Generate **`BAT54S-Ada7510`** —— `SOT23-Adapter-7510` 转接小板 ＋ 板上已焊一颗 `BAT54S`。

**为什么做成"一个整体件"** ✓（用户 2026-12-09 定 ✓，见 `data-acquisition.md` §10.24）：
空转接板**不能当器件用** ✗ —— 之前台架图直接拿 `SOT23-Adapter-7510` 冒充 `D4`，
图上看着像"一颗二极管"，其实只是块电路板，`BAT54S` 本体完全没画 ✓。
⇒ 板 ＋ 芯片做成一个件，芯片画在丝印层 ✓。

```
    ○1              ○10?   ← 7.5 × 10 mm 绿板；3 个 2.54 mm 过孔（丝印左→右 `1 3 2` ✓）
     ┌──────┐
     │ ▮ BAT54S ▮ │          ← SOT-23 本体（黑）＋ 三条腿焊在 3 个 SMD 焊盘上
     │   KL4     │
     └──────┘
        ●1   ●3   ●2         ← 这 3 只是连接器（`A1` / 中点 `K1+A2` / `K2` ✓）
```

★ 连接器 `connector0/1/2` = 丝印 `1`（左）/ `2`（右）/ `3`（中）✓ ——
  **与 `BAT54S_SOT23_1` 的 A1 / K2 / 中点 一一对应** ✓（换件时落点不动 ✓）。
★ 板尺寸 / 孔位与 `SOT23-Adapter-7510` 完全一致（7.5 × 10 mm）✓。
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "BAT54S-Ada7510"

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

# ── 与 `SOT23-Adapter-7510` 完全一致的几何（单位 = 0.001 in，7.5 × 10 mm ✓）──
W, H = 295.2756, 393.7008
PAD_Y = 50.0
PAD_X = {"connector0": 47.6378,       # 左  = 丝印 `1` = `A1`
         "connector2": 147.6378,      # 中  = 丝印 `3` = 中点 `K1+A2`
         "connector1": 247.6378}      # 右  = 丝印 `2` = `K2`
PAD_NAME = {"connector0": "1", "connector1": "2", "connector2": "3"}
R_OUT, R_HOLE = 32.0, 14.0

# SOT-23 三个 SMD 焊盘（上二下一 ✓）
SMD = ((110.3, 290.0), (185.0, 290.0), (147.6378, 212.0))


def breadboard_svg():
    s = '<?xml version="1.0" encoding="utf-8"?>\n'
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="7.5mm" height="10mm" '
          'viewBox="0 0 %.4f %.4f">\n' % (W, H))
    s += ' <g id="breadboard">\n'
    s += ('  <rect x="0" y="0" width="%.4f" height="%.4f" fill="#00aa44" '
          'stroke="#00772f" stroke-width="3"/>\n' % (W, H))
    # 铜箔走线（3 个 SMD 焊盘 → 3 个过孔）
    for cx, cy, hx in ((110.3, 290.0, 47.6378), (185.0, 290.0, 247.6378),
                       (147.6378, 212.0, 147.6378)):
        s += ('  <path d="M %.1f,%.1f L %.1f,%.1f L %.1f,%.1f" fill="none" stroke="#0a9b46" '
              'stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>\n'
              % (cx, cy, hx, (cy + 84) / 2.0, hx, 84.0))
    # SOT-23 焊盘
    for cx, cy in SMD:
        s += ('  <rect x="%.1f" y="%.1f" width="44" height="46" rx="4" fill="#c9c9c9" '
              'stroke="#8c8c8c" stroke-width="2"/>\n' % (cx - 22, cy - 23))
    # `BAT54S` 本体（黑色 SOT-23 ＋ 三条腿）—— 这是"空板"和"器件"的区别所在 ✓
    s += ('  <rect x="108" y="228" width="80" height="76" rx="6" fill="#1b1b1b" '
          'stroke="#000000" stroke-width="3"/>\n')
    for x1, y1, x2, y2 in ((112, 300, 104, 316), (148, 190, 147.6, 206), (184, 300, 192, 316)):
        s += ('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c9c9c9" '
              'stroke-width="12" stroke-linecap="round"/>\n' % (x1, y1, x2, y2))
    s += ('  <circle cx="118" cy="240" r="6" fill="#d8d8d8" stroke="none"/>\n')
    s += ('  <text x="148" y="262" font-family="OCRA" font-size="26" fill="#e8e8e8" '
          'text-anchor="middle" stroke="none">BAT54S</text>\n')
    s += ('  <text x="148" y="292" font-family="OCRA" font-size="22" fill="#9fd0a0" '
          'text-anchor="middle" stroke="none">KL4</text>\n')
    # 丝印编号（左→右 `1 3 2` ✓）＋ 过孔（连接点 = 圆心 ✓）
    for cid, cx in sorted(PAD_X.items()):
        s += ('  <text x="%.1f" y="132" font-family="OCRA" font-size="52" fill="#ffffff" '
              'text-anchor="middle" stroke="none">%s</text>\n' % (cx, PAD_NAME[cid]))
        s += ('  <circle id="%spin" connectorname="%s" cx="%.1f" cy="%.1f" r="%.1f" '
              'fill="#f7bf13" stroke="#b98900" stroke-width="4"/>\n'
              % (cid, PAD_NAME[cid], cx, PAD_Y, R_OUT))
        s += ('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="#eeeeee" stroke="#b98900" '
              'stroke-width="2"/>\n' % (cx, PAD_Y, R_HOLE))
    s += ' </g>\n</svg>\n'
    return s


def schematic_svg():
    """3 脚方框 ＋ 脚名（框内）＋ 编号（框外）"""
    s = ('<?xml version="1.0" encoding="utf-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="0.5in" height="0.4in" '
         'viewBox="0 0 100 80">\n')
    s += ' <g id="schematic">\n'
    s += ('  <polygon points="25,15 75,15 75,65 25,65" fill="#FFFFFF" stroke="#000000" '
          'stroke-width="0.9"/>\n')
    for cid, y, name in (("connector0", 30.0, "1"), ("connector2", 40.0, "3"),
                         ("connector1", 50.0, "2")):
        s += ('  <line class="pin" id="%spin" connectorname="%s" fill="none" stroke="#787878" '
              'stroke-width="0.75" stroke-linecap="round" x1="0" y1="%.1f" x2="25" y2="%.1f"/>\n'
              % (cid, name, y, y))
        s += ('  <rect class="terminal" id="%sterminal" x="0" y="%.1f" width="0.0001" '
              'height="0.0001" stroke="none" stroke-width="0" fill="none"/>\n' % (cid, y))
        s += ('  <text x="29" y="%.1f" fill="#8C8C8C" font-family="DroidSans" font-size="6" '
              'text-anchor="start">%s</text>\n' % (y + 2.5, name))
        s += ('  <text x="8" y="%.1f" fill="#8C8C8C" font-family="DroidSans" font-size="6" '
              'text-anchor="middle">%s</text>\n' % (y - 2.5, name))
    s += ('  <text x="50" y="42" fill="#000000" font-family="DroidSans" font-size="6" '
          'text-anchor="middle">BAT54S</text>\n')
    s += ' </g>\n</svg>\n'
    return s


def pcb_svg():
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="7.5mm" height="10mm" '
         'viewBox="0 0 7.5 10">\n')
    s += ' <g id="copper1">\n  <g id="copper0">\n'
    for cid, cx in sorted(PAD_X.items()):
        x = cx / 1000.0 * 25.4
        y = PAD_Y / 1000.0 * 25.4
        s += ('   <circle id="%spad" connectorname="%s" cx="%.3f" cy="%.3f" r="1.0" '
              'fill="none" stroke="#f7bf13" stroke-width="0.5"/>\n'
              % (cid, PAD_NAME[cid], x, y))
        s += '   <circle cx="%.3f" cy="%.3f" r="0.45" fill="#0d0d0d" stroke="none"/>\n' % (x, y)
    s += '  </g>\n </g>\n'
    s += ' <g id="silkscreen">\n'
    s += ('  <rect x="0.1" y="0.1" width="7.3" height="9.8" fill="none" stroke="#f0f0f0" '
          'stroke-width="0.12"/>\n')
    s += ('  <text x="3.75" y="2.6" font-family="OCRA" font-size="1.0" fill="#f0f0f0" '
          'text-anchor="middle" stroke="none">BAT54S</text>\n')
    s += ' </g>\n</svg>\n'
    return s


def icon_svg():
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n')
    s += '  <g id="breadboard">\n'
    s += ('    <rect x="9" y="3" width="14" height="26" rx="1" ry="1" fill="#00aa44" '
          'stroke="#00772f" stroke-width="0.8"/>\n')
    for cx in (12.0, 16.0, 20.0):
        s += '    <circle cx="%.1f" cy="26" r="1.7" fill="#f7bf13"/>\n' % cx
    s += '    <rect x="13" y="8" width="6" height="8" rx="0.8" fill="#1b1b1b"/>\n'
    s += '    <text x="16" y="14" font-family="OCRA" font-size="2.6" fill="#e8e8e8" ' \
         'text-anchor="middle">S</text>\n'
    s += '  </g>\n</svg>\n'
    return s


def fzp_xml():
    conns = []
    for cid, cx in sorted(PAD_X.items()):
        conns.append(
            '  <connector id="%s" name="%s" type="male">\n'
            '   <description>Header hole %s at %.4f, %.1f</description>\n'
            '   <views>\n'
            '    <breadboardView><p layer="breadboard" svgId="%spin"/></breadboardView>\n'
            '    <schematicView><p layer="schematic" svgId="%spin" '
            'terminalId="%sterminal"/></schematicView>\n'
            '    <pcbView><p layer="copper0" svgId="%spad"/>'
            '<p layer="copper1" svgId="%spad"/></pcbView>\n'
            '   </views>\n'
            '  </connector>\n' % (cid, PAD_NAME[cid], PAD_NAME[cid], cx, PAD_Y,
                                   cid, cid, cid, cid, cid))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="0.9.9b" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>BAT54S on Adapter 7.5x10</title>\n'
        ' <label>D</label>\n'
        ' <date>2026-12-09</date>\n'
        ' <tags><tag>diode</tag><tag>schottky</tag><tag>BAT54S</tag><tag>KL4</tag>'
        '<tag>adapter</tag><tag>SOT-23</tag><tag>clamp</tag></tags>\n'
        ' <properties>\n'
        '  <property name="family">diode</property>\n'
        '  <property name="package">SOT-23 on 7.5 x 10 mm carrier</property>\n'
        '  <property name="part number">BAT54S-Ada7510</property>\n'
        '  <property name="silk">KL4</property>\n'
        ' </properties>\n'
        ' <description>BAT54S (dual series Schottky, SOT-23, marking KL4) soldered on a '
        'SOT-23 to 2.54 mm breakout carrier (7.5 x 10 mm). Pin order on the board, '
        'left to right: 1-3-2; pin 1 = A1, pin 3 = common K1+A2, pin 2 = K2.\\n'
        'Netlist roles differ per project.</description>\n'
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
