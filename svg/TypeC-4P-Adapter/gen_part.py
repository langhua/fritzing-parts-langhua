#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""gen_part.py —— Fritzing 自定义元件 **TypeC-4P-Adapter**（USB Type-C 母座 4P 转 2.54 排针 转接板）。

★ 为什么要有它（2026-12-25 用户 ✓，`AuroraTessellation-NFC/hardware/pixel/README.md` §9j）：
  1010 灯珠电流测试台架要把 **5 V 从 USB 供进去**（烧完拔掉 WCH-LinkE 还能继续供电 ✓）
  ⇒ 买的就是这块 **「TYPE-C 母座大电流转 2.54 插针 4P」**（YVZD 原正达，用户 2026-12-25 商品页图 ✓）。
  以前台架图上拿 `PinHeader-1x4` 凑合 —— 现在照实物做一颗真正的库件 ✓。

★ 出处（**用户 2026-12-25 商品页截图**，全部数字可指回去 ✓）：
    板子尺寸 **13.6 × 11.7 mm**（孔距 **2.54 mm**、孔径 **1.0 mm**、板厚 1.6 mm，FR-4 绿板）；
    板上已焊 **Type-C 母座**（16P 全贴 / 大电流型），另一条长边是 **4 个 2.54 mm 过孔**（**不配排针** ——
    自己焊 1×4 排针才插得进面包板）；
    丝印（沿 4 个孔，**左→右**）：`VCC  D-  D+  GND`
    ⇒ 连接器：`connector0=VCC`（= VBUS/5 V）、`connector1=D-`、`connector2=D+`、`connector3=GND`
    ⚠ `D-`/`D+` 只是引出脚，这条板子**不跑数据**（只供 5 V）；真正的 USB-C 数据座是 `TypeC16Pin` ✓

★ 画法口径（同 `ada2p.py` / `ada7510.py`：单位 = 0.001 in，板面俯视）：
  · **孔（连接点）= 4 个金色过孔环**，环心在 `y = PAD_Y`、`x` 相隔 **100 单位 = 0.1 in = 2.54 mm** ✓
    （面包板孔距 2.54 mm ⇒ 4 根针正好落进 4 个相邻孔 ✓）
  · 孔排在**板子的上沿**（离上沿 2 mm）⇒ 插进面包板时**板身朝孔排的下方伸**：

      ══ 4 个金环（VCC D- D+ GND）在这里，离上沿 2 mm
         ┌───────────────────────────┐
         │      USB Type-C 母座       │   ← 金属壳（丝印面：用户照片里那一坨银色）
         └───────────────────────────┘     插头从**下沿**插

    ⇒ 落在面包板上：**孔排那一行上面**的空孔还能插线 ✓（板身盖的是下面几行）
  · icon = 同一张图的缩小版（同 `ada7510` / `ada2p` 口径）

用法：`py -3.13 svg\TypeC-4P-Adapter\gen_part.py`
      ⇒ 写 `svg\TypeC-4P-Adapter\` 下 4 个 svg + fzp ＋ `fzpz\TypeC-4P-Adapter.fzpz`
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "TypeC-4P-Adapter"
FZPZ = PART_ID + ".fzpz"

MM = 1000.0 / 25.4          # 1 mm = 39.37 单位（1 单位 = 0.001 in）
PITCH = 100.0               # 2.54 mm
BOARD_W = 13.6 * MM         # 535.43
BOARD_H = 11.7 * MM         # 460.63
PAD_Y = 80.0                # 孔排离上沿 2.0 mm
R_OUT, R_HOLE = 42.0, 21.0  # 金环 / 内孔（孔 Ø1.0 mm ⇒ r≈19.7，取 21 画得清楚）

# （connector id, 丝印名, 第几个孔 0..3）—— 左→右 = 丝印顺序 ✓
PADS = [("connector0", "VCC", 0), ("connector1", "D-", 1),
        ("connector2", "D+", 2), ("connector3", "GND", 3)]

PINS = [
    ("connector0", "VCC", "VBUS / 5 V（丝印 VCC，最左）"),
    ("connector1", "D-", "USB D-（只引出，不跑数据）"),
    ("connector2", "D+", "USB D+（只引出，不跑数据）"),
    ("connector3", "GND", "GND（丝印 GND，最右）"),
]


def pad_x(i):
    return BOARD_W / 2.0 + (i - 1.5) * PITCH


# ───────────────────────── 面包板视图 ─────────────────────────
def breadboard_svg():
    s = '<?xml version="1.0" encoding="utf-8"?>\n'
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="%.3fmm" height="%.3fmm" '
          'viewBox="0 0 %.4f %.4f">\n' % (BOARD_W / MM, BOARD_H / MM, BOARD_W, BOARD_H))
    s += ' <g id="breadboard">\n'
    s += ('  <rect x="0" y="0" width="%.4f" height="%.4f" fill="#00aa44" '
          'stroke="#00772f" stroke-width="6"/>\n' % (BOARD_W, BOARD_H))
    # 丝印名（孔的上方）
    for cid, name, i in PADS:
        s += ('  <text x="%.1f" y="32" font-family="OCRA" font-size="30" fill="#ffffff" '
              'text-anchor="middle" stroke="none">%s</text>\n' % (pad_x(i), name))
    # Type-C 母座金属壳（板身下方那一坨，插头从下沿插）
    s += ('  <rect x="45" y="165" width="445" height="270" rx="30" fill="#c8ccd0" '
          'stroke="#9aa0a6" stroke-width="6"/>\n')
    s += ('  <rect x="175" y="330" width="185" height="76" rx="38" fill="#6f7479" '
          'stroke="#5a5e62" stroke-width="5"/>\n')
    s += ('  <text x="%.1f" y="255" font-family="OCRA" font-size="40" fill="#5f6468" '
          'text-anchor="middle" stroke="none">Type-C</text>\n' % (BOARD_W / 2.0))
    # 4 个过孔：金环 ＋ 内孔（连接点圆心 = 金环圆心 ✓）
    for cid, name, i in PADS:
        s += ('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f7bf13" stroke="#b98900" '
              'stroke-width="4"/>\n' % (pad_x(i), PAD_Y, R_OUT))
        s += ('  <circle id="%spin" connectorname="%s" cx="%.1f" cy="%.1f" r="%.1f" '
              'fill="#1a1a1a" stroke="none"/>\n' % (cid, name, pad_x(i), PAD_Y, R_HOLE))
    s += ' </g>\n</svg>\n'
    return s


# ───────────────────────── icon ─────────────────────────
def icon_svg():
    """icon：同面包板图的缩小版（同 `ada7510` / `ada2p` 口径，不带连接器 id）。"""
    kx, ky = 28.0 / BOARD_W, 24.0 / BOARD_H
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n')
    s += ' <g id="breadboard">\n'
    s += ('  <rect x="2" y="3" width="28" height="24" rx="1.2" fill="#00aa44" '
          'stroke="#00772f" stroke-width="0.7"/>\n')
    s += ('  <rect x="4.4" y="%.2f" width="23.2" height="%.2f" rx="1.4" fill="#c8ccd0" '
          'stroke="#9aa0a6" stroke-width="0.4"/>\n' % (3 + 165 * ky, 270 * ky))
    s += ('  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="1.8" fill="#6f7479" '
          'stroke="none"/>\n' % (2 + 175 * kx, 3 + 330 * ky, 185 * kx, 76 * ky))
    for cid, name, i in PADS:
        s += ('  <circle cx="%.2f" cy="%.2f" r="1.6" fill="#f7bf13" stroke="none"/>\n'
              % (2 + pad_x(i) * kx, 3 + PAD_Y * ky))
    s += ' </g>\n</svg>\n'
    return s


# ───────────────────────── 原理图符号（4 针矩形符号，脚在左）─────────────────────────
PIN_Y = [0.0, 2.54, 5.08, 7.62]          # 左：上→下 = 1..4（逆时针规则 ✓ 同 PinHeader-1x4）
BOX_X0, BOX_X1 = 2.54, 8.94
BOX_Y0, BOX_Y1 = -1.10, 8.72
_BOX = ('  <polyline points="%.2f,%.2f %.2f,%.2f %.2f,%.2f %.2f,%.2f %.2f,%.2f" '
        'fill="none" stroke="#000000" stroke-width="0.30" stroke-linejoin="round"/>\n'
        % (BOX_X0, BOX_Y0, BOX_X1, BOX_Y0, BOX_X1, BOX_Y1, BOX_X0, BOX_Y1, BOX_X0, BOX_Y0))


def schematic_svg():
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="9.60mm" height="10.82mm" '
         'viewBox="0.00 -1.60 9.60 10.82">\n')
    s += ' <g id="schematic">\n'
    s += _BOX
    for k, (cid, name, _i) in enumerate(PADS):
        y = PIN_Y[k]
        s += ('  <line class="pin" id="%spin" connectorname="%s" x1="0" y1="%.2f" '
              'x2="%.2f" y2="%.2f" stroke="#787878" stroke-width="0.25" '
              'stroke-linecap="round" stroke-linejoin="round"/>\n'
              % (cid, name, y, BOX_X0, y))
        s += ('  <rect id="%sterminal" x="0" y="%.4f" width="0.0001" height="0.0001" '
              'stroke="none" fill="none"/>\n' % (cid, y))
        s += ('  <text x="1.27" y="%.2f" font-size="1.30" fill="#8C8C8C" '
              'text-anchor="middle" font-family="DroidSans">%d</text>\n'
              % (y - 0.28, k + 1))
        s += ('  <text x="%.2f" y="%.2f" font-size="1.30" fill="#8C8C8C" '
              'text-anchor="start" font-family="DroidSans">%s</text>\n'
              % (BOX_X0 + 0.26, y + 0.33, name))
    s += ' </g>\n</svg>\n'
    return s


# ───────────────────────── PCB 视图（4 个 2.0 mm 过孔焊盘 / 1.0 mm 孔）─────────────────────────
PCB_PAD_X = [(13.6 - 3 * 2.54) / 2.0 + i * 2.54 for i in range(4)]   # 2.99 / 5.53 / 8.07 / 10.61
PCB_PAD_Y = 2.0


def pcb_svg():
    s = '<?xml version="1.0" encoding="UTF-8"?>\n'
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="13.60mm" height="11.70mm" '
          'viewBox="0 0 13.6 11.7">\n')
    s += ' <g id="copper1">\n  <g id="copper0">\n'
    for k, (cid, _name, _i) in enumerate(PADS):
        s += ('   <circle id="%spad" connectorname="%s" cx="%.2f" cy="%.2f" r="0.74" '
              'fill="none" stroke="#f7bf13" stroke-width="0.51"/>\n'
              % (cid, _name, PCB_PAD_X[k], PCB_PAD_Y))
    s += '  </g>\n </g>\n'
    s += ' <g id="silkscreen">\n'
    s += ('  <rect x="0.06" y="0.06" width="13.48" height="11.58" fill="none" '
          'stroke="#f0f0f0" stroke-width="0.12"/>\n')
    # 母座外形框（11.3 × 6.9 mm，靠下沿）
    s += ('  <rect x="1.15" y="4.19" width="11.30" height="6.86" fill="none" '
          'stroke="#f0f0f0" stroke-width="0.12"/>\n')
    s += ' </g>\n</svg>\n'
    return s


# ───────────────────────── fzp ─────────────────────────
def fzp_xml():
    conns = []
    for k, (cid, name, _i) in enumerate(PADS):
        conns.append(
            '  <connector id="%s" name="%s" type="male">\n'
            '   <description>%s (pad %d of 4, 2.54 mm pitch)</description>\n'
            '   <views>\n'
            '    <breadboardView>\n'
            '     <p layer="breadboard" svgId="%spin"/>\n'
            '    </breadboardView>\n'
            '    <schematicView>\n'
            '     <p layer="schematic" svgId="%spin" terminalId="%sterminal"/>\n'
            '    </schematicView>\n'
            '    <pcbView>\n'
            '     <p layer="copper0" svgId="%spad"/>\n'
            '     <p layer="copper1" svgId="%spad"/>\n'
            '    </pcbView>\n'
            '   </views>\n'
            '  </connector>\n'
            % (cid, name, PINS[k][2], k + 1, cid, cid, cid, cid, cid))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="1.0.3" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <date>2026-12-25</date>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>USB Type-C 4-pin breakout (VCC D- D+ GND, 2.54 mm)</title>\n'
        ' <label>J</label>\n'
        ' <tags>\n'
        '  <tag>USB</tag>\n'
        '  <tag>USB Type-C</tag>\n'
        '  <tag>breakout</tag>\n'
        '  <tag>adapter</tag>\n'
        '  <tag>5V</tag>\n'
        '  <tag>power</tag>\n'
        '  <tag>2.54mm</tag>\n'
        ' </tags>\n'
        ' <properties>\n'
        '  <property name="family">usb connector</property>\n'
        '  <property name="package">13.6 x 11.7 mm breakout, USB Type-C receptacle + '
        '4 x 2.54 mm holes</property>\n'
        '  <property name="part number">%s</property>\n'
        '  <property name="silk">VCC D- D+ GND</property>\n'
        '  <property name="Pins">4</property>\n'
        '  <property name="Pin Spacing">2.54mm (0.1in)</property>\n'
        '  <property name="hole size">1.0mm</property>\n'
        ' </properties>\n'
        ' <description>USB Type-C female receptacle breakout: 13.6 x 11.7 mm green PCB with a '
        'soldered Type-C 16-pin socket and 4 holes (2.54 mm pitch, 1.0 mm hole) along the '
        'other long edge for a 1x4 pin header (header NOT included - solder your own). '
        'Silkscreen order left to right: VCC, D-, D+, GND -> connector0=VCC (VBUS/5 V), '
        'connector1=D-, connector2=D+, connector3=GND. Power only in the usual bench use: '
        'D-/D+ are just broken out, the board does not carry USB data (use TypeC16Pin for '
        'that). The 4 holes sit 2.0 mm from the top edge of the drawing, so when plugged '
        'into a breadboard the board body extends BELOW the pin row and the free holes '
        'above it stay usable for jumpers.</description>\n'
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
        '    <layer layerId="copper0"/>\n'
        '    <layer layerId="copper1"/>\n'
        '    <layer layerId="silkscreen"/>\n'
        '   </layers>\n'
        '  </pcbView>\n'
        ' </views>\n'
        ' <connectors>\n'
        '%s'
        ' </connectors>\n'
        '</module>\n'
        % (PART_ID, PART_ID, PART_ID, PART_ID, PART_ID, PART_ID, "".join(conns)))


def main():
    files = {
        "svg.breadboard.%s_breadboard.svg" % PART_ID: breadboard_svg(),
        "svg.icon.%s_icon.svg" % PART_ID: icon_svg(),
        "svg.schematic.%s_schematic.svg" % PART_ID: schematic_svg(),
        "svg.pcb.%s_pcb.svg" % PART_ID: pcb_svg(),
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
