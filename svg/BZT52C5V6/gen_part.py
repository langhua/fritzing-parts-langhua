#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen_part.py — 生成 Fritzing 自定义元件 BZT52C5V6（5.6V 稳压二极管，SOD-123）。

来源 / 用途
===========
· 用户 2026-12-23 下单（淘宝/天猫 欧贝顿旗舰店 订单 3316613847055009372）：
  **BZT52C5V6 W9 5.6V 贴片稳压二极管 SOD-123** ×50；2026-12-26 到货。
· 用在像素台架 `BR+` ↔ `GND` 的源侧分流钳位（`AuroraTessellation-NFC/hardware/pixel/README.md` §7 方案 A）：
  **色环端（阴极）= `connector0` → `BR+`；无环端（阳极）= `connector1` → `GND`**。
· SOD-123 是贴片件：面包板上是把两根引脚焊在管子上、把腿掰到两个孔里（"∏"形）。
  ⇒ 面包板视图用 **可弯脚（legId）** 画法：本体 2.68×1.6 mm 画在中间，两条腿由 sketch 的
     `<leg>` 点决定长度/方向（与库里的 `Resistor-0603` 同一个 Fritzing 口径）✓。

四个视图（AGENTS.md §2）：icon → breadboard → schematic → pcb。
· 面包板：本体 + 阴极色环 + 丝印"W9" + 两个焊盘点；腿用 `connector0leg/1leg`（Fritzing 会
  按 sketch 的 `<leg>` 重画）；
· 原理图：稳压管符号（三角形朝左指向 Z 形阴极条）；脚名 `K`（cathode）/ `A`（anode）；
· PCB：SOD-123 贴片焊盘（0.8×1.0 mm，中心距 3.24 mm；数值与库里 `SOD-123` 那颗一致）。

用法：python gen_part.py
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "BZT52C5V6"
FZPZ = "BZT52C5V6.fzpz"
TITLE = "BZT52C5V6 Zener Diode (SOD-123)"
LABEL = "D"
DATE = "2026-12-26"

SVG_HDR = '<?xml version="1.0" encoding="UTF-8"?>\n'

# mm（面包板视图 / 本体）
BW, BH = 2.68, 1.60                 # SOD-123 本体（2.68 × 1.60 mm）
PAD0_X, PAD1_X = 4.00, 8.00         # 两个焊盘点（局部 mm）
LEG0_NEAR, LEG1_NEAR = 4.66, 7.34   # 腿靠本体那一端（= BODY 两端）
CANVAS_W, CANVAS_H = 12.00, 4.00


def gen_icon_svg():
    """元件箱图标：深色 SOD-123 本体 ＋ 阴极色环 ＋ 5V6 丝印（32 × 16）。"""
    L = [SVG_HDR,
         '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="16" '
         'viewBox="0 0 32 16">\n',
         '  <g id="icon">\n',
         '    <line x1="1" y1="8" x2="6" y2="8" stroke="#8c8c8c" stroke-width="1.5" stroke-linecap="round"/>\n',
         '    <line x1="26" y1="8" x2="31" y2="8" stroke="#8c8c8c" stroke-width="1.5" stroke-linecap="round"/>\n',
         '    <rect x="5" y="2.5" width="22" height="11" rx="1.2" ry="1.2" '
         'fill="#242424" stroke="#0b0b0b" stroke-width="0.8"/>\n',
         '    <rect x="7.2" y="3.2" width="2.4" height="9.6" fill="#c8c8c8" stroke="none"/>\n',
         '    <text x="18.2" y="9.7" font-size="4.2" fill="#d0d0d0" text-anchor="middle" '
         'font-family="DroidSans">5V6</text>\n',
         '  </g>\n</svg>\n']
    return "".join(L)


def gen_breadboard_svg():
    """面包板视图：本体（2.68×1.6mm）＋ 色环 + W9；两条腿用 legId（可在 sketch 里掰到任意孔）。"""
    L = [SVG_HDR,
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="0 0 %.2f %.2f">\n' % (CANVAS_W, CANVAS_H, CANVAS_W, CANVAS_H),
         '  <g id="breadboard">\n',
         # 可弯腿（Fritzing 按 sketch 的 <leg> 重画；这里给默认朝向）
         '    <line id="connector0leg" x1="%.2f" y1="2.00" x2="%.2f" y2="2.00" '
         'stroke="#8c8c8c" stroke-width="0.30" stroke-linecap="round"/>\n' % (PAD0_X, LEG0_NEAR),
         '    <line id="connector1leg" x1="%.2f" y1="2.00" x2="%.2f" y2="2.00" '
         'stroke="#8c8c8c" stroke-width="0.30" stroke-linecap="round"/>\n' % (LEG1_NEAR, PAD1_X),
         # 本体 + 阴极色环（在左端 = connector0）+ 丝印 W9
         '    <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="0.16" ry="0.16" '
         'fill="#242424" stroke="#0b0b0b" stroke-width="0.05"/>\n'
         % (LEG0_NEAR, (CANVAS_H - BH) / 2.0, BW, BH),
         '    <rect x="%.2f" y="%.2f" width="0.30" height="%.2f" fill="#c8c8c8" stroke="none"/>\n'
         % (LEG0_NEAR + 0.22, (CANVAS_H - BH) / 2.0 + 0.05, BH - 0.10),
         '    <text x="6.35" y="2.22" font-size="0.52" fill="#d0d0d0" text-anchor="middle" '
         'font-family="DroidSans">W9</text>\n',
         # 两个焊盘点（Fritzing 的连接器锚点）
         '    <circle id="connector0pin" connectorname="K" cx="%.2f" cy="2.00" r="0.26" '
         'fill="#f7bf13" stroke="#8a6d00" stroke-width="0.05"/>\n' % PAD0_X,
         '    <circle id="connector1pin" connectorname="A" cx="%.2f" cy="2.00" r="0.26" '
         'fill="#f7bf13" stroke="#8a6d00" stroke-width="0.05"/>\n' % PAD1_X,
         '  </g>\n</svg>\n']
    return "".join(L)


def gen_schematic_svg():
    """稳压管符号（BAT54 同款 Fritzing 风格）：左 = K（connector0），右 = A（connector1）。"""
    y = 7.56
    L = [SVG_HDR,
         '<svg version="1.1" xmlns="http://www.w3.org/2000/svg" x="0px" y="0px" '
         'width="0.6477778in" height="0.168in" viewBox="0 0 58.3 15.12" xml:space="preserve">\n',
         ' <g id="schematic">\n',
         # pin K（左）
         '  <line class="pin" id="connector0pin" connectorname="K" fill="none" stroke="#787878" '
         'stroke-width="0.75" stroke-linecap="round" x1="0.35" y1="%.2f" x2="22.0" y2="%.2f"/>\n'
         % (y, y),
         '  <rect class="terminal" id="connector0terminal" x="0.35" y="%.2f" width="0.0001" '
         'height="0.0001" stroke="none" stroke-width="0" fill="none"/>\n' % y,
         '  <text transform="matrix(1 0 0 1 6.86 6.51)" fill="#8C8C8C" font-family="DroidSans" '
         'font-size="2.5">K</text>\n',
         # 阴极条 + 稳压管 Z 形两折
         '  <line fill="none" stroke="#000000" stroke-width="0.9" stroke-linecap="round" '
         'x1="22.0" y1="4.40" x2="22.0" y2="10.72"/>\n',
         '  <line fill="none" stroke="#000000" stroke-width="0.9" stroke-linecap="round" '
         'x1="22.0" y1="4.40" x2="23.30" y2="3.10"/>\n',
         '  <line fill="none" stroke="#000000" stroke-width="0.9" stroke-linecap="round" '
         'x1="22.0" y1="10.72" x2="20.70" y2="12.02"/>\n',
         # 三角形（阳极在右 → 尖朝左指阴极条）
         '  <polygon fill="#000000" stroke="none" points="36.5,4.68 36.5,10.44 22.3,7.56"/>\n',
         '  <line fill="none" stroke="#787878" stroke-width="0.75" stroke-linecap="round" '
         'x1="36.5" y1="%.2f" x2="43.55" y2="%.2f"/>\n' % (y, y),
         # pin A（右）
         '  <line class="pin" id="connector1pin" connectorname="A" fill="none" stroke="#787878" '
         'stroke-width="0.75" stroke-linecap="round" x1="43.55" y1="%.2f" x2="57.951" y2="%.2f"/>\n'
         % (y, y),
         '  <rect class="terminal" id="connector1terminal" x="57.951" y="%.2f" width="0.0001" '
         'height="0.0001" stroke="none" stroke-width="0" fill="none"/>\n' % y,
         '  <text transform="matrix(1 0 0 1 50.06 6.51)" fill="#8C8C8C" font-family="DroidSans" '
         'font-size="2.5">A</text>\n',
         ' </g>\n</svg>\n']
    return "".join(L)


def gen_pcb_svg():
    """PCB 视图：SOD-123 贴片焊盘（0.8×1.0 mm，中心距 3.24 mm；数值同库里 `SOD-123`）。"""
    L = [SVG_HDR,
         '<svg xmlns="http://www.w3.org/2000/svg" width="4.264mm" height="2.000mm" '
         'viewBox="0 0 426.4 200">\n',
         '  <g id="copper1">\n',
         '    <rect id="connector0pin" x="10" y="50" width="80" height="100" '
         'style="fill:#f7bf13;fill-opacity:1;stroke:none"/>\n',
         '    <rect id="connector1pin" x="334" y="50" width="80" height="100" '
         'style="fill:#f7bf13;fill-opacity:1;stroke:none"/>\n',
         '  </g>\n',
         '  <g id="silkscreen">\n',
         '    <rect x="78" y="20" width="268" height="160" fill="none" stroke="#f0f0f0" '
         'stroke-width="8"/>\n',
         '    <rect x="92" y="28" width="22" height="144" fill="#f0f0f0" stroke="none"/>\n',
         '  </g>\n</svg>\n']
    return "".join(L)


def gen_fzp():
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="1.0.3" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <date>%s</date>\n'
        ' <label>%s</label>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>%s</title>\n'
        ' <tags>\n'
        '  <tag>diode</tag>\n  <tag>zener</tag>\n  <tag>voltage regulator</tag>\n'
        '  <tag>BZT52C5V6</tag>\n  <tag>SOD-123</tag>\n  <tag>5.6V</tag>\n  <tag>SMD</tag>\n'
        ' </tags>\n'
        ' <properties>\n'
        '  <property name="family">diode</property>\n'
        '  <property name="type">Zener</property>\n'
        '  <property name="part number">BZT52C5V6</property>\n'
        '  <property name="package">SOD-123</property>\n'
        '  <property name="zener voltage">5.6V</property>\n'
        '  <property name="tolerance">±5%%</property>\n'
        '  <property name="power">500mW</property>\n'
        '  <property name="marking">W9</property>\n'
        ' </properties>\n'
        ' <description>BZT52C5V6 5.6 V Zener diode (SOD-123, 500 mW, ±5%%, marking W9). '
        'Cathode = connector0 (K, banded end), anode = connector1 (A). '
        'Breadboard view uses Fritzing bendable legs (legId): solder the SOD-123 across two '
        'pins/wires and bend the legs to the required breadboard holes.</description>\n'
        ' <views>\n'
        '  <iconView>\n'
        '   <layers image="icon/%s_icon.svg">\n'
        '    <layer layerId="icon"/>\n'
        '   </layers>\n'
        '  </iconView>\n'
        '  <breadboardView>\n'
        '   <layers image="breadboard/%s_breadboard.svg">\n'
        '    <layer layerId="breadboard"/>\n'
        '   </layers>\n'
        '  </breadboardView>\n'
        '  <schematicView>\n'
        '   <layers image="schematic/%s_schematic.svg">\n'
        '    <layer layerId="schematic"/>\n'
        '   </layers>\n'
        '  </schematicView>\n'
        '  <pcbView>\n'
        '   <layers image="pcb/%s_pcb.svg">\n'
        '    <layer layerId="silkscreen"/>\n'
        '    <layer layerId="copper1"/>\n'
        '   </layers>\n'
        '  </pcbView>\n'
        ' </views>\n'
        ' <connectors>\n'
        '  <connector id="connector0" name="K" type="male">\n'
        '   <description>Cathode (banded end)</description>\n'
        '   <views>\n'
        '    <breadboardView><p layer="breadboard" svgId="connector0pin" legId="connector0leg"/></breadboardView>\n'
        '    <schematicView><p layer="schematic" svgId="connector0pin" terminalId="connector0terminal"/></schematicView>\n'
        '    <pcbView><p layer="copper1" svgId="connector0pin"/></pcbView>\n'
        '   </views>\n'
        '  </connector>\n'
        '  <connector id="connector1" name="A" type="male">\n'
        '   <description>Anode</description>\n'
        '   <views>\n'
        '    <breadboardView><p layer="breadboard" svgId="connector1pin" legId="connector1leg"/></breadboardView>\n'
        '    <schematicView><p layer="schematic" svgId="connector1pin" terminalId="connector1terminal"/></schematicView>\n'
        '    <pcbView><p layer="copper1" svgId="connector1pin"/></pcbView>\n'
        '   </views>\n'
        '  </connector>\n'
        ' </connectors>\n'
        '</module>\n'
        % (PART_ID, DATE, LABEL, TITLE, PART_ID, PART_ID, PART_ID, PART_ID))


def main():
    files = {
        "svg.icon.%s_icon.svg" % PART_ID: gen_icon_svg(),
        "svg.breadboard.%s_breadboard.svg" % PART_ID: gen_breadboard_svg(),
        "svg.schematic.%s_schematic.svg" % PART_ID: gen_schematic_svg(),
        "svg.pcb.%s_pcb.svg" % PART_ID: gen_pcb_svg(),
        "part.%s.fzp" % PART_ID: gen_fzp(),
    }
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
