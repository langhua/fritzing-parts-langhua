#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen_part.py —— Fritzing 自定义元件 **WCH-LinkE-V**（WCH-LinkE 的**竖插版**，Type-C 版）。

★ 为什么要另做一个件（2026-12-16 用户报 ✓）：
  实物是 **2×5 卧式（right-angle）排针** —— 两排针在板厚方向上下叠着。插面包板时板子**竖着**：
  一排 5 根落进孔里，另一排（相隔 2.54 mm）**落进中缝**（那里没有孔）⇒ 「一半插入」。
  旧件 `WCH-LinkE` 画的是「平躺」（两排针画成并排两列、都进孔）⇒ 竖插以后**左右顺序对不上** ✗
  （用户实测：丝印面朝自己、USB 朝上 ⇒ 落孔那排**从左到右** = `5V0 3V3 GND DIO CLK`）。

★★ 引脚（出处 = 用户 2026-12-16 实测 ＋ 2026-10-18 口述丝印名 ✓）
  · 落孔排（`y = 0`，**左→右**）：`5V0` `3V3` `GND` `DIO` `CLK`
  · 中缝排（`y = +PITCH`，**左→右**）：`RST` `3V3` `GND` `TX` `RX`
    配对＝同一列上下两根：5V0↔RST、3V3↔3V3、GND↔GND、DIO↔TX、CLK↔RX ✓
    （与旧件 `WCH-LinkE` 的配对**一致** ✓，竖起来以后左右反过来 ✓）
  · `connector` 编号与旧件**同号**（connector0=RX … connector9=5V0 ✓）⇒ 网表 / EXPECT 不用改 ✓

★ 画法（照 `nanoDLA` 那套「竖着的台面仪器」✓）：
  落孔排在 `y=0`、中缝排在 `y=+2.54 mm`；**板体朝下伸**（= 旧件在 sketch 里的外观 ✓），
  USB Type-C 在**最下端**；引脚名是竖排丝印（落孔排的名字在针**上方**、中缝排的在**下方** ✓）。
  只做 **breadboard + icon** 两个视图（台面仪器不焊到板上 ✓；`fzp_check` 的 `TOOL_FAMILIES`
  已把 programmer 列为例外 ✓）。
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "WCH-LinkE-V"
FZPZ = "WCH-LinkE-V.fzpz"

MM = 1000.0 / 25.4          # 1 mm = 39.37 单位（1 单位 = 0.001 in）
PITCH = 100.0               # 2.54 mm
BODY_W_MM, BODY_L_MM = 16.5, 42.0       # 板 16.5 × 42 mm（用户卡尺 ✓）
R_OUT, R_HOLE = 37.4, 17.7              # 金环 / 内孔（与旧件、nanoDLA 同口径 ✓）

#  (connector id, 丝印名, 第几列 0..4) —— 左→右
ROW_LAND = [("connector9", "5V0", 0), ("connector8", "3V3", 1), ("connector7", "GND", 2),
            ("connector6", "DIO", 3), ("connector5", "CLK", 4)]
ROW_CHAN = [("connector4", "RST", 0), ("connector3", "3V3", 1), ("connector2", "GND", 2),
            ("connector1", "TX", 3), ("connector0", "RX", 4)]

PINS = [
    ("connector0", "RX", "中缝排（最右）RX = 串口 RX"),
    ("connector1", "TX", "中缝排 TX = 串口 TX"),
    ("connector2", "GND", "中缝排 GND = 地"),
    ("connector3", "3V3", "中缝排 3V3 = 3.3V"),
    ("connector4", "RST", "中缝排（最左）RST = 复位"),
    ("connector5", "CLK", "落孔排（最右）CLK = SWD 时钟 = SWCLK"),
    ("connector6", "DIO", "落孔排 DIO = SWD 数据 = SWDIO ★ 烧录用"),
    ("connector7", "GND", "落孔排 GND = 地 ★ 烧录用"),
    ("connector8", "3V3", "落孔排 3V3 = 3.3V（**不要接**：板子自己供电）"),
    ("connector9", "5V0", "落孔排（最左）5V0 = 5V（USB 直通）"),
]
BUSES = [("GND", ["connector2", "connector7"]), ("3V3", ["connector3", "connector8"])]


def xs():
    return [i * PITCH for i in range(5)]


def board_box():
    """(cx, left, right, top, bottom)：板体（`top` 在针上方 3.8 mm ⇒ 让出丝印位置 ✓）。"""
    cx = 2 * PITCH
    bw, bl = BODY_W_MM * MM, BODY_L_MM * MM
    top = -150.0
    return cx, cx - bw / 2.0, cx + bw / 2.0, top, top + bl


def breadboard_svg():
    cx, left, right, top, bottom = board_box()
    bw, bl = right - left, bottom - top
    usb_h = 6.0 * MM
    # 画布原点从 (0,0) 起算（工具按「元素中心 × 比例」算接线点，负原点会整体偏 ✗）
    OX, OY = -left + 60.0, -top + 60.0
    W, H = bw + 120.0, bl + usb_h + 120.0
    s = '<?xml version="1.0" encoding="utf-8"?>\n'
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="%.3fmm" height="%.3fmm" '
          'viewBox="0 0 %.1f %.1f">\n' % (W / MM, H / MM, W, H))
    s += ' <g id="breadboard" transform="translate(%.1f,%.1f)">\n' % (OX, OY)
    # 板
    s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="34" fill="#1d3a72" '
          'stroke="#12264c" stroke-width="8"/>\n' % (left, top, bw, bl))
    # 主控（黑方块 ＋ 1 脚白点）
    s += ('  <rect x="%.1f" y="700.0" width="190" height="190" rx="10" fill="#232323" '
          'stroke="#0a0a0f" stroke-width="5"/>\n' % (cx - 95))
    s += ('  <circle cx="%.1f" cy="720.0" r="9" fill="#f0f0f0" stroke="none"/>\n' % (cx - 75))
    # 两个按键（IAP / MODE）
    for bx, nm in ((-250.0, "IAP"), (120.0, "MODE")):
        s += ('  <rect x="%.1f" y="1010.0" width="130" height="120" rx="16" fill="#e2e2e2" '
              'stroke="#9a9a9a" stroke-width="5"/>\n' % (cx + bx))
        s += ('  <circle cx="%.1f" cy="1070.0" r="34" fill="#9a9a9a" stroke="none"/>\n'
              % (cx + bx + 65))
        s += ('  <text x="0" y="0" transform="translate(%.1f,1200) rotate(90)" '
              'font-family="OCRA" font-size="38" fill="#cfe0ff" text-anchor="start" '
              'stroke="none">%s</text>\n' % (cx + bx + 20, nm))
    # 丝印件名
    s += ('  <text x="0" y="0" transform="translate(%.1f,430) rotate(90)" '
          'font-family="OCRA" font-size="62" fill="#f0f4f7" text-anchor="middle" '
          'stroke="none">WCH-LinkE</text>\n' % cx)
    # USB Type-C（最下端伸出）
    s += ('  <rect x="%.1f" y="%.1f" width="330" height="%.1f" rx="26" fill="#dcdcdc" '
          'stroke="#9a9a9a" stroke-width="8"/>\n' % (cx - 165, bottom - 150, usb_h + 150))
    s += ('  <rect x="%.1f" y="%.1f" width="180" height="%.1f" rx="16" fill="#8c8c8c" '
          'stroke="none"/>\n' % (cx - 90, bottom + 20, usb_h - 60))
    # 引脚名（竖排丝印）：落孔排 → 针上方；中缝排 → 针下方
    for (_cid, name, _i), x in zip(ROW_LAND, xs()):
        s += ('  <text x="0" y="0" transform="translate(%.1f,-58) rotate(90)" '
              'font-family="OCRA" font-size="40" fill="#f0f4f7" text-anchor="end" '
              'stroke="none">%s</text>\n' % (x, name))
    for (_cid, name, _i), x in zip(ROW_CHAN, xs()):
        s += ('  <text x="0" y="0" transform="translate(%.1f,158) rotate(90)" '
              'font-family="OCRA" font-size="40" fill="#f0f4f7" text-anchor="start" '
              'stroke="none">%s</text>\n' % (x, name))
    # 排针：金环 ＋ 内圈暗孔（连接点 = 内圈圆心 ✓）
    for (cid, name, _i), x in zip(ROW_LAND, xs()):
        s += '  <circle cx="%.1f" cy="0" r="%.1f" fill="#f7bf13" stroke="none"/>\n' % (x, R_OUT)
        s += ('  <circle id="%spin" connectorname="%s" cx="%.1f" cy="0" r="%.1f" '
              'fill="#1a1a1a" stroke="none"/>\n' % (cid, name, x, R_HOLE))
    for (cid, name, _i), x in zip(ROW_CHAN, xs()):
        s += ('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f7bf13" stroke="none"/>\n'
              % (x, PITCH, R_OUT))
        s += ('  <circle id="%spin" connectorname="%s" cx="%.1f" cy="%.1f" r="%.1f" '
              'fill="#1a1a1a" stroke="none"/>\n' % (cid, name, x, PITCH, R_HOLE))
    s += ' </g>\n</svg>\n'
    return s


def icon_svg():
    """icon：竖着的小板 ＋ 顶上一排 5 个金点（不带字）。"""
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n')
    s += ' <g id="breadboard">\n'
    s += ('  <rect x="10.6" y="1.4" width="10.8" height="27.0" rx="1.4" fill="#1d3a72" '
          'stroke="#12264c" stroke-width="0.6"/>\n')
    s += ('  <rect x="13.0" y="27.0" width="6.0" height="2.6" rx="0.5" fill="#dcdcdc" '
          'stroke="#9a9a9a" stroke-width="0.3"/>\n')
    s += '  <rect x="13.9" y="12.0" width="4.2" height="4.2" rx="0.4" fill="#232323"/>\n'
    for i in range(5):
        px = 12.2 + i * 1.65
        s += '  <circle cx="%.2f" cy="5.0" r="1.25" fill="#f7bf13" stroke="none"/>\n' % px
        s += '  <circle cx="%.2f" cy="5.0" r="0.6" fill="#1a1a1a" stroke="none"/>\n' % px
    s += ' </g>\n</svg>\n'
    return s


def fzp_xml():
    conns = []
    for cid, nm, desc in PINS:
        conns.append(
            '  <connector id="%s" name="%s" type="male">\n'
            '   <description>%s</description>\n'
            '   <views>\n'
            '    <breadboardView>\n'
            '     <p layer="breadboard" svgId="%spin"/>\n'
            '    </breadboardView>\n'
            '   </views>\n'
            '  </connector>\n' % (cid, nm, desc, cid))
    buses = []
    for bid, ids in BUSES:
        buses.append('  <bus id="%s">\n%s\n  </bus>\n'
                     % (bid, "\n".join('   <nodeMember connectorId="%s"/>' % i for i in ids)))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="1.0.3" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <date>2026-12-16</date>\n'
        ' <label>LINK-V</label>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>WCH-LinkE Debugger/Programmer (USB Type-C, vertical insert)</title>\n'
        ' <tags>\n'
        '  <tag>WCH-LinkE</tag>\n'
        '  <tag>debugger</tag>\n'
        '  <tag>programmer</tag>\n'
        '  <tag>SWD</tag>\n'
        '  <tag>USB Type-C</tag>\n'
        ' </tags>\n'
        ' <properties>\n'
        '  <property name="package">42 x 16.5 x 1.6 mm, USB Type-C, '
        '2x5 2.54mm right-angle header (vertical insert)</property>\n'
        '  <property name="family">Programmer</property>\n'
        '</properties>\n'
        ' <description>WCH-LinkE (USB Type-C revision) drawn in its BREADBOARD (vertical) '
        'position. The 2x5 2.54mm right-angle header is stacked in two rows, so only ONE row '
        'goes into the holes and the other row (2.54mm away) lands in the centre channel '
        '("half inserted"). With the silkscreen side (RX/TX/GND/3V3/RST) facing you and '
        'USB-C on top, the inserted row reads LEFT to RIGHT: 5V0, 3V3, GND, DIO, CLK. '
        'Breadboard-only part (bench tool, never soldered): to flash connect DIO, GND and '
        '5V0; do not connect 3V3.</description>\n'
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
        ' </views>\n'
        ' <connectors>\n%s </connectors>\n'
        ' <buses>\n%s </buses>\n'
        '</module>\n'
    ) % (PART_ID, PART_ID, PART_ID, "".join(conns), "".join(buses))


def main():
    files = {
        "svg.breadboard.%s_breadboard.svg" % PART_ID: breadboard_svg(),
        "svg.icon.%s_icon.svg" % PART_ID: icon_svg(),
        "part.%s.fzp" % PART_ID: fzp_xml(),
    }
    for name, content in files.items():
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("wrote", name)
    fzpz_dir = os.path.abspath(os.path.join(OUT_DIR, "..", "..", "fzpz"))
    os.makedirs(fzpz_dir, exist_ok=True)
    with zipfile.ZipFile(os.path.join(fzpz_dir, FZPZ), "w", zipfile.ZIP_DEFLATED) as z:
        for name in files:
            z.write(os.path.join(OUT_DIR, name), arcname=name)
    print("wrote", os.path.join(fzpz_dir, FZPZ))


if __name__ == "__main__":
    main()
