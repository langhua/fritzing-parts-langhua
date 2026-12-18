# -*- coding: utf-8 -*-
"""KF301-5.08-2P —— 5.08 mm 2P 螺钉接线端子（通孔，板端），2 脚。

为什么要有这颗：像素链配电板（`hardware/pixel/power-board.md` §2）的 **5 V 输入端子**
（额定 ≥ 5 A），库里原来没有接线端子。

规格（KF301 系列 5.08 mm，市面通用件）：
  · 脚距 **5.08 mm**（= 2 格面包板网格 ⇒ 2.54 的整数倍 ✓）
  · 本体约 **10.16(长) × 7.6(深) × 11.0(高) mm**（2P = 2 × 5.08 长）
  · 引脚 1.0 × 0.8 mm 方脚，露出约 4 mm

⚠ 待你拿实物卡尺复核的两处（图纸不在手边，按通用 KF301 取值）：
  ① 本体深度 7.6 mm（有 7.5 / 7.62 / 8.0 几种说法）；
  ② 引脚行离「进线口」那条边的距离取 **3.0 mm**（KF301 的引脚在靠后侧）。
  焊盘按 **孔 1.5 mm / 环外径 2.6 mm**（5.08 端子的常规值）。
  要改只动下面的 `BODY_D` / `PIN_INSET` / `DRILL` / `RING_D` 四个常量再重生成 ✓。

视图
  icon       : 俯视图（看得到两颗螺钉）：绿色本体 10.16×7.6 + 2 个螺钉（银色圆 + 一字槽）+ 脚号
  breadboard : 俯视图 + **2 个隐形命中框落在 2.54 mm 网格上**（5.08 = 2 格）⇒ 能插进面包板
  schematic  : 2 脚连接器符号（本体矩形 + 2 条引线 + 脚号在引线上方）
  pcb        : 2 个通孔焊盘（孔 1.5 / 外径 2.6，copper1 里嵌 copper0）+ 本体丝印框 + 1 脚斜撇
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
FZPZ_DIR = os.path.normpath(os.path.join(OUT_DIR, "..", "..", "fzpz"))

PART_ID = "KF301-5.08-2P"
TITLE = "KF301 5.08mm 2P screw terminal block"
LABEL = "J"
PACKAGE = "KF301 5.08mm 2P (THT)"
FAMILY = "Screw terminal block"
TAGS = ("<tag>terminal block</tag><tag>screw terminal</tag><tag>KF301</tag>"
        "<tag>5.08mm</tag><tag>2P</tag><tag>THT</tag>")
DESC = ("KF301 5.08 mm pitch 2-pole screw terminal block (through hole), body "
        "10.16 x 7.6 x 11.0 mm, pin 1.0 x 0.8 mm. 5 V input terminal of the "
        "pixel-chain power distribution board. PCB land: 2 pads, 5.08 mm pitch, "
        "1.5 mm drill / 2.6 mm ring.")

# ---- 几何（mm）----
PITCH = 5.08
BODY_L = 10.16                  # 沿引脚排列方向的长度（2P = 2 × 5.08）
BODY_D = 7.6                    # 深度（进线口 → 背面）
PIN_INSET = 3.0                 # 引脚行离进线口那条边的距离
DRILL = 1.5                     # 钻孔
RING_D = 2.6                    # 焊盘环外径
SCREW_D = 3.4                   # 螺钉头直径（俯视图）
PIN_X = 0.8                     # 引脚截面（1.0 × 0.8）

GREEN, GREEN_EDGE = "#1f7a3a", "#0f3f1f"
GOLD, SILK = "#f7bf13", "#f0f0f0"
U = 39.37                       # 100 单位 = 2.54 mm（面包板坐标系）

SVG_HDR = '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n<!-- %s -->\n' % PART_ID


def pin_x_mm(i):
    """第 i 脚（0/1）的 x（mm，本体中心为 0）。"""
    return (i - (2 - 1) / 2.0) * PITCH


def pin_y_mm():
    """引脚行的 y（mm，本体中心为 0；+y = 往背面）。"""
    return PIN_INSET - BODY_D / 2.0


# ---------------------------------------------------------------------- icon
def _top_view(gid, with_hits=False):
    """俯视图（本体 + 两颗螺钉 + 脚号）；`with_hits` 时加面包板隐形命中框。"""
    hw, hd = BODY_L / 2.0, BODY_D / 2.0
    py = pin_y_mm()
    L = [' <g id="%s">\n' % gid]
    L.append('  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="%s" '
             'stroke-width="0.15"/>\n' % (-hw, -hd, BODY_L, BODY_D, GREEN, GREEN_EDGE))
    # 进线口那侧的凹台（一条浅色带，看得出方向）
    L.append('  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#2a8f47" stroke="none"/>\n'
             % (-hw + 0.6, -hd + 0.6, BODY_L - 1.2, 2.0))
    for i in (0, 1):
        cx = pin_x_mm(i)
        L.append('  <circle cx="%.2f" cy="%.2f" r="%.2f" fill="#c9c9c9" stroke="#8a8a8a" '
                 'stroke-width="0.12"/>\n' % (cx, py, SCREW_D / 2.0))
        L.append('  <rect x="%.2f" y="%.2f" width="%.2f" height="0.45" fill="#6f6f6f" '
                 'stroke="none"/>\n' % (cx - SCREW_D / 2.0 + 0.45, py - 0.225, SCREW_D - 0.9))
        L.append('  <text x="%.2f" y="%.2f" font-size="1.5" fill="#ffffff" text-anchor="middle" '
                 'font-family="DroidSans">%d</text>\n' % (cx, py + SCREW_D / 2.0 + 1.35, i + 1))
    if with_hits:
        for i in (0, 1):
            L.append('  <rect id="connector%dpin" connectorname="%d" x="%.3f" y="%.3f" '
                     'width="1" height="1" fill="none" stroke="none"/>\n'
                     % (i, i + 1, pin_x_mm(i) - 0.5, py - 0.5))
            L.append('  <rect id="connector%dterminal" x="%.3f" y="%.3f" width="1" height="1" '
                     'fill="none" stroke="none"/>\n' % (i, pin_x_mm(i) - 0.5, py - 0.5))
    L.append(' </g>\n')
    return "".join(L)


def icon_svg():
    m = 0.3
    L = [SVG_HDR,
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="%.2f %.2f %.2f %.2f">\n'
         % (BODY_L + 2 * m, BODY_D + 2 * m, -BODY_L / 2 - m, -BODY_D / 2 - m,
            BODY_L + 2 * m, BODY_D + 2 * m)]
    L.append(_top_view("icon"))
    L.append('</svg>\n')
    return "".join(L)


# ----------------------------------------------------------------- breadboard
def breadboard_svg():
    """面包板视图：同一张俯视图，但坐标换算到 `100 单位 = 2.54 mm` 的网格上，
    两个脚心落在 (100, 150) / (300, 150)（5.08 mm = 2 格 ✓）。"""
    k = 100.0 / 2.54                      # 每 mm 多少单位（39.37）
    px = [100.0, 300.0]                   # 脚心 x（网格 ✓）
    cy = 150.0
    W, H = 400.0, 300.0
    hw, hd = BODY_L * k / 2.0, BODY_D * k / 2.0
    py = cy - hd + PIN_INSET * k          # 引脚行：离进线口（上边）PIN_INSET
    L = ['<?xml version="1.0" encoding="utf-8"?>\n',
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="0 0 %.0f %.0f">\n' % (W / 100 * 2.54, H / 100 * 2.54, W, H),
         ' <g id="breadboard">\n']
    L.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" '
             'stroke-width="5"/>\n' % (200 - hw, cy - hd, 2 * hw, 2 * hd, GREEN, GREEN_EDGE))
    L.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#2a8f47" '
             'stroke="none"/>\n' % (200 - hw + 24, cy - hd + 24, 2 * hw - 48, 79))
    for i in (0, 1):
        r = SCREW_D / 2.0 * k
        L.append('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="#c9c9c9" stroke="#8a8a8a" '
                 'stroke-width="4"/>\n' % (px[i], py, r))
        L.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#6f6f6f" '
                 'stroke="none"/>\n' % (px[i] - r + 18, py - 9, 2 * r - 36, 18))
        L.append('  <text x="%.1f" y="%.1f" font-size="60" fill="#ffffff" text-anchor="middle" '
                 'font-family="DroidSans">%d</text>\n' % (px[i], py + r + 53, i + 1))
        L.append('  <rect id="connector%dpin" connectorname="%d" x="%.1f" y="%.1f" '
                 'width="39.4" height="39.4" fill="none" stroke="none"/>\n'
                 % (i, i + 1, px[i] - 19.7, py - 19.7))
        L.append('  <rect id="connector%dterminal" x="%.1f" y="%.1f" width="39.4" height="39.4" '
                 'fill="none" stroke="none"/>\n' % (i, px[i] - 19.7, py - 19.7))
    L.append(' </g>\n</svg>\n')
    return "".join(L)


# ------------------------------------------------------------------ schematic
def schematic_svg():
    """2 脚连接器符号（照本库 PinHeader 的原理图口径：本体矩形 + 引线 + 脚号在上方）。"""
    LEAD = 2.54
    BW = 1.80
    MARGIN = 1.10
    y0, y1 = min(pin_x_mm(0), pin_x_mm(1)) - MARGIN, max(pin_x_mm(0), pin_x_mm(1)) + MARGIN
    H = y1 - y0 + 1.0
    L = ['<?xml version="1.0" encoding="utf-8"?>\n',
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="0.00 %.2f 5.60 %.2f">\n' % (5.60, H, y0 - 0.5, H),
         ' <g id="schematic">\n']
    L.append('  <polyline points="2.27,%.2f 4.07,%.2f 4.07,%.2f 2.27,%.2f 2.27,%.2f" fill="none" '
             'stroke="#000000" stroke-width="0.30" stroke-linejoin="round"/>\n'
             % (y0, y0, y1, y1, y0))
    for i in (0, 1):
        y = pin_x_mm(i)
        L.append('  <line class="pin" id="connector%dpin" connectorname="%d" x1="0" y1="%.2f" '
                 'x2="%.2f" y2="%.2f" stroke="#787878" stroke-width="0.246944" '
                 'stroke-linecap="round"/>\n' % (i, i + 1, y, LEAD, y))
        L.append('  <rect class="terminal" id="connector%dterminal" x="0" y="%.2f" width="0.0001" '
                 'height="0.0001" fill="none" stroke="none"/>\n' % (i, y))
        L.append('  <text x="%.2f" y="%.2f" font-size="1.30" fill="#8C8C8C" text-anchor="middle" '
                 'font-family="DroidSans">%d</text>\n' % (LEAD / 2, y - 0.30, i + 1))
    L.append(' </g>\n</svg>\n')
    return "".join(L)


# ----------------------------------------------------------------------- pcb
def pcb_svg():
    """通孔焊盘 2 个（孔 1.5 / 外径 2.6）+ 本体丝印框 + 1 脚斜撇。"""
    hw, hd = BODY_L / 2.0, BODY_D / 2.0
    py = pin_y_mm()
    limx = hw + 0.6
    limy = max(hd, abs(py)) + RING_D / 2.0 + 0.3
    rmid = (RING_D + DRILL) / 4.0
    rstroke = (RING_D - DRILL) / 2.0
    L = [SVG_HDR,
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="%.2f %.2f %.2f %.2f">\n'
         % (2 * limx, 2 * limy, -limx, -limy, 2 * limx, 2 * limy),
         '  <g id="silkscreen">\n']
    sx0, sy0 = -hw, -hd
    L.append('   <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="none" stroke="#f0f0f0" '
             'stroke-width="0.12"/>\n' % (sx0, sy0, BODY_L, BODY_D))
    L.append('   <line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" stroke="#f0f0f0" '
             'stroke-width="0.12" stroke-linecap="round"/>\n'
             % (sx0 + 0.9, sy0 + 0.3, sx0 + 0.3, sy0 + 0.9))
    L.append('  </g>\n')
    L.append('  <g id="copper1">\n   <g id="copper0">\n')
    for i in (0, 1):
        L.append('    <circle id="connector%dpad" connectorname="%d" cx="%.3f" cy="%.3f" r="%.3f" '
                 'fill="none" stroke="#F7BD13" stroke-width="%.3f"/>\n'
                 % (i, i + 1, pin_x_mm(i), py, rmid, rstroke))
    L.append('   </g>\n  </g>\n</svg>\n')
    return "".join(L)


# ----------------------------------------------------------------------- fzp
def fzp_xml():
    conns = []
    for i in (0, 1):
        conns.append(
            '  <connector id="connector%d" name="%d" type="male">\n'
            '   <description>pin %d (screw terminal)</description>\n'
            '   <views>\n'
            '    <breadboardView><p layer="breadboard" svgId="connector%dpin" terminalId="connector%dterminal"/></breadboardView>\n'
            '    <schematicView><p layer="schematic" svgId="connector%dpin" terminalId="connector%dterminal"/></schematicView>\n'
            '    <pcbView>\n     <p layer="copper0" svgId="connector%dpad"/>\n'
            '     <p layer="copper1" svgId="connector%dpad"/>\n    </pcbView>\n'
            '   </views>\n'
            '  </connector>\n' % (i, i + 1, i + 1, i, i, i, i, i, i))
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
            '  <property name="pitch">5.08mm</property>\n'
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
            '<layer layerId="copper0"/><layer layerId="copper1"/></layers></pcbView>\n'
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
