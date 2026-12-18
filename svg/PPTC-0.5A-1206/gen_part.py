# -*- coding: utf-8 -*-
"""PPTC-0.5A-1206 —— 自恢复保险丝（PPTC / polyfuse），1206 贴片，2 脚。

为什么要有这颗：像素链配电板每路 **0.5 A 限流**（`hardware/pixel/power-board.md`
§2：每路额定 0.25 A ⇒ 取 2× 的 0.5 A 自恢复保险丝），库里原来没有 PPTC。

规格（1206 通用档，`Ihold = 0.5 A`）：
  · 保持电流 Ihold **0.5 A**、动作电流 Itrip **1.0 A**（典型 2× 跳闸）
  · 最大电压 Vmax **6 V 档**（5 V 轨够用；买件时优先挑 12 V 档的同尺寸件）
  · 最大冲击电流 Imax 100 A（1206 通用值）、初始电阻 0.15~0.75 Ω 量级
  · 封装 **1206 / 3216 公制**：本体 3.2 × 1.6 mm
（不同厂家的 1206 0.5 A 件——Littelfuse 1206L050、Bourns MF-NSMF050、国产 SMD1206-050——
封装与焊盘一致，本件按 **1206 通用 land** 画，不绑定某一家的料号。）

焊盘（1206 通用 land，与 KiCad `R_1206_3216Metric` 同口径）：
  焊盘 1.15(x) × 1.80(y) mm，两焊盘中心距 **2.95 mm**（±1.475）
  ⇒ 内缘 ±0.90（在本体 3.2 内 0.7）、外缘 ±2.05（伸出本体 0.45）。

视图
  icon       : 1206 本体顶视图（3.2×1.6 深色本体 + 两端银色电极端 + 顶面 "0.5"）
  breadboard : 绿色转接板（AGENTS §3b）+ 2 个 2.54 mm 排针（100/500，间距 10.16 mm），
               本体 1:1 居中，脚号 1/2 标在焊盘上方
  schematic  : 两端子 + 矩形（电阻式框）+ **斜线 + 尾巴**（PTC/热敏电阻那一套画法）
  pcb        : 2 个 1.15×1.80 焊盘 + 上下两条丝印线（x ±1.35, y ±0.95）
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
FZPZ_DIR = os.path.normpath(os.path.join(OUT_DIR, "..", "..", "fzpz"))

PART_ID = "PPTC-0.5A-1206"
TITLE = "PPTC 0.5A 1206 resettable fuse"
LABEL = "F"
PACKAGE = "1206 [SMD]"
FAMILY = "Resettable fuse (PPTC)"
TAGS = ("<tag>PPTC</tag><tag>polyfuse</tag><tag>resettable fuse</tag>"
        "<tag>PTC</tag><tag>1206</tag><tag>SMD</tag>")
DESC = ("Resettable fuse (PPTC / polyfuse), 1206 (3216 metric, body 3.2 x 1.6 mm), "
        "2 terminals. Hold current 0.5 A, trip current 1.0 A (typ. 2x), Vmax 6 V class. "
        "Used for the 0.5 A per-channel protection of the pixel-chain power "
        "distribution board (0.25 A nominal per channel).")

BODY_W, BODY_H = 3.2, 1.6        # 1206 本体
PAD_W, PAD_H = 1.15, 1.80        # 通用 1206 land
PAD_DX = 1.475                   # 焊盘中心到本体中心（中心距 2.95）

U = 39.37                        # 100 单位 = 2.54 mm（面包板坐标系）

SVG_HDR = '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n<!-- %s -->\n' % PART_ID


# ---------------------------------------------------------------------- icon
def icon_svg():
    """1206 顶视图：两端银色电极端 + 深色本体 + 顶面印字。"""
    x0, x1 = -(PAD_DX + PAD_W / 2), PAD_DX + PAD_W / 2
    hh = BODY_H / 2.0
    L = [SVG_HDR,
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="%.2f %.2f %.2f %.2f">\n'
         % (x1 - x0 + 0.4, PAD_H + 0.2, x0 - 0.2, -PAD_H / 2 - 0.1, x1 - x0 + 0.4, PAD_H + 0.2),
         ' <g id="icon">\n']
    for sx in (-1, 1):
        L.append('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="#c0c0c0" '
                 'stroke="none"/>\n' % (sx * PAD_DX - PAD_W / 2, -PAD_H / 2, PAD_W, PAD_H))
    L.append('  <rect x="%.3f" y="%.3f" width="%.2f" height="%.2f" fill="#3a4a2a" '
             'stroke="none"/>\n' % (-BODY_W / 2, -hh, BODY_W, BODY_H))
    L.append('  <text x="0" y="0.38" font-size="0.95" fill="#d8d8d8" text-anchor="middle" '
             'font-family="DroidSans">0.5</text>\n')
    L.append(' </g>\n</svg>\n')
    return "".join(L)


# ----------------------------------------------------------------- breadboard
def breadboard_svg():
    """绿色 1206 转接板（同 SS34 那份的几何）：两针 2.54mm 网格、本体 1:1 居中。"""
    bw, bh = 600, 400
    INSET = 50
    cx, cy = 300, 200
    pad_r, hole_r = 1.0 * U, 0.485 * U
    xs = (100, 500)
    m = U
    L = ['<?xml version="1.0" encoding="utf-8"?>\n',
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="0 0 %d %d">\n' % (bw / 100 * 2.54, bh / 100 * 2.54, bw, bh),
         ' <g id="breadboard">\n',
         '  <rect x="%d" y="%d" width="%d" height="%d" fill="#00aa44" stroke="#00772f" '
         'stroke-width="5"/>\n' % (INSET, INSET, bw - 2 * INSET, bh - 2 * INSET)]
    L.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#c0c0c0" stroke="none"/>\n'
             % (cx - (PAD_DX + PAD_W / 2) * m, cy - PAD_H / 2 * m,
                (PAD_DX + PAD_W / 2) * 2 * m, PAD_H * m))
    L.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#3a4a2a" stroke="none"/>\n'
             % (cx - BODY_W / 2 * m, cy - BODY_H / 2 * m, BODY_W * m, BODY_H * m))
    for cn, x in enumerate(xs):
        L.append('  <circle id="connector%dpin" connectorname="%d" cx="%d" cy="%d" r="%.1f" '
                 'fill="#d4af37" stroke="#8a6d00" stroke-width="4"/>\n'
                 % (cn, cn + 1, x, cy, pad_r))
        L.append('  <circle cx="%d" cy="%d" r="%.1f" fill="#2b2b2b" stroke="none"/>\n'
                 % (x, cy, hole_r))
        L.append('  <text x="%d" y="%d" font-size="60" fill="#ffffff" text-anchor="middle" '
                 'dominant-baseline="central" font-family="DroidSans">%d</text>\n'
                 % (x, cy - 76, cn + 1))
    L.append(' </g>\n</svg>\n')
    return "".join(L)


# ------------------------------------------------------------------ schematic
def schematic_svg():
    """PTC / 热敏电阻画法：电阻式矩形框 + 一条斜线（带一段水平尾巴）。"""
    WIRE, BH, BW = 230, 55, 70
    VX0, VY0 = -(WIRE + 10), -(BH + 30)
    VW, VH = 2 * (WIRE + 10), 2 * (BH + 30)
    L = ['<?xml version="1.0" encoding="utf-8"?>\n',
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.6fin" height="%.6fin" '
         'viewBox="%d %d %d %d">\n' % (VW / 1000.0, VH / 1000.0, VX0, VY0, VW, VH),
         ' <g id="schematic">\n']
    L.append('  <line class="pin" id="connector0pin" connectorname="1" x1="%d" y1="0" x2="%d" '
             'y2="0" stroke="#787878" stroke-width="5" stroke-linecap="round"/>\n'
             % (-WIRE, -BW))
    L.append('  <rect class="terminal" id="connector0terminal" x="%d" y="0" width="0.0001" '
             'height="0.0001" fill="none" stroke="none"/>\n' % -WIRE)
    L.append('  <line class="pin" id="connector1pin" connectorname="2" x1="%d" y1="0" x2="%d" '
             'y2="0" stroke="#787878" stroke-width="5" stroke-linecap="round"/>\n'
             % (BW, WIRE))
    L.append('  <rect class="terminal" id="connector1terminal" x="%d" y="0" width="0.0001" '
             'height="0.0001" fill="none" stroke="none"/>\n' % WIRE)
    L.append('  <rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="#000000" '
             'stroke-width="5"/>\n' % (-BW, -BH, 2 * BW, 2 * BH))
    # 斜线（带左下角水平尾巴）—— 热敏电阻 / PTC 的那一笔
    L.append('  <path d="M %d %d L %d %d L %d %d" fill="none" stroke="#000000" '
             'stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>\n'
             % (-BW - 30, BH + 5, -BW + 25, BH + 5, BW - 5, -BH - 5))
    L.append('  <text x="%d" y="-28" font-size="35" fill="#8C8C8C" text-anchor="middle" '
             'font-family="DroidSans">1</text>\n' % ((-WIRE - BW) // 2))
    L.append('  <text x="%d" y="-28" font-size="35" fill="#8C8C8C" text-anchor="middle" '
             'font-family="DroidSans">2</text>\n' % ((WIRE + BW) // 2))
    L.append(' </g>\n</svg>\n')
    return "".join(L)


# ----------------------------------------------------------------------- pcb
def pcb_svg():
    """1206 通用 land：2 个 1.15×1.80 焊盘（中心距 2.95）+ 上下两条丝印线。"""
    limx = PAD_DX + PAD_W / 2.0 + 0.35
    limy = PAD_H / 2.0 + 0.35
    L = [SVG_HDR,
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="%.2f %.2f %.2f %.2f">\n'
         % (2 * limx, 2 * limy, -limx, -limy, 2 * limx, 2 * limy),
         '  <g id="silkscreen">\n']
    for sy in (-1, 1):
        y = sy * (BODY_H / 2 + 0.15)
        L.append('   <line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" stroke="#f0f0f0" '
                 'stroke-width="0.12"/>\n' % (-BODY_W / 2 + 0.35, y, BODY_W / 2 - 0.35, y))
    L.append('  </g>\n')
    L.append('  <g id="copper1">\n')
    for cn in (0, 1):
        sx = -1 if cn == 0 else 1
        L.append('   <rect id="connector%dpad" x="%.3f" y="%.3f" width="%.3f" height="%.3f" '
                 'fill="#F7BD13" stroke="none" connectorname="%d"/>\n'
                 % (cn, sx * PAD_DX - PAD_W / 2, -PAD_H / 2, PAD_W, PAD_H, cn + 1))
    L.append('   <g id="copper0"/>\n')
    L.append('  </g>\n</svg>\n')
    return "".join(L)


# ----------------------------------------------------------------------- fzp
def fzp_xml():
    conns = []
    for cn in (0, 1):
        conns.append(
            '  <connector id="connector%d" name="%d" type="male">\n'
            '   <description>terminal %d (PPTC is not polarised)</description>\n'
            '   <views>\n'
            '    <breadboardView><p layer="breadboard" svgId="connector%dpin"/></breadboardView>\n'
            '    <schematicView><p layer="schematic" svgId="connector%dpin" terminalId="connector%dterminal"/></schematicView>\n'
            '    <pcbView><p layer="copper1" svgId="connector%dpad"/></pcbView>\n'
            '   </views>\n'
            '  </connector>\n' % (cn, cn + 1, cn + 1, cn, cn, cn, cn))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<module fritzingVersion="1.0.3" moduleId="%s">\n'
            ' <version>1</version>\n'
            ' <date>2026-12-18</date>\n'
            ' <label>%s</label>\n'
            ' <author>Shi Jinghai</author>\n'
            ' <title>%s</title>\n'
            ' <tags>%s</tags>\n'
            ' <properties>\n'
            '  <property name="family">%s</property>\n'
            '  <property name="package">%s</property>\n'
            '  <property name="pins">2</property>\n'
            '  <property name="hold current">0.5 A</property>\n'
            '  <property name="trip current">1.0 A</property>\n'
            '  <property name="part number">%s</property>\n'
            ' </properties>\n'
            ' <description>%s</description>\n'
            ' <views>\n'
            '  <iconView><layers image="icon/%s_icon.svg"><layer layerId="icon"/></layers></iconView>\n'
            '  <breadboardView><layers image="breadboard/%s_breadboard.svg">'
            '<layer layerId="breadboard"/></layers></breadboardView>\n'
            '  <schematicView><layers image="schematic/%s_schematic.svg">'
            '<layer layerId="schematic"/></layers></schematicView>\n'
            '  <pcbView><layers image="pcb/%s_pcb.svg"><layer layerId="silkscreen"/>'
            '<layer layerId="copper1"/></layers></pcbView>\n'
            ' </views>\n'
            ' <connectors>\n%s</connectors>\n'
            '</module>\n'
            % (PART_ID, LABEL, TITLE, TAGS, FAMILY, PACKAGE, PART_ID, DESC,
               PART_ID, PART_ID, PART_ID, PART_ID, "".join(conns)))


def main():
    files = {
        "svg.icon.%s_icon.svg" % PART_ID: icon_svg(),
        "svg.breadboard.%s_breadboard.svg" % PART_ID: breadboard_svg(),
        "svg.schematic.%s_schematic.svg" % PART_ID: schematic_svg(),
        "svg.pcb.%s_pcb.svg" % PART_ID: pcb_svg(),
        "part.%s.fzp" % PART_ID: fzp_xml(),
    }
    for fn, text in files.items():
        with open(os.path.join(OUT_DIR, fn), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote %-46s %6d bytes" % (fn, len(text.encode("utf-8"))))
    os.makedirs(FZPZ_DIR, exist_ok=True)
    dst = os.path.join(FZPZ_DIR, PART_ID + ".fzpz")
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for fn in sorted(files):
            z.write(os.path.join(OUT_DIR, fn), fn)
    print("wrote %s  (%d bytes)" % (dst, os.path.getsize(dst)))


if __name__ == "__main__":
    main()
