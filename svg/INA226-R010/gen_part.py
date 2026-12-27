#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""INA226-R100 / INA226-R010 —— 蓝色 INA226 电流/电压监控模块（21.20 × 19.08 mm）。

外形/尺寸出处：
- 论坛帖 <https://forum.fritzing.org/t/ina226-blue-version-0r100ohm/23489>：
  PCB **21.20 × 19.08 mm**；8 针排针间距 **2.54 mm**；
  上方两个安装孔 **Ø3.25 mm**（不接线）；中间两个 IN+/IN- 大孔 **Ø2.77 mm**；
  背面另有 A1/VCC/A0 地址焊盘（本元件只做正面 8 针排针，背面焊盘未引出）。
- 用户 2026-12-27 实物照片：正面 8 针从左侧起为
  `IN+ IN- VBS ALE SCL SDA GND VCC`（8 个都是圆形焊盘；实物确认：**SCL 在上、SDA 在下**，
  旧版按论坛图画成了 SDA/SCL）；上方四孔；中间 2512 分流电阻
  **R100**（0.1 Ω）或 **R010**（0.01 Ω）；INA226 芯片（VSSOP-10，丝印 `BB TI 226`）、
  棕色电容、若干 0402/0603 小阻容。
- 两个规格同板同尺寸，只换分流电阻与属性/丝印：`INA226-R100` / `INA226-R010`。

视图：
- 面包板：写实蓝色 PCB 正视图（板 21.20 × 19.08 mm，四孔 evenodd 挖空透明，分流电阻、芯片、小阻容、8 针孔；中间两大孔是 connector8/9 焊盘，分别与 IN+/IN- 排针同 bus）；
- 原理图：8 脚方框符号（左自上而下 IN+/IN-/VBS/ALE，右自下而上 SCL/SDA/GND/VCC）；
- PCB：8 个 2.54 mm 通孔焊盘 + 中间 2 个 IN+/IN- 大焊盘（铜环）+ 两侧 2 个 nonconn 安装孔 + 板框/丝印框；
- icon：面包板图的缩小版（保留板形、四孔、分流电阻丝印）。

用法：py -3.13 svg\INA226-R100\gen_part.py
      输出本目录 4 个 svg + fzp，及顶层 fzpz\INA226-R100.fzpz。
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "INA226-R010"
VARIANT = "R010"
SHUNT_OHM = "0.01Ω"
SHUNT_LSB = "250µA"
SHUNT_RANGE = "±8.19 A"
SHUNT_TEXT = "R010"
FZPZ = PART_ID + ".fzpz"
TITLE = "INA226 Current/Voltage Monitor (R010, 0.01Ω)"
LABEL = "U"
DATE = "2026-12-27"

SVG_HDR = '<?xml version="1.0" encoding="UTF-8"?>\n'

# 板子尺寸（mm），出处见文件头
BOARD_W = 21.20
BOARD_H = 19.08
BOARD_RX = 0.55
BLUE = "#1b5fa8"
BLUE_DARK = "#11437a"
SILK = "#f2f2f2"
PAD = "#c7cbd0"
PAD_DARK = "#8a8f94"
HOLE_BG = "#e9e9e9"

# 8 针排针（左→右 = 丝印顺序）中心坐标
PINS = [
    ("connector0", "IN+"),
    ("connector1", "IN-"),
    ("connector2", "VBS"),
    ("connector3", "ALE"),
    ("connector4", "SCL"),        # 实物 header pin 5 = SCL
    ("connector5", "SDA"),        # 实物 header pin 6 = SDA
    ("connector6", "GND"),
    ("connector7", "VCC"),
]
PIN_PITCH = 2.54
PIN_X0 = (BOARD_W - 7 * PIN_PITCH) / 2.0       # 1.71 mm
PIN_Y = 16.70

TOP_Y = 2.55
# 顶边四孔：(cx, 孔径半径, 焊盘外半径 / None = 安装孔, 连接器 id, 名称)
TOP_HOLES = (
    (2.98, 1.625, None, None, None),
    (8.06, 1.385, 1.85, "connector8", "IN+"),
    (13.14, 1.385, 1.85, "connector9", "IN-"),
    (18.22, 1.625, None, None, None),
)


def board_path():
    r = BOARD_RX
    d = (
        "M %.3f 0 H %.3f A %.3f %.3f 0 0 1 %.3f %.3f V %.3f A %.3f %.3f 0 0 1 %.3f %.3f "
        "H %.3f A %.3f %.3f 0 0 1 0 %.3f V %.3f A %.3f %.3f 0 0 1 %.3f 0 Z"
        % (r, BOARD_W - r,
           r, r, BOARD_W, r,
           BOARD_H - r,
           r, r, BOARD_W - r, BOARD_H,
           r,
           r, r, BOARD_H - r,
           r,
           r, r, r)
    )
    for hx, rh, _rp, _cid, _nm in TOP_HOLES:
        d += (" M %.3f %.3f A %.3f %.3f 0 1 0 %.3f %.3f A %.3f %.3f 0 1 0 %.3f %.3f Z"
              % (hx - rh, TOP_Y, rh, rh, hx + rh, TOP_Y, rh, rh, hx - rh, TOP_Y))
    return d


def pin_x(i):
    return PIN_X0 + i * PIN_PITCH


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def smd_2term(cx, cy, length, width, orient, body_fill, label=None,
              label_fill="#e8e8e8", font=0.36):
    """Two-terminal SMD part with silver end caps; orient 'h' or 'v'."""
    end = length * 0.22
    body_l = length - 2 * end
    out = []
    if orient == "h":
        x0 = cx - length / 2.0
        y0 = cy - width / 2.0
        out.append('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="%s" stroke="none"/>\n'
                   % (x0, y0, end, width, PAD))
        out.append('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="%s" stroke="none"/>\n'
                   % (x0 + length - end, y0, end, width, PAD))
        out.append('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" rx="0.06" fill="%s" stroke="none"/>\n'
                   % (x0 + end, y0 + 0.04, body_l, width - 0.08, body_fill))
        if label:
            out.append('  <text x="%.3f" y="%.3f" font-family="OCRA" font-size="%.2f" fill="%s" '
                       'text-anchor="middle" stroke="none">%s</text>\n'
                       % (cx, cy + font * 0.35, font, label_fill, esc(label)))
    else:
        x0 = cx - width / 2.0
        y0 = cy - length / 2.0
        out.append('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="%s" stroke="none"/>\n'
                   % (x0, y0, width, end, PAD))
        out.append('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="%s" stroke="none"/>\n'
                   % (x0, y0 + length - end, width, end, PAD))
        out.append('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" rx="0.06" fill="%s" stroke="none"/>\n'
                   % (x0 + 0.04, y0 + end, width - 0.08, body_l, body_fill))
        if label:
            out.append('  <text x="%.3f" y="%.3f" font-family="OCRA" font-size="%.2f" fill="%s" '
                       'text-anchor="middle" stroke="none" transform="rotate(90 %.3f %.3f)">%s</text>\n'
                       % (cx, cy, font, label_fill, cx, cy, esc(label)))
    return "".join(out)


def board_art(include_connectors):
    """正视图艺术（mm 坐标）；include_connectors=True 时给 8 个排针孔 + 2 个 IN+/IN- 大焊盘加 connector id。"""
    L = []
    L.append('  <path d="%s" fill="%s" fill-rule="evenodd" stroke="none"/>\n'
             % (board_path(), BLUE))
    L.append('  <rect x="0" y="0" width="%.3f" height="%.3f" rx="%.2f" fill="none" '
             'stroke="%s" stroke-width="0.14"/>\n'
             % (BOARD_W, BOARD_H, BOARD_RX, BLUE_DARK))
    # 中间两个大孔的外框（白色丝印）
    box_x0, box_x1 = 5.66, 15.54
    box_y0, box_y1 = 0.48, 5.05
    L.append('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="none" '
             'stroke="%s" stroke-width="0.16"/>\n'
             % (box_x0, box_y0, box_x1 - box_x0, box_y1 - box_y0, SILK))
    # 顶部四孔：两侧安装孔 Ø3.25；中间 IN+/IN- 大孔 Ø2.77（银色焊环）
    for hx, r_hole, r_pad, cid, cname in TOP_HOLES:
        if r_pad is not None:
            mid = (r_hole + r_pad) / 2.0
            sid = ' id="%spin" connectorname="%s"' % (cid, cname) if include_connectors else ''
            L.append('  <circle%s cx="%.3f" cy="%.3f" r="%.3f" fill="none" stroke="%s" stroke-width="%.3f"/>\n'
                     % (sid, hx, TOP_Y, mid, PAD, r_pad - r_hole))
            L.append('  <circle cx="%.3f" cy="%.3f" r="%.3f" fill="none" stroke="%s" stroke-width="0.10"/>\n'
                     % (hx, TOP_Y, r_pad, PAD_DARK))
        else:
            L.append('  <circle cx="%.3f" cy="%.3f" r="%.3f" fill="none" stroke="%s" stroke-width="0.10"/>\n'
                     % (hx, TOP_Y, r_hole, PAD_DARK))
    # 中间两个大孔可焊 IN+/IN-（实物丝印在背面，这里补到正面）
    for tx, lbl in ((8.06, "IN+"), (13.14, "IN-")):
        L.append('  <text x="%.3f" y="%.3f" font-family="OCRA" font-size="0.80" fill="%s" '
                 'text-anchor="middle" stroke="none">%s</text>\n'
                 % (tx, 5.82, SILK, esc(lbl)))
    # 2512 分流电阻（R100 / R010）
    scx, scy = BOARD_W / 2.0, 7.62
    sl, sw = 6.80, 3.00
    end = 0.68
    L.append('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" rx="0.10" fill="%s" stroke="%s" stroke-width="0.08"/>\n'
             % (scx - sl / 2, scy - sw / 2, end, sw, PAD, PAD_DARK))
    L.append('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" rx="0.10" fill="%s" stroke="%s" stroke-width="0.08"/>\n'
             % (scx + sl / 2 - end, scy - sw / 2, end, sw, PAD, PAD_DARK))
    L.append('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" rx="0.08" fill="#222222" '
             'stroke="#090909" stroke-width="0.08"/>\n'
             % (scx - sl / 2 + end, scy - sw / 2 + 0.05, sl - 2 * end, sw - 0.10))
    L.append('  <text x="%.3f" y="%.3f" font-family="OCRA" font-size="1.55" fill="#f0f0f0" '
             'text-anchor="middle" stroke="none">%s</text>\n'
             % (scx, scy + 0.55, SHUNT_TEXT))
    # 棕色电容（左上方）
    L.append(smd_2term(4.25, 8.80, 1.65, 0.90, "h", "#7a4b2a"))
    # INA226 芯片（VSSOP-10，3 × 3 mm，旋转 90° 放置）
    ccx, ccy = 4.35, 11.45
    cb = 3.0
    for k in range(5):
        py = ccy - 1.0 + k * 0.5
        for px0 in (ccx - cb / 2 - 0.55, ccx + cb / 2):
            L.append('  <rect x="%.3f" y="%.3f" width="0.55" height="0.20" rx="0.04" fill="%s" stroke="none"/>\n'
                     % (px0, py - 0.10, PAD))
    L.append('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" rx="0.12" fill="#181818" '
             'stroke="#060606" stroke-width="0.08"/>\n'
             % (ccx - cb / 2, ccy - cb / 2, cb, cb))
    L.append('  <text x="%.3f" y="%.3f" font-family="OCRA" font-size="0.48" fill="#d8d8d8" '
             'text-anchor="middle" stroke="none" transform="rotate(-90 %.3f %.3f)">BB TI 226</text>\n'
             % (ccx, ccy + 0.17, ccx, ccy))
    # 右侧一排 3 个竖放 0603 小电阻 + 右边 2 个横放小阻容
    for k, (px, lbl) in enumerate(((9.25, "01C"), (11.20, "10C"), (13.15, "01C"))):
        L.append(smd_2term(px, 11.35, 1.55, 0.72, "v", "#1f1f1f", lbl, font=0.34))
    L.append(smd_2term(16.35, 10.25, 1.55, 0.72, "h", "#1f1f1f", "01C", font=0.34))
    L.append(smd_2term(16.35, 11.65, 1.55, 0.72, "h", "#1f1f1f", "10C", font=0.34))
    # 右侧小测试点/过孔
    L.append('  <circle cx="17.35" cy="5.95" r="0.52" fill="%s" stroke="%s" stroke-width="0.10"/>\n'
             % (PAD, PAD_DARK))
    L.append('  <circle cx="17.35" cy="5.95" r="0.24" fill="%s" stroke="none"/>\n' % SILK)
    # 底部 8 针丝印（竖排，像实物；文字朝上，基线右移半字高以对准焊盘中心）
    for i, (_cid, name) in enumerate(PINS):
        x = pin_x(i)
        L.append('  <text x="%.3f" y="%.3f" font-family="OCRA" font-size="1.35" fill="%s" '
                 'text-anchor="middle" stroke="none" '
                 'transform="rotate(-90 %.3f %.3f)">%s</text>\n'
                 % (x, 14.82, SILK, x, 14.32, esc(name)))
    # 底部 8 针孔：实物 8 个都是圆环+圆孔
    for i, (cid, name) in enumerate(PINS):
        x = pin_x(i)
        L.append('  <circle cx="%.3f" cy="%.3f" r="0.95" fill="%s" stroke="%s" stroke-width="0.12"/>\n'
                 % (x, PIN_Y, PAD, PAD_DARK))
        sid = ' id="%spin" connectorname="%s"' % (cid, name) if include_connectors else ''
        L.append('  <circle%s cx="%.3f" cy="%.3f" r="0.50" fill="%s" stroke="%s" stroke-width="0.10"/>\n'
                 % (sid, x, PIN_Y, HOLE_BG, PAD_DARK))
    return "".join(L)


def gen_breadboard_svg():
    s = SVG_HDR
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="%.3fmm" height="%.3fmm" '
          'viewBox="0 0 %.3f %.3f">\n' % (BOARD_W, BOARD_H, BOARD_W, BOARD_H))
    s += ' <g id="breadboard">\n'
    s += board_art(True)
    s += ' </g>\n</svg>\n'
    return s


def gen_icon_svg():
    s = SVG_HDR
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="%.3fmm" height="%.3fmm" '
          'viewBox="0 0 %.3f %.3f">\n' % (BOARD_W, BOARD_H, BOARD_W, BOARD_H))
    s += ' <g id="icon">\n'
    s += board_art(False)
    s += ' </g>\n</svg>\n'
    return s


def gen_schematic_svg():
    left = PINS[:4]                       # IN+ IN- VBS ALE
    right = list(reversed(PINS[4:]))      # CCW: bottom->top SCL SDA GND VCC -> top->bottom VCC GND SDA SCL
    ys = [2.54, 5.08, 7.62, 10.16]
    L = [SVG_HDR,
         '<svg xmlns="http://www.w3.org/2000/svg" width="33.02mm" height="15.24mm" '
         'viewBox="0 0 33.02 15.24">\n',
         ' <g id="schematic">\n',
         '  <rect x="5.08" y="0.50" width="22.86" height="14.24" fill="#ffffff" '
         'stroke="#000000" stroke-width="0.30"/>\n',
         '  <text x="16.51" y="5.40" font-size="2.00" fill="#000000" text-anchor="middle" '
         'font-family="DroidSans">INA226</text>\n',
         '  <text x="16.51" y="8.10" font-size="1.15" fill="#555555" text-anchor="middle" '
         'font-family="DroidSans">%s %s / I2C 0x40</text>\n' % (VARIANT, SHUNT_OHM)]
    for (cid, name), y in zip(left, ys):
        num = int(cid.replace("connector", "")) + 1
        L.append('  <line class="pin" id="%spin" connectorname="%s" x1="0" y1="%.2f" '
                 'x2="5.08" y2="%.2f" stroke="#787878" stroke-width="0.25" '
                 'stroke-linecap="round"/>\n' % (cid, esc(name), y, y))
        L.append('  <rect id="%sterminal" x="0" y="%.2f" width="0.0001" height="0.0001" '
                 'fill="none" stroke="none"/>\n' % (cid, y))
        L.append('  <text x="2.54" y="%.3f" font-size="1.30" fill="#8C8C8C" '
                 'text-anchor="middle" font-family="DroidSans">%d</text>\n' % (y - 0.28, num))
        L.append('  <text x="5.70" y="%.3f" font-size="1.30" fill="#000000" '
                 'font-family="DroidSans">%s</text>\n' % (y - 0.205, esc(name)))
    for (cid, name), y in zip(right, ys):
        num = int(cid.replace("connector", "")) + 1
        L.append('  <line class="pin" id="%spin" connectorname="%s" x1="33.02" y1="%.2f" '
                 'x2="27.94" y2="%.2f" stroke="#787878" stroke-width="0.25" '
                 'stroke-linecap="round"/>\n' % (cid, esc(name), y, y))
        L.append('  <rect id="%sterminal" x="33.02" y="%.2f" width="0.0001" height="0.0001" '
                 'fill="none" stroke="none"/>\n' % (cid, y))
        L.append('  <text x="30.48" y="%.3f" font-size="1.30" fill="#8C8C8C" '
                 'text-anchor="middle" font-family="DroidSans">%d</text>\n' % (y - 0.28, num))
        L.append('  <text x="27.32" y="%.3f" font-size="1.30" fill="#000000" '
                 'text-anchor="end" font-family="DroidSans">%s</text>\n' % (y - 0.205, esc(name)))
    L += [' </g>\n</svg>\n']
    return "".join(L)


def gen_pcb_svg():
    L = [SVG_HDR,
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="0 0 %.2f %.2f">\n' % (BOARD_W, BOARD_H, BOARD_W, BOARD_H),
         ' <g id="silkscreen">\n',
         '  <rect x="0.06" y="0.06" width="%.2f" height="%.2f" rx="0.55" fill="none" '
         'stroke="#f0f0f0" stroke-width="0.12"/>\n' % (BOARD_W - 0.12, BOARD_H - 0.12),
         '  <rect x="5.66" y="0.48" width="9.88" height="4.57" fill="none" '
         'stroke="#f0f0f0" stroke-width="0.12"/>\n',
         ' </g>\n',
         ' <g id="copper1">\n  <g id="copper0">\n']
    for i, (cid, _name) in enumerate(PINS):
        x = pin_x(i)
        L.append('   <circle id="%spad" connectorname="%s" cx="%.3f" cy="%.3f" r="0.86" '
                 'fill="none" stroke="#f7bf13" stroke-width="0.50"/>\n'
                 % (cid, _name, x, PIN_Y))
    nonconn = 0
    for hx, r_hole, r_pad, cid, cname in TOP_HOLES:
        if r_pad is not None:
            L.append('   <circle id="%spad" connectorname="%s" cx="%.3f" cy="%.3f" r="%.3f" '
                     'fill="none" stroke="#f7bf13" stroke-width="%.3f"/>\n'
                     % (cid, cname, hx, TOP_Y, (r_hole + r_pad) / 2.0, r_pad - r_hole))
        else:
            L.append('   <circle id="nonconn%d" cx="%.3f" cy="%.3f" r="%.3f" '
                     'fill="#000000" stroke="#000000" stroke-width="0"/>\n'
                     % (nonconn, hx, TOP_Y, r_hole))
            nonconn += 1
    L += ['  </g>\n </g>\n</svg>\n']
    return "".join(L)


def gen_fzp():
    conns = []
    descs = {
        "connector0": "IN+ (header pin 1 / leftmost)",
        "connector1": "IN- (header pin 2)",
        "connector2": "VBS (header pin 3, bus-voltage sense)",
        "connector3": "ALE (header pin 4, alert output)",
        "connector4": "SCL (header pin 5, I2C clock)",
        "connector5": "SDA (header pin 6, I2C data)",
        "connector6": "GND (header pin 7)",
        "connector7": "VCC (header pin 8 / rightmost, 3.3-5 V)",
    }
    for i, (cid, name) in enumerate(PINS):
        conns.append(
            '  <connector id="%s" name="%s" type="male">\n'
            '   <description>%s</description>\n'
            '   <views>\n'
            '    <breadboardView><p layer="breadboard" svgId="%spin"/></breadboardView>\n'
            '    <schematicView><p layer="schematic" svgId="%spin" terminalId="%sterminal"/></schematicView>\n'
            '    <pcbView><p layer="copper0" svgId="%spad"/><p layer="copper1" svgId="%spad"/></pcbView>\n'
            '   </views>\n'
            '  </connector>\n'
            % (cid, name, descs[cid], cid, cid, cid, cid, cid))
    for cid, name, desc in (
        ("connector8", "IN+", "IN+ big solder pad (middle Ø2.77 mm hole) - same bus as header IN+"),
        ("connector9", "IN-", "IN- big solder pad (middle Ø2.77 mm hole) - same bus as header IN-"),
    ):
        conns.append(
            '  <connector id="%s" name="%s" type="male">\n'
            '   <description>%s</description>\n'
            '   <views>\n'
            '    <breadboardView><p layer="breadboard" svgId="%spin"/></breadboardView>\n'
            '    <pcbView><p layer="copper0" svgId="%spad"/><p layer="copper1" svgId="%spad"/></pcbView>\n'
            '   </views>\n'
            '  </connector>\n'
            % (cid, name, desc, cid, cid, cid))
    description = (
        "Blue INA226 current/voltage monitor module, %s version (shunt %s, %s, %s full-scale). "
        "Real board: 21.20 x 19.08 mm; 8-pin 2.54 mm header along bottom edge in order "
        "IN+ IN- VBS ALE SCL SDA GND VCC; four top holes: two outer Ø3.25 mm "
        "mounting holes and two middle Ø2.77 mm IN+/IN- solder pads (bused to header IN+/IN-); "
        "2512 shunt marked %s; INA226 VSSOP-10 and small passives. VCC 3.3-5 V, I2C address 0x40 "
        "(back-side A0/A1/VCC pads are not brought out as connectors). PCB view has the 8-pin "
        "through-hole header plus two large plated IN+/IN- pads and two non-plated mounting holes. "
        "Dimensions from Fritzing forum INA226 blue-version thread."
        % (VARIANT, SHUNT_OHM, SHUNT_LSB, SHUNT_RANGE, SHUNT_TEXT)
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="1.0.3" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <date>%s</date>\n'
        ' <label>%s</label>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>%s</title>\n'
        ' <tags>\n'
        '  <tag>INA226</tag><tag>current sensor</tag><tag>voltage monitor</tag>'
        '<tag>power monitor</tag>\n'
        '  <tag>I2C</tag><tag>module</tag><tag>breakout</tag><tag>36V</tag>\n'
        '  <tag>%s</tag><tag>%s</tag><tag>blue module</tag><tag>2.54mm</tag>\n'
        ' </tags>\n'
        ' <properties>\n'
        '  <property name="family">current sensor</property>\n'
        '  <property name="package">21.20 x 19.08 mm blue module, 8-pin 2.54 mm header</property>\n'
        '  <property name="part number">%s</property>\n'
        '  <property name="variant">%s</property>\n'
        '  <property name="shunt">%s (%s)</property>\n'
        '  <property name="current LSB">%s</property>\n'
        '  <property name="shunt full scale">%s</property>\n'
        '  <property name="bus voltage">0-36 V</property>\n'
        '  <property name="interface">I2C, address 0x40</property>\n'
        '  <property name="supply">3.3-5 V</property>\n'
        '  <property name="Pins">8</property>\n'
        '  <property name="Pin Spacing">2.54mm (0.1in)</property>\n'
        ' </properties>\n'
        ' <description>%s</description>\n'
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
        '    <layer layerId="copper0"/>\n'
        '   </layers>\n'
        '  </pcbView>\n'
        ' </views>\n'
        ' <buses>\n'
        '  <bus id="IN+">\n'
        '   <nodeMember connectorId="connector0"/>\n'
        '   <nodeMember connectorId="connector8"/>\n'
        '  </bus>\n'
        '  <bus id="IN-">\n'
        '   <nodeMember connectorId="connector1"/>\n'
        '   <nodeMember connectorId="connector9"/>\n'
        '  </bus>\n'
        ' </buses>\n'
        ' <connectors>\n'
        '%s'
        ' </connectors>\n'
        '</module>\n'
        % (PART_ID, DATE, LABEL, TITLE, VARIANT, SHUNT_TEXT, PART_ID, VARIANT,
           SHUNT_OHM, SHUNT_TEXT, SHUNT_LSB, SHUNT_RANGE, esc(description),
           PART_ID, PART_ID, PART_ID, PART_ID, "".join(conns))
    )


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
