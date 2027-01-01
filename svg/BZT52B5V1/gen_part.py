#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen_part.py — 生成 Fritzing 自定义元件 BZT52B5V1（5.1V 稳压二极管，SOD-123）。

来源 / 用途
===========
· 用户 2026-12-26：BZT52B5V1 **2W8**（SOD-123，5.1 V，B 档 ±2%，350 mW）—— 台架 120 的
  BZT52C5V6（5.6 V）实测**没能阻止**过压导致 006 重启；这颗 5.1 V 是下一个候选（到货后
  替换 `D9` 再试 `BR+` ↔ `GND` 钳位能力）。
· 用在像素台架 `BR+` ↔ `GND` 的源侧分流钳位（`AuroraTessellation-NFC/hardware/pixel/README.md` §9l）：
  **色环端（阴极）= `connector0` → `BR+`；无环端（阳极）= `connector1` → `GND`**。
· SOD-123 是贴片件：面包板上的实物做法 = 把 SOD-123 焊在 **2 针 2.54 mm 排针**的针顶
  （跨过去，像 `TVS-Ada2P` 那样）。两针正好 **100 mil** ⇒ 直接跨相邻两个面包板孔
  （`TVS on 2.54 mm` 同一个载体画法：5.08 × 2.54 mm 黑塑体 + 两针顶 + 骑在上面的 SOD-123）。
  PCB 视图仍是裸 SOD-123 的贴片焊盘；排针只是面包板载体 ✓。

四个视图（AGENTS.md §2）：icon → breadboard → schematic → pcb。
· 面包板：2 针 2.54 mm 排针载体 + 针顶横焊 SOD-123（阴极色环在左、丝印"2W8"、底部 5V1）；
· 原理图：稳压管符号（三角形朝左指向 Z 形阴极条）；脚名 `K`（cathode）/ `A`（anode）；
· PCB：SOD-123 贴片焊盘（0.8×1.0 mm，中心距 3.24 mm；数值与库里 `SOD-123` 那颗一致）。

用法：python gen_part.py
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "BZT52B5V1"
FZPZ = "BZT52B5V1.fzpz"
TITLE = "BZT52B5V1 Zener on 2-pin 2.54mm header"
LABEL = "D"
DATE = "2026-12-26"

SVG_HDR = '<?xml version="1.0" encoding="UTF-8"?>\n'

# 面包板载体（像 TVS-Ada2P）：2 针 2.54 mm 排针 + 针顶横焊 SOD-123（单位 = 0.001 in）
W, H = 200.0, 100.0                 # 5.08 × 2.54 mm（两针相距 100 mil）
PAD_Y = 50.0
PAD_X = {"connector0": 50.0, "connector1": 150.0}
BODY = (54.0, 21.0, 146.0, 79.0)    # SOD-123 本体（约 2.34 × 1.47 mm，横跨两针顶）


def gen_icon_svg():
    """元件箱图标：深色 SOD-123 本体 ＋ 阴极色环 ＋ 5V1 丝印（32 × 16）。"""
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
         'font-family="DroidSans">5V1</text>\n',
         '  </g>\n</svg>\n']
    return "".join(L)


def gen_breadboard_svg():
    """面包板视图：像 TVS-Ada2P —— 2 针 2.54 mm 排针（5.08 × 2.54 mm 黑塑体、两针相距 100 mil）
    + 针顶横焊 SOD-123（阴极色环靠左 = connector0 / K，阳极在右 = connector1 / A）。"""
    cx0, cx1 = PAD_X["connector0"], PAD_X["connector1"]
    x0, y0, x1, y1 = BODY
    L = [SVG_HDR,
         '<svg xmlns="http://www.w3.org/2000/svg" width="5.08mm" height="2.54mm" '
         'viewBox="0 0 %.4f %.4f">\n' % (W, H),
         ' <g id="breadboard">\n',
         # 排针黑塑料体 + 中间断针凹槽
         '  <rect x="2" y="2" width="%.1f" height="%.1f" rx="7" ry="7" fill="#1b1b1b" '
         'stroke="#000000" stroke-width="3"/>\n' % (W - 4, H - 4),
         '  <line x1="100" y1="8" x2="100" y2="92" stroke="#333333" '
         'stroke-width="4" stroke-linecap="round"/>\n',
         # 两根针顶（0.64 mm 见方，镀金）
         '  <rect x="%.1f" y="%.1f" width="25" height="25" fill="#d9b64a" '
         'stroke="#8a6d00" stroke-width="3"/>\n' % (cx0 - 12.5, PAD_Y - 12.5),
         '  <rect x="%.1f" y="%.1f" width="25" height="25" fill="#d9b64a" '
         'stroke="#8a6d00" stroke-width="3"/>\n' % (cx1 - 12.5, PAD_Y - 12.5),
         # 两端锡点（针顶 ↔ 本体）
         '  <rect x="%.1f" y="%.1f" width="20" height="16" fill="#cfcfcf" '
         'stroke="#9a9a9a" stroke-width="2"/>\n' % (cx0 - 10.0, PAD_Y - 8.0),
         '  <rect x="%.1f" y="%.1f" width="20" height="16" fill="#cfcfcf" '
         'stroke="#9a9a9a" stroke-width="2"/>\n' % (cx1 - 10.0, PAD_Y - 8.0),
         # SOD-123 本体 + 阴极色环（在左端 = connector0）+ 丝印 2W8
         '  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="6" ry="6" fill="#262626" '
         'stroke="#0b0b0b" stroke-width="3"/>\n' % (x0, y0, x1 - x0, y1 - y0),
         '  <rect x="%.1f" y="%.1f" width="13" height="%.1f" fill="#c8c8c8" '
         'stroke="none"/>\n' % (x0 + 4.0, y0 + 4.0, (y1 - y0) - 8.0),
         '  <text x="109.0" y="57.0" font-family="OCRA" font-size="18" fill="#d0d0d0" '
         'text-anchor="middle" stroke="none">2W8</text>\n',
         # 丝印：脚名（上）＋ 稳压值（下）
         '  <text x="%.1f" y="16" font-family="OCRA" font-size="16" fill="#e8e8e8" '
         'text-anchor="middle" stroke="none">K</text>\n' % cx0,
         '  <text x="%.1f" y="16" font-family="OCRA" font-size="16" fill="#e8e8e8" '
         'text-anchor="middle" stroke="none">A</text>\n' % cx1,
         '  <text x="100" y="95" font-family="OCRA" font-size="15" fill="#9e9e9e" '
         'text-anchor="middle" stroke="none">5V1</text>\n',
         # 连接器锚点（= 两根针的孔心 ✓）
         '  <circle id="connector0pin" connectorname="K" cx="%.1f" cy="%.1f" r="15.0" '
         'fill="none" stroke="#f7bf13" stroke-width="2"/>\n' % (cx0, PAD_Y),
         '  <circle id="connector1pin" connectorname="A" cx="%.1f" cy="%.1f" r="15.0" '
         'fill="none" stroke="#f7bf13" stroke-width="2"/>\n' % (cx1, PAD_Y),
         ' </g>\n</svg>\n']
    return "".join(L)


def gen_schematic_svg():
    """稳压管符号：照 Fritzing 核心 `diode_zener.svg` 的画法（**空心三角 ＋ Z 形阴极条**），
    镜像成「左 = K（connector0）、右 = A（connector1）」。

    ★ 用户 2027-01-02：「把 D9 换为 Fritzing 自带的齐纳二极管，它的画法更专业」——
      原来那个是**实心黑三角 ＋ 三条独立竖线**（自己画的，粗），这次按核心件的**比例与线宽**
      （stroke 0.7、white 填充、折角 round）重画，只做左右镜像（核心件是「阴极在右」）。
    ★ 两个 `terminal` 的坐标（0.35 / 57.951、y=7.56）**一个字没动** ⇒ 走线不用改 ✓。
    """
    y = 7.56
    L = [SVG_HDR,
         '<svg version="1.1" xmlns="http://www.w3.org/2000/svg" x="0px" y="0px" '
         'width="0.6477778in" height="0.168in" viewBox="0 0 58.3 15.12" xml:space="preserve">\n',
         ' <g id="schematic">\n',
         # pin K（左）：0.35 → 阴极条（x=24.0）
         '  <line class="pin" id="connector0pin" connectorname="K" fill="none" stroke="#787878" '
         'stroke-width="0.75" stroke-linecap="round" x1="0.35" y1="%.2f" x2="24.0" y2="%.2f"/>\n'
         % (y, y),
         '  <rect class="terminal" id="connector0terminal" x="0.35" y="%.2f" width="0.0001" '
         'height="0.0001" stroke="none" stroke-width="0" fill="none"/>\n' % y,
         '  <text transform="matrix(1 0 0 1 6.86 6.51)" fill="#8C8C8C" font-family="DroidSans" '
         'font-size="2.5">K</text>\n',
         # 阴极条（Z 形：上端朝外（左）、下端朝内（右）—— 核心件那头是反的，镜像过来）
         '  <polyline fill="none" stroke="#000000" stroke-width="0.7" stroke-linecap="round" '
         'stroke-linejoin="round" points="22.5,3.96 24.0,3.96 24.0,11.16 25.5,11.16"/>\n',
         # 阳极三角（**空心**、白底 —— 阳极在右 ⇒ 尖朝左指阴极条）
         '  <polygon fill="#FFFFFF" stroke="#000000" stroke-width="0.7" stroke-linecap="round" '
         'stroke-linejoin="round" points="32.4,3.96 32.4,11.16 24.0,7.56"/>\n',
         # 阳极引线 → pin A（右）
         '  <line fill="none" stroke="#787878" stroke-width="0.75" stroke-linecap="round" '
         'x1="32.4" y1="%.2f" x2="43.55" y2="%.2f"/>\n' % (y, y),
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
        '  <tag>BZT52B5V1</tag>\n  <tag>SOD-123</tag>\n  <tag>5.1V</tag>\n  <tag>SMD</tag>\n'
        '  <tag>header</tag>\n  <tag>pin header</tag>\n  <tag>2.54mm</tag>\n  <tag>carrier</tag>\n'
        ' </tags>\n'
        ' <properties>\n'
        '  <property name="family">diode</property>\n'
        '  <property name="type">Zener</property>\n'
        '  <property name="part number">BZT52B5V1</property>\n'
        '  <property name="package">Zener on 2.54 mm 2-pad carrier</property>\n'
        '  <property name="zener voltage">5.1V</property>\n'
        '  <property name="tolerance">±2%%</property>\n'
        '  <property name="power">350mW</property>\n'
        '  <property name="marking">2W8</property>\n'
        '  <property name="silk">5V1</property>\n'
        ' </properties>\n'
        ' <description>BZT52B5V1 5.1 V Zener diode (SOD-123, 350 mW, ±2%%, marking 2W8) on a '
        '2-pin 2.54 mm pin header (the SOD-123 is soldered across the top of the two pins - '
        'the real-world build). The two pins are exactly 100 mil apart, so it plugs straight '
        'between two adjacent breadboard holes. Cathode = connector0 (K, banded end), '
        'anode = connector1 (A). Lower Vz than BZT52C5V6 (5.1 V vs 5.6 V) candidate clamp '
        'for BR+ / GND clamping. PCB view is the bare SOD-123 footprint (0.8 x 1.0 mm pads, '
        '3.24 mm pitch); the pin header is only the breadboard carrier.</description>\n'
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
        '   <description>Carrier pin 0 (K, cathode / banded end) at 50.0, 50.0</description>\n'
        '   <views>\n'
        '    <breadboardView><p layer="breadboard" svgId="connector0pin"/></breadboardView>\n'
        '    <schematicView><p layer="schematic" svgId="connector0pin" terminalId="connector0terminal"/></schematicView>\n'
        '    <pcbView><p layer="copper1" svgId="connector0pin"/></pcbView>\n'
        '   </views>\n'
        '  </connector>\n'
        '  <connector id="connector1" name="A" type="male">\n'
        '   <description>Carrier pin 1 (A, anode) at 150.0, 50.0</description>\n'
        '   <views>\n'
        '    <breadboardView><p layer="breadboard" svgId="connector1pin"/></breadboardView>\n'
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
