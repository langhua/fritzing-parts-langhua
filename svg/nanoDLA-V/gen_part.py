#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen_part.py —— Fritzing 自定义元件 **nanoDLA-V**（nanoDLA 的**中缝竖插版**）。

★ 为什么另做一个件（2026-12-16 用户："nanoDLA 也是同样情况 ⇒ 也做一个中缝竖插版" ✓）：
  nanoDLA 是 USB 棒、尾端一枚 **2×5 2.54 mm 排针**（两排针在 PCB 正反两面）⇒ 插进面包板时
  **棒子竖着**：**一排 5 根进孔、另一排（2.54 mm 外）落进中缝**（那里没有孔）。
  旧件 `nanoDLA` 的**落点**本来就是这么算的（第二排 `y=+2.54 mm`），但它是按"猜的 18×42 mm"
  画的、两排针在壳子里看不太出"哪排进孔" ⇒ 这个件照实物重画：
  · 本体按照片实测 **53 × 24 mm**（用户 2026-12-16 贴的图，标了 53mm / 24mm）
  · 画法照 `WCH-LinkE-V`（同一套）：落孔排在 `y=0`（针名写在上方）、中缝排在 `y=+2.54 mm`
    （针名写在下方）、本体朝下伸、USB-A 在最下端

★★ 引脚（编号与旧件 `nanoDLA` **同号** ✓ ⇒ 网表 / `add_nanodla.py` 的落孔都不用改）
  · 落孔排（`y = 0`，**左→右**）：`GND` `CH6` `CH4` `CH2` `CH0` = connector4…0
  · 中缝排（`y = +PITCH`，左→右）：`GND` `CH7` `CH5` `CH3` `CH1` = connector9…5
  ★ **左右顺序 = 用户 2026-12-16 对着实物实测**（丝印面朝自己、USB 朝上 ⇒ 从左到右是
    `GND CH6 CH4 CH2 CH0`；旧件 `nanoDLA` 画的是反的，因为没有「翻面看」这回事 —— 见
    `fritzing-wishlist.md` §2 ✓）。配对（同一列上下两根）不变：CH0↔CH1 … CH6↔CH7、GND↔GND ✓

★ 只做 **breadboard + icon** 两个视图（台面仪器不焊到板上 ✓；`fzp_check` 的
  `TOOL_FAMILIES` 已把 `logic analyzer` 列为例外 ✓）。
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "nanoDLA-V"
FZPZ = "nanoDLA-V.fzpz"

MM = 1000.0 / 25.4          # 1 mm = 39.37 单位（1 单位 = 0.001 in）
PITCH = 100.0               # 2.54 mm
BODY_W_MM, BODY_L_MM = 24.0, 53.0       # 照片实测（含外壳，不含 USB 头）✓
USB_W_MM, USB_L_MM = 12.0, 14.0         # USB-A 公头
R_OUT, R_HOLE = 37.4, 17.7              # 金环 / 内孔（与旧件同口径 ✓）

#  (connector id, 丝印名, 第几列 0..4) —— **左→右**（用户 2026-12-16 实测 ✓）
ROW_LAND = [("connector4", "GND", 0), ("connector3", "CH6", 1), ("connector2", "CH4", 2),
            ("connector1", "CH2", 3), ("connector0", "CH0", 4)]
ROW_CHAN = [("connector9", "GND", 0), ("connector8", "CH7", 1), ("connector7", "CH5", 2),
            ("connector6", "CH3", 3), ("connector5", "CH1", 4)]

PINS = [
    ("connector0", "CH0", "落孔排（最右）CH0 = 通道 0"),
    ("connector1", "CH2", "落孔排 CH2 = 通道 2"),
    ("connector2", "CH4", "落孔排 CH4 = 通道 4"),
    ("connector3", "CH6", "落孔排 CH6 = 通道 6"),
    ("connector4", "GND", "落孔排（最左）GND = 地"),
    ("connector5", "CH1", "中缝排（最右）CH1 = 通道 1"),
    ("connector6", "CH3", "中缝排 CH3 = 通道 3"),
    ("connector7", "CH5", "中缝排 CH5 = 通道 5"),
    ("connector8", "CH7", "中缝排 CH7 = 通道 7"),
    ("connector9", "GND", "中缝排（最左）GND = 地"),
]
BUSES = [("GND", ["connector4", "connector9"])]


def xs():
    return [i * PITCH for i in range(5)]


def board_box():
    """(cx, left, right, top, bottom) —— 外壳（`top` 在针上方 3.8 mm ⇒ 让出丝印位置 ✓）。"""
    cx = 2 * PITCH
    bw, bl = BODY_W_MM * MM, BODY_L_MM * MM
    top = -150.0
    return cx, cx - bw / 2.0, cx + bw / 2.0, top, top + bl


def breadboard_svg():
    cx, left, right, top, bottom = board_box()
    bw, bl = right - left, bottom - top
    usb_w, usb_l = USB_W_MM * MM, USB_L_MM * MM
    # 画布原点从 (0,0) 起算（工具按「元素中心 × 比例」算接线点，负原点会整体偏 ✗）
    OX, OY = -left + 60.0, -top + 60.0
    W, H = bw + 120.0, bl + usb_l + 120.0
    s = '<?xml version="1.0" encoding="utf-8"?>\n'
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="%.3fmm" height="%.3fmm" '
          'viewBox="0 0 %.1f %.1f">\n' % (W / MM, H / MM, W, H))
    s += ' <g id="breadboard" transform="translate(%.1f,%.1f)">\n' % (OX, OY)
    # 半透明外壳
    s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="90" fill="#dfe6ea" '
          'fill-opacity="0.85" stroke="#b9c3c9" stroke-width="8"/>\n' % (left, top, bw, bl))
    # 里面的黑 PCB（★ 从 y=300 起 —— 两排针的丝印都在它**上面**，不能被它盖住 ✗）
    s += ('  <rect x="%.1f" y="300.0" width="%.1f" height="%.1f" rx="16" fill="#141419" '
          'stroke="none"/>\n' % (left + 70, bw - 140, bl - 700))
    # 主控（FX2 大方块 ＋ 1 脚白点）
    s += ('  <rect x="%.1f" y="820.0" width="470" height="470" rx="14" fill="#2b2b33" '
          'stroke="#0a0a0f" stroke-width="6"/>\n' % (cx - 235))
    s += ('  <circle cx="%.1f" cy="850.0" r="10" fill="#f0f0f0" stroke="none"/>\n' % (cx - 205))
    # 丝印件名（竖排 ✓）
    s += ('  <text x="0" y="0" transform="translate(%.1f,540) rotate(90)" '
          'font-family="OCRA" font-size="88" fill="#f0f4f7" text-anchor="middle" '
          'stroke="none">nanoDLA</text>\n' % cx)
    # USB-A 公头（最下端伸出）
    s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="18" fill="#cfd3d8" '
          'stroke="#9aa1a7" stroke-width="8"/>\n'
          % (cx - usb_w / 2, bottom - 70, usb_w, usb_l + 70))
    s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e9e3d2" '
          'stroke="none"/>\n' % (cx - 150, bottom + 20, 300, usb_l - 120))
    # 引脚名（竖排丝印）：落孔排 → 针上方；中缝排 → 针下方
    for (_cid, name, _i), x in zip(ROW_LAND, xs()):
        s += ('  <text x="0" y="0" transform="translate(%.1f,-58) rotate(90)" '
              'font-family="OCRA" font-size="46" fill="#1c1c22" text-anchor="end" '
              'stroke="none">%s</text>\n' % (x, name))
    for (_cid, name, _i), x in zip(ROW_CHAN, xs()):
        s += ('  <text x="0" y="0" transform="translate(%.1f,164) rotate(90)" '
              'font-family="OCRA" font-size="46" fill="#1c1c22" text-anchor="start" '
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
    """icon：竖着的小棒 ＋ 顶上一排 5 个金点 ＋ 底下一个 USB 头（不带字）。"""
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n')
    s += ' <g id="breadboard">\n'
    s += ('  <rect x="7.4" y="1.2" width="17.2" height="25.0" rx="1.8" fill="#dfe6ea" '
          'stroke="#b9c3c9" stroke-width="0.6"/>\n')
    s += '  <rect x="9.0" y="5.2" width="14.0" height="19.0" rx="0.6" fill="#141419"/>\n'
    s += ('  <rect x="13.6" y="26.2" width="4.8" height="4.8" rx="0.5" fill="#cfd3d8" '
          'stroke="#9aa1a7" stroke-width="0.4"/>\n')
    for i in range(5):
        px = 10.2 + i * 2.9
        s += '  <circle cx="%.2f" cy="3.4" r="1.3" fill="#f7bf13" stroke="none"/>\n' % px
        s += '  <circle cx="%.2f" cy="3.4" r="0.62" fill="#1a1a1a" stroke="none"/>\n' % px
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
        ' <label>LA-V</label>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>nanoDLA 8ch Logic Analyzer (USB, vertical insert)</title>\n'
        ' <tags>\n'
        '  <tag>logic analyzer</tag>\n'
        '  <tag>instrument</tag>\n'
        '  <tag>nanoDLA</tag>\n'
        '  <tag>24MHz</tag>\n'
        '  <tag>8ch</tag>\n'
        '  <tag>USB</tag>\n'
        ' </tags>\n'
        ' <properties>\n'
        '  <property name="family">Logic Analyzer</property>\n'
        '  <property name="package">USB dongle 53 x 24 mm, 2x5 2.54mm right-angle header '
        '(vertical insert)</property>\n'
        '  <property name="channels">8</property>\n'
        '  <property name="max sample rate">24 MHz</property>\n'
        '  <property name="threshold">fixed ~1.4V (FX2)</property>\n'
        '  <property name="part number">nanoDLA</property>\n'
        '</properties>\n'
        ' <description>DreamSourceLab nanoDLA, 8-channel USB logic analyzer (24 MHz), drawn in '
        'its BREADBOARD (vertical) position: the stick stands upright, one row of the 2x5 '
        '2.54mm header goes into the holes and the other row (2.54mm away) lands in the '
        'centre channel, where the breadboard has no holes. Row that goes into the holes, '
        'left to right: GND CH6 CH4 CH2 CH0. Row in the channel: GND CH7 CH5 CH3 CH1. '
        'Body size taken from the user photo: 53 x 24 mm (case, USB-A plug not included). '
        'Breadboard-only part (bench instrument, never soldered).</description>\n'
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
