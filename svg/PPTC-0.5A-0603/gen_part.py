# -*- coding: utf-8 -*-
"""PPTC-0.5A-0603 —— 自恢复保险丝（PPTC / polyfuse），**0603 贴片，2 脚**。

为什么要有这颗（2026-12-18 用户定）：
  · 像素链配电板每路 **0.5 A 限流**（`hardware/pixel/power-board.md` §2：每路 0.25 A ⇒ 取 2× 的 0.5 A）。
  · 用户手上买的是 **0603 / 0.5A / 16V** 的贴片 PPTC（200 颗），而且**不用转接板** ——
    用**两根排针**跨着焊这颗 0603 就能插面包板（0805 也一样）✓。
  · Fritzing core 的 `SparkFun-PowerIC-PTC-0603` 画的是"2 脚隔 **3 格**（7.62 mm）的小板子"，
    跟"两根排针 2.54 mm"的实际接法对不上 ✗；自建的 `PPTC-0.5A-1206` 是 1206 的（已删）。
  ⇒ 按**实际接法**画：**两只脚正好 1 格（2.54 mm）**，中间画那颗 0603，上面才是两根针。

规格（0603 / 0.5A 通用档）：
  · 保持电流 Ihold **0.5 A**、动作电流 Itrip **1.0 A**（典型 2× 跳闸）
  · 最大电压 Vmax **16 V**（用户那批货的标注 ✓ —— 5 V 轨用绰绰有余）
  · 封装 **0603 / 1608 公制**：本体 1.6 × 0.8 mm

焊盘（0603 通用 land）：0.90(x) × 0.95(y) mm，两焊盘**中心距 1.60 mm**（±0.80）。

视图
  icon       : 0603 本体顶视图（1.6×0.8 深色本体 + 两端银色电极）
  breadboard : **两根排针（1 格 = 2.54 mm 间距）** + 跨在上面那颗 0603（银引线连到两针）
               ⇒ 插面包板就是并排两格（col n 与 col n+1），脚号 1/2 标在针下面
  schematic  : 两端子 + 矩形框 + **斜线带尾巴**（PTC / 热敏电阻那一套画法）
  pcb        : 2 个 0.90×0.95 焊盘 + 上下两条丝印线
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
FZPZ_DIR = os.path.normpath(os.path.join(OUT_DIR, "..", "..", "fzpz"))

PART_ID = "PPTC-0.5A-0603"
TITLE = "PPTC 0.5A 0603 resettable fuse"
LABEL = "F"
PACKAGE = "0603 [SMD]"
FAMILY = "Resettable fuse (PPTC)"
TAGS = ("<tag>PPTC</tag><tag>polyfuse</tag><tag>resettable fuse</tag>"
        "<tag>PTC</tag><tag>0603</tag><tag>SMD</tag>")
DESC = ("Resettable fuse (PPTC / polyfuse), 0603 (1608 metric, body 1.6 x 0.8 mm), "
        "2 terminals. Hold current 0.5 A, trip current 1.0 A (typ. 2x), Vmax 16 V. "
        "Breadboard view = the real thing: two 2.54 mm pin-header pins 1 grid apart with "
        "the 0603 soldered across them (no adapter board). Used for the 0.5 A per-channel "
        "protection of the pixel-chain power distribution board (0.25 A nominal per channel).")

BODY_W, BODY_H = 1.6, 0.8        # 0603 本体
PAD_W, PAD_H = 0.90, 0.95        # 0603 通用 land
PAD_DX = 0.80                    # 焊盘中心到本体中心（中心距 1.60）

U = 39.37                        # 100 svg 单位 = 2.54 mm

SVG_HDR = '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n<!-- %s -->\n' % PART_ID


# ---------------------------------------------------------------------- icon
def icon_svg():
    """0603 顶视图：两端银色电极 + 深色本体。"""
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
    L.append(' </g>\n</svg>\n')
    return "".join(L)


# ----------------------------------------------------------------- breadboard
def breadboard_svg():
    """两根排针（1 格 = 2.54 mm）+ 跨在上面焊的那颗 0603（**没有转接板** ✓）。"""
    bw, bh = 200, 300
    cy = 200
    xs = (50, 150)               # 100 svg 单位 = 2.54 mm = 1 格 ✓
    L = ['<?xml version="1.0" encoding="utf-8"?>\n',
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="0 0 %d %d">\n' % (bw / 100 * 2.54, bh / 100 * 2.54, bw, bh),
         ' <g id="breadboard">\n']
    # 两根排针的黑色塑座
    for x in xs:
        L.append('  <rect x="%d" y="%d" width="80" height="80" rx="6" ry="6" fill="#1c1c1c" '
                 'stroke="#000000" stroke-width="4"/>\n' % (x - 40, cy - 40))
    # 0603 本体（跨在两针上方）＋ 两端银电极
    cx, ctop = 100, 96
    cw, chh = 63, 31                                         # 1.6 × 0.8 mm
    L.append('  <rect x="%.1f" y="%d" width="%d" height="%d" fill="#3a4a2a" stroke="none"/>\n'
             % (cx - cw / 2, ctop, cw, chh))
    for sx in (-1, 1):
        L.append('  <rect x="%.1f" y="%d" width="9" height="%d" fill="#c0c0c0" '
                 'stroke="none"/>\n'
                 % (cx + sx * (cw / 2) - (9 if sx > 0 else 0), ctop, chh))
    # 两段银引线：芯片两头 → 针
    L.append('  <line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#c0c0c0" stroke-width="7" '
             'stroke-linecap="round"/>\n' % (xs[0], cy - 22, cx - cw // 2 + 4, ctop + chh))
    L.append('  <line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#c0c0c0" stroke-width="7" '
             'stroke-linecap="round"/>\n' % (xs[1], cy - 22, cx + cw // 2 - 4, ctop + chh))
    # 金针 + 脚号
    for cn, x in enumerate(xs):
        L.append('  <circle id="connector%dpin" connectorname="%d" cx="%d" cy="%d" r="26" '
                 'fill="#d4af37" stroke="#8a6d00" stroke-width="3"/>\n'
                 % (cn, cn + 1, x, cy))
        L.append('  <circle cx="%d" cy="%d" r="12" fill="#2b2b2b" stroke="none"/>\n' % (x, cy))
        L.append('  <text x="%d" y="%d" font-size="46" fill="#e8e8e8" text-anchor="middle" '
                 'dominant-baseline="central" font-family="DroidSans">%d</text>\n'
                 % (x, cy + 78, cn + 1))
    L.append(' </g>\n</svg>\n')
    return "".join(L)


# ------------------------------------------------------------------ schematic
def schematic_svg():
    """PTC / 热敏电阻画法：矩形框 + 一条斜线（带一段水平尾巴）。"""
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
    """0603 通用 land：2 个 0.90×0.95 焊盘（中心距 1.60）+ 上下两条丝印线。"""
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
                 'stroke-width="0.10"/>\n' % (-BODY_W / 2 + 0.3, y, BODY_W / 2 - 0.3, y))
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
            '    <schematicView><p layer="schematic" svgId="connector%dpin" '
            'terminalId="connector%dterminal"/></schematicView>\n'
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
            '  <property name="max voltage">16 V</property>\n'
            '  <property name="part number">%s</property>\n'
            ' </properties>\n'
            ' <description>%s</description>\n'
            ' <views>\n'
            '  <iconView><layers image="icon/%s_icon.svg">'
            '<layer layerId="icon"/></layers></iconView>\n'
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
