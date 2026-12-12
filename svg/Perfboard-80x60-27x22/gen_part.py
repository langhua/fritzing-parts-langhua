# -*- coding: utf-8 -*-
"""Perfboard 80x60 mm（27 列 x 22 行，双层）—— 用户实物的 Fritzing 元件。

只做**面包板视图**（用户 2026-12-12 定：634 个连接器，只有面包板视图）。
件级 `<views>` 仍写四条（Fritzing 结构正常），但**每个孔只声明 breadboardView**
—— 这是本仓 `tools/breadboard_only_views.py` 定的写法（面包板不是"板上的元件"）。

实物规格（用户给 + 照片实测 2026-12-12）：
  外形        80 mm（宽）x 60 mm（高），深蓝色
  孔阵        27 列 x 22 行，孔距 2.54 mm，整体居中
              27 列 -> 底边数字 1..27；22 行 -> 左侧字母 A..V
  孔垫        圆环 外径 2.0 mm / 孔 1.0 mm（金色）
  短边焊盘    左右两条短边各 20 个**圆角矩形**焊盘（金色、**无孔**）：
              沿边方向 ~2.0 mm、朝板内 ~3.0 mm、圆角 ~0.5 mm，间距 2.54 mm
              ★ 沿边方向必须 < 2.54 mm，否则相邻焊盘会连成一整条（第一版就踩了）
              双层板：反面同位置也有一份，但**正反面不通**（用户万用表实测）
              —— 面包板视图是俯视，反面不画、也不增加连接器
  安装孔      4 个角，直径 1.8 mm，孔壁距板边 1.2 mm，无铜环（用户实测）
  丝印        底边 1..27；左侧 A..V（数字与字母都逆时针转 90°，居中对齐列/行轴线）；顶边 "60*80mm"
  连接器      594（孔阵）+ 20（左）+ 20（右）= **634**，全 female（是插座，不该被插）

单位：内部 100 单位 = 2.54 mm（1 单位 = 1 mil），所以孔距是整数 100；
外形取整数 3150 x 2362 单位 = 80.01 x 59.99 mm（比实际大 0.01 mm，肉眼无差）。
"""
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
FZPZ_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "fzpz"))

PART_ID = "Perfboard-80x60-27x22"

# ── 几何（单位 = 1/1000 in；100 单位 = 2.54 mm）─────────────────────────────
W, H = 3150, 2362            # 80.01 x 59.99 mm
PITCH = 100                  # 2.54 mm
COLS, ROWS = 27, 22          # 数字 1..27、字母 A..V
GX0 = (W - (COLS - 1) * PITCH) // 2      # 275
GY0 = (H - (ROWS - 1) * PITCH) // 2      # 131
RING_R = 39                  # 铜环外半径 (0.99 mm)
HOLE_R = 20                  # 孔半径 (0.51 mm)

PAD_W, PAD_H = 118, 78       # 圆角矩形：朝板内 3.0 mm（水平）、沿短边方向 2.0 mm（竖直）
PAD_R = 20                   # 圆角半径 0.51 mm（照片上是圆角矩形，不是胶囊）
PAD_X_L, PAD_X_R = 70, W - 70
PADS = 20
PAD_Y0 = (H - (PADS - 1) * PITCH) // 2   # 231

MOUNT_R = 35                 # 安装孔半径 (0.89 mm -> 直径 1.78 mm)
MOUNT_EDGE = 47              # 孔壁到板边 1.19 mm（用户实测 1.2 mm）
MOUNT_XY = MOUNT_R + MOUNT_EDGE   # 孔心到板边 82 单位 = 2.08 mm

CAP_H = 30                   # font-size 42 的大写字高（≈0.72 em），丝印居中要用

# ── 颜色（按照片取）────────────────────────────────────────────────────────
C_BOARD = "#16385c"
C_COPPER = "#c9a063"
C_HOLE = "#0b1a2a"
C_SILK = "#aebccb"

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _header(w_units, h_units, gid):
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" version="1.1"\n'
        '   width="3.15in" height="2.362in"\n'
        '   viewBox="0 0 {w} {h}">\n'
        '  <g id="{gid}">\n'
    ).format(w=w_units, h=h_units, gid=gid)


def _board_path():
    """板子轮廓 + 598 个真通孔（even-odd 挖空）
    ★ 用户 2026-12-13：孔要是**通的** —— 拖到导线上时能从孔里看见下面的线。
    ⇒ 用 even-odd 的 path 挖洞（Qt/W3C 都只靠 path + fill-rule，最稳），
      铜环另画成描边圆（见 _pins()），孔心自然透空 ✓"""
    d = "M0 0H%dV%dH0Z" % (W, H)
    holes = [(GX0 + c * PITCH, GY0 + r * PITCH, HOLE_R)
             for c in range(COLS) for r in range(ROWS)]
    holes += [(x, y, MOUNT_R) for x in (MOUNT_XY, W - MOUNT_XY)
              for y in (MOUNT_XY, H - MOUNT_XY)]
    for cx, cy, r in holes:
        d += "M%d %da%d %d 0 1 0 %d 0a%d %d 0 1 0 %d 0Z" % (
            cx - r, cy, r, r, 2 * r, r, r, -2 * r)
    return d


def _body():
    """板（带通孔）"""
    return ('    <path id="board" d="%s" fill="%s" fill-rule="evenodd" '
            'stroke="none"/>\n' % (_board_path(), C_BOARD))


def _pads():
    """左右短边各 20 个圆角矩形焊盘：railL1..20 / railR1..20（编号从板顶往下）"""
    s = []
    for i in range(PADS):
        y = PAD_Y0 + i * PITCH
        for x, tag in ((PAD_X_L, "railL"), (PAD_X_R, "railR")):
            s.append('    <g id="%s%d"><rect x="%d" y="%d" width="%d" height="%d" rx="%d" '
                     'fill="%s"/></g>\n'
                     % (tag, i + 1, x - PAD_W // 2, y - PAD_H // 2,
                        PAD_W, PAD_H, PAD_R, C_COPPER))
    return "".join(s)


def _pins():
    """594 个孔：pin<列号><行字母>
    列 1..27 左->右；行 **A 在左下、V 在左上**（用户 2026-12-13 定 ✓）
    铜环画成**描边圆**（外 39 / 内 20），孔心不填色 ⇒ 能看见下面的导线 ✓"""
    s = []
    r_mid = (RING_R + HOLE_R) // 2          # 29
    sw = RING_R - HOLE_R                    # 19
    for c in range(COLS):
        x = GX0 + c * PITCH
        for r in range(ROWS):
            y = GY0 + (ROWS - 1 - r) * PITCH        # r = 0 (A) 在最下面
            s.append('    <g id="pin%d%s">'
                     '<circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" '
                     'stroke-width="%d"/></g>\n'
                     % (c + 1, LETTERS[r], x, y, r_mid, C_COPPER, sw))
    return "".join(s)


def _silk():
    s = ['    <g id="silkscreen" font-family="DroidSans" font-size="42" '
         'fill="%s" text-anchor="middle">\n' % C_SILK]
    # 底边数字：逆时针转 90°（和实物一致）；字心对齐列轴线、纵向居中于底带
    #   rotate(-90) 后字身朝基线左侧长 ⇒ 基线下移半个字高，字心才落在列线上
    num_y = (GY0 + (ROWS - 1) * PITCH + RING_R + H) // 2      # 底带（末行铜环→板边）中线
    for c in range(COLS):
        x = GX0 + c * PITCH + CAP_H // 2
        s.append('      <text x="%d" y="%d" transform="rotate(-90 %d %d)">%d</text>\n'
                 % (x, num_y, x, num_y, c + 1))
    # 左侧字母 A..V（A 在左下）：同样逆时针 90°；字心对齐行轴线，横向居中于左带
    #   左带 = 焊盘右缘(129) → 首列铜环外缘(236)；rotate 后字身朝基线左侧 ⇒ 加半个字高
    let_x = (PAD_X_L + PAD_W // 2 + GX0 - RING_R) // 2 + CAP_H // 2
    for r in range(ROWS):
        y = GY0 + (ROWS - 1 - r) * PITCH
        s.append('      <text x="%d" y="%d" transform="rotate(-90 %d %d)">%s</text>\n'
                 % (let_x, y, let_x, y, LETTERS[r]))
    s.append('      <text x="%d" y="72">60*80mm</text>\n' % (W // 2))
    s.append('    </g>\n')
    return "".join(s)


def _svg(gid):
    return (_header(W, H, gid) + _body() + _pads() + _pins() + _silk()
            + "  </g>\n</svg>\n")


def breadboard_svg():
    return _svg("breadboardbreadboard")


def icon_svg():
    # icon 用同一个外观，只是图层 id 换成 icon（fzp_check 第 ⑨ 条硬要求）
    return _svg("icon")


def fzp_xml():
    L = ["<?xml version='1.0' encoding='UTF-8' standalone='no'?>",
         '<module moduleId="Perfboard-80x60-27x22-ModuleID" fritzingVersion="1.0.3">',
         "  <version>1</version>",
         "  <author>Shi Jinghai</author>",
         "  <title>Perfboard 80x60 mm (27x22)</title>",
         "  <date>2026-12-12</date>",
         "  <label>Perfboard</label>",
         "  <tags><tag>perfboard</tag><tag>protoboard</tag><tag>80x60</tag></tags>",
         "  <properties>",
         "    <property name=\"family\">Breadboard</property>",
         "    <property name=\"size\">80x60mm</property>",
         "  </properties>",
         "  <taxonomy>prototyping.breadboard.breadboard.breadboard0</taxonomy>",
         "  <description>Perfboard 80x60 mm, double sided: 27 columns x 22 rows on a "
         "2.54 mm grid (1-27 along the bottom edge, A-V along the left edge) plus 20 "
         "rounded-rectangle pads on each short edge; four 1.8 mm mounting holes. The "
         "copper is not plated through, so the pads on the back face are separate "
         "nodes - bridge them with solder or wire.</description>",
         "  <views>",
         '    <iconView><layers image="icon/%s_icon.svg">'
         '<layer layerId="icon"/></layers></iconView>' % PART_ID]
    for v in ("breadboardView", "schematicView", "pcbView"):
        L.append('    <%s><layers image="breadboard/%s_breadboard.svg">'
                 '<layer layerId="breadboardbreadboard"/></layers></%s>'
                 % (v, PART_ID, v))
    L.append("  </views>")
    L.append('  <connectors ignoreTerminalPoints="true">')
    ids = ["pin%d%s" % (c + 1, LETTERS[r]) for c in range(COLS) for r in range(ROWS)]
    for i in range(PADS):
        ids.append("railL%d" % (i + 1))
        ids.append("railR%d" % (i + 1))
    for pid in ids:
        L.append('    <connector id="%s" name="%s" type="female">' % (pid, pid[3:]))
        L.append("      <description>perfboard hole</description>")
        L.append("      <views>")
        L.append('        <breadboardView><p layer="breadboardbreadboard" svgId="%s"/>'
                 "</breadboardView>" % pid)
        L.append("      </views>")
        L.append("    </connector>")
    L.append("  </connectors>")
    L.append("</module>")
    return "\n".join(L) + "\n"


def main():
    files = {
        "svg.icon.%s_icon.svg" % PART_ID: icon_svg(),
        "svg.breadboard.%s_breadboard.svg" % PART_ID: breadboard_svg(),
        "part.%s.fzp" % PART_ID: fzp_xml(),
    }
    for fn, text in files.items():
        with open(os.path.join(HERE, fn), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote %-50s %8d bytes" % (fn, len(text.encode("utf-8"))))
    print("connectors = %d x %d + %d x 2 = %d" % (COLS, ROWS, PADS, COLS * ROWS + 2 * PADS))
    os.makedirs(FZPZ_DIR, exist_ok=True)
    dst = os.path.join(FZPZ_DIR, PART_ID + ".fzpz")
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for fn in sorted(files):
            z.write(os.path.join(HERE, fn), fn)
    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))


if __name__ == "__main__":
    main()
