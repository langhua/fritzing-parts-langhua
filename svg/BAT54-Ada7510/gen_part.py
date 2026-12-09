# -*- coding: utf-8 -*-
"""Generate **`BAT54-Ada7510`** —— `SOT23-Adapter-7510` 转接小板 ＋ 板上已焊一颗 `BAT54`。

★ 做法与 `BAT54S-Ada7510` **完全一样** ✓（用户 2026-12-09 定 ✓「类似地做个 BAT54-Ada7510」）：
  空转接板不能当器件用 ✗ ⇒ 板 ＋ 芯片做成一个件，芯片画在丝印层 ✓。
  ★ 而且三个视图**照抄 `BAT54_SOT23_1` 那个件** ✓（用户给 `BAT54S-Ada7510` 定的规矩 ✓）：
    面包板 = 那个件的 icon 图形（黑本体 ＋ `KL1` ＋ 三条腿）、
    PCB = 那个件的 SOT-23 三块贴片焊盘、
    原理图 = 那个件的单只肖特基符号（`1 —▷|— 3`，`2` = **nc**）✓。

```
     ┌──────┐
     │ ▮ BAT54 ▮ │          ← SOT-23 本体（黑，丝印 KL1）＋ 三条腿焊在 3 个 SMD 焊盘上
     │   KL1    │
     └──────┘
        ●1   ●3   ●2         ← 这 3 只是连接器（`A` / `K` / `NC` ✓）
```

★ 连接器 `connector0/1/2` = 丝印 `1`（左）/ `2`（右）/ `3`（中）✓ ——
  **与 `BAT54_SOT23_1` 的 `A` / `NC` / `K` 一一对应** ✓（换件时落点不动 ✓）。
★ 板尺寸 / 孔位与 `SOT23-Adapter-7510` 完全一致（7.5 × 10 mm）✓。
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "BAT54-Ada7510"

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
PAD_X = {"connector0": 47.6378,       # 左  = 丝印 `1` = `A`
         "connector2": 147.6378,      # 中  = 丝印 `3` = `K`
         "connector1": 247.6378}      # 右  = 丝印 `2` = `NC`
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
    # `BAT54` 本体 = **直接照抄 `BAT54` 那个件的 icon 图形** ✓（黑本体 ＋ `KL1` ＋ 三条腿），
    #   缩放到三条腿正好压住三个 SMD 焊盘 ✓（腿距 8.4 icon 单位 ↔ 焊盘 74.7 单位 ⇒ k≈8.893）
    K, TX, TY = 8.893, 5.36, 109.7
    s += '  <g transform="translate(%.3f,%.3f) scale(%.4f)">\n' % (TX, TY, K)
    s += ('   <rect x="8" y="11.8" width="16" height="7.2" rx="1" ry="1" fill="#303030" '
          'stroke="none"/>\n')
    s += '   <circle cx="11.8" cy="17.6" r="0.8" fill="#c0c0c0" stroke="none"/>\n'
    s += ('   <text x="16.5" y="17.2" font-family="sans-serif" font-size="4.5" '
          'font-weight="bold" fill="#c0c0c0" text-anchor="middle">KL1</text>\n')
    s += '   <rect x="10.6" y="19.0" width="2.4" height="2.4" fill="#8d8c8c"/>\n'
    s += '   <rect x="19.0" y="19.0" width="2.4" height="2.4" fill="#8d8c8c"/>\n'
    s += '   <rect x="14.8" y="9.4" width="2.4" height="2.4" fill="#8d8c8c"/>\n'
    s += '  </g>\n'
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
    """**直接照抄 `BAT54` 那个件的原理图** ✓（单只肖特基：`1`=A、`3`=K、`2`=nc）

    —— 脚序与 `BAT54_SOT23_1` 同号同序（`connector0`=A、`connector1`=NC、`connector2`=K）✓
    """
    s = ('<?xml version="1.0" encoding="utf-8"?>\n'
         '<svg version="1.1" xmlns="http://www.w3.org/2000/svg" x="0px" y="0px" '
         'width="0.6477778in" height="0.3278889in" viewBox="0 0 58.3 29.51" '
         'xml:space="preserve">\n')
    s += ' <g id="schematic">\n'
    s += ('  <line class="pin" id="connector0pin" connectorname="1" fill="none" '
          'stroke="#787878" stroke-width="0.75" stroke-linecap="round" '
          'x1="0.35" y1="7.56" x2="16.2" y2="7.56"/>\n')
    s += ('  <rect class="terminal" id="connector0terminal" x="0.35" y="7.56" width="0.0001" '
          'height="0.0001" stroke="none" stroke-width="0" fill="none"/>\n')
    s += ('  <text transform="matrix(1 0 0 1 6.86 6.51)" fill="#8C8C8C" '
          'font-family="DroidSans" font-size="2.5">1</text>\n')
    s += '  <polygon fill="#000000" stroke="none" points="16.2,4.68 16.2,10.44 21.96,7.56"/>\n'
    s += ('  <line fill="none" stroke="#000000" stroke-width="0.9" stroke-linecap="round" '
          'x1="21.96" y1="4.68" x2="21.96" y2="10.44"/>\n')
    s += ('  <line fill="none" stroke="#787878" stroke-width="0.75" stroke-linecap="round" '
          'x1="21.96" y1="7.56" x2="43.55" y2="7.56"/>\n')
    s += ('  <line class="pin" id="connector2pin" connectorname="3" fill="none" '
          'stroke="#787878" stroke-width="0.75" stroke-linecap="round" '
          'x1="43.55" y1="7.56" x2="57.951" y2="7.56"/>\n')
    s += ('  <rect class="terminal" id="connector2terminal" x="57.951" y="7.56" width="0.0001" '
          'height="0.0001" stroke="none" stroke-width="0" fill="none"/>\n')
    s += ('  <text transform="matrix(1 0 0 1 50.06 6.51)" fill="#8C8C8C" '
          'font-family="DroidSans" font-size="2.5">3</text>\n')
    s += ('  <line class="pin" id="connector1pin" connectorname="2" fill="none" '
          'stroke="#787878" stroke-width="0.75" stroke-linecap="round" '
          'x1="29.15" y1="17.2" x2="29.15" y2="29.159"/>\n')
    s += ('  <rect class="terminal" id="connector1terminal" x="29.15" y="29.159" width="0.0001" '
          'height="0.0001" stroke="none" stroke-width="0" fill="none"/>\n')
    s += ('  <text transform="matrix(1 0 0 1 26.0 27.8)" fill="#8C8C8C" '
          'font-family="DroidSans" font-size="2.5">2</text>\n')
    s += ('  <text transform="matrix(1 0 0 1 31.4 26.9)" fill="#8C8C8C" '
          'font-family="DroidSans" font-size="2.2">nc</text>\n')
    s += ' </g>\n</svg>\n'
    return s


def pcb_svg():
    """**直接照抄 `BAT54` 那个件的 PCB** ✓（SOT-23 三块贴片焊盘 ＋ 丝印外形 ＋ 极性点）"""
    s = ('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="3.0mm" height="2.9mm" '
         'viewBox="0 0 300 290" id="svg2">\n')
    s += ('  <g id="copper1">\n'
          '    <rect width="80" height="90" x="15" y="200" id="connector0pin" '
          'style="fill:#f7bf13;fill-opacity:1;stroke:none"/>\n'
          '    <rect width="80" height="90" x="205" y="200" id="connector1pin" '
          'style="fill:#f7bf13;fill-opacity:1;stroke:none"/>\n'
          '    <rect width="80" height="90" x="110" y="0" id="connector2pin" '
          'style="fill:#f7bf13;fill-opacity:1;stroke:none"/>\n'
          '  </g>\n')
    s += ('  <g id="silkscreen">\n'
          '    <rect width="290" height="90" x="5" y="100" '
          'style="fill:none;stroke:#ffffff;stroke-width:10;stroke-opacity:1"/>\n'
          '    <circle cx="55" cy="195" r="10" '
          'style="fill:#ffffff;fill-opacity:1;stroke:none"/>\n'
          '  </g>\n')
    s += '</svg>\n'
    return s


def icon_svg():
    """小图标：绿板 ＋ 三个过孔 ＋ 黑本体（`KL1`）"""
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n')
    s += '  <g id="breadboard">\n'
    s += ('    <rect x="9" y="3" width="14" height="26" rx="1" ry="1" fill="#00aa44" '
          'stroke="#00772f" stroke-width="0.8"/>\n')
    for cx in (12.0, 16.0, 20.0):
        s += '    <circle cx="%.1f" cy="6" r="1.7" fill="#f7bf13"/>\n' % cx
    s += '    <rect x="13" y="12" width="6" height="8" rx="0.8" fill="#1b1b1b"/>\n'
    s += ('    <text x="16" y="18" font-family="OCRA" font-size="2.6" fill="#e8e8e8" '
          'text-anchor="middle">KL1</text>\n')
    s += '  </g>\n</svg>\n'
    return s


def fzp_xml():
    names = {"connector0": ("1", "A", "Pin 1 - anode"),
             "connector1": ("2", "NC", "Pin 2 - not connected"),
             "connector2": ("3", "K", "Pin 3 - cathode")}
    conns = []
    for cid, cx in sorted(PAD_X.items()):
        silk, netname, desc = names[cid]
        conns.append(
            '  <connector id="%s" name="%s" type="male">\n'
            '   <description>%s (board silk %s)</description>\n'
            '   <views>\n'
            '    <breadboardView><p layer="breadboard" svgId="%spin"/></breadboardView>\n'
            '    <schematicView><p layer="schematic" svgId="%spin" '
            'terminalId="%sterminal"/></schematicView>\n'
            '    <pcbView><p layer="copper1" svgId="%spin"/></pcbView>\n'
            '   </views>\n'
            '  </connector>\n' % (cid, netname, desc, silk, cid, cid, cid, cid))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="0.9.9b" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>BAT54 on Adapter 7.5x10</title>\n'
        ' <label>D</label>\n'
        ' <date>2026-12-09</date>\n'
        ' <tags><tag>diode</tag><tag>schottky</tag><tag>BAT54</tag><tag>KL1</tag>'
        '<tag>adapter</tag><tag>SOT-23</tag></tags>\n'
        ' <properties>\n'
        '  <property name="family">Diode</property>\n'
        '  <property name="type">Schottky</property>\n'
        '  <property name="package">SOT-23 on 7.5 x 10 mm carrier</property>\n'
        '  <property name="part number">BAT54-Ada7510</property>\n'
        '  <property name="silk">KL1</property>\n'
        ' </properties>\n'
        ' <description>BAT54 (single Schottky diode, SOT-23, marking KL1) soldered on a '
        'SOT-23 to 2.54 mm breakout carrier (7.5 x 10 mm). Pin order on the board, '
        'left to right: 1-3-2; pin 1 = A, pin 3 = K, pin 2 = not connected.</description>\n'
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
        '    <layer layerId="silkscreen"/>\n'
        '    <layer layerId="copper1"/>\n'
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
