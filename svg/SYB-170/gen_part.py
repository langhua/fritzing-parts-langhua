# -*- coding: utf-8 -*-
"""SYB-170 —— **迷你面包板（170 点）**：17 列 × (A–E) ＋ 17 列 × (F–J)。

为什么要这一件：像素链的 **T 节点小板**（`hardware/pixel/power-board.md` §0.3）
要"用一块小面包板当载体"（2026-12-18 用户定 ✓）—— Fritzing core 里有
`MiniBreadboardModuleID`（170 点，同样是 17 列 × 10 行），但它的孔名是 `A1…J17`
（**行在前**）、孔位刻在它自己的 svg 里 ⇒ 本仓的 `bb_probe` / `bb_precheck`
只认 830 那套（孔名 `pin{列}{行}` ＋ `bb_compare.hole_xy` 的 9 单位网格）✗。
所以这里照 core 那块小板**同样的孔数/孔距（7.2px = 2.54mm）**画一件自己的，
**坐标刻意沿用 830 的网格**（列 1 = x 10.92px、行 A = y 115.2px、行距 7.2px）⇒
`bb_compare.hole_xy("pin2E")` 等**一行不用改**就能对上 ✓。

孔位表（svg px；1px = 1/72in ⇒ sketch 单位 = px × 1.25 ✓ 与 830 同）：
    列 c (1..17)：x = 10.92 + (c−1) × 7.2
    行 A..E：y = 115.2 / 108.0 / 100.8 / 93.6 / 86.4
    行 F..J：y = 64.8 / 57.6 / 50.4 / 43.2 / 36.0
板实例放进草图时几何写 **(-4.6484, 0)**（= 830 的 `CANON_BOARD`）⇒ 孔坐标 = (9·列, ROW_Y[行]) ✓

电气：每列 5 孔是一条铜片（A–E 一条、F–J 一条）⇒ **34 条 bus**（17 列 × 2）✓
（与 core 的 mini breadboard 一致：没有电源轨）。
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
FZPZ_DIR = os.path.normpath(os.path.join(OUT_DIR, "..", "..", "fzpz"))

PART_ID = "SYB-170"
TITLE = "SYB-170 Breadboard"
MODULE_ID = "Breadboard-SYB170-ModuleID"

NCOL = 17
ROWS_TOP = ("A", "B", "C", "D", "E")        # 上半（y 115.2 → 86.4）
ROWS_BOT = ("F", "G", "H", "I", "J")        # 下半（y 64.8 → 36.0）
ROW_Y = {"A": 115.2, "B": 108.0, "C": 100.8, "D": 93.6, "E": 86.4,
         "F": 64.8, "G": 57.6, "H": 50.4, "I": 43.2, "J": 36.0}
X0, PITCH = 10.92, 7.2

# svg 画布（px 坐标，与 830 同一套）；width/height 用 mm 声明（AGENTS §5：不许 px）
# ★ 2026-12-18 修：viewBox 原点必须是 (0, 0) —— 孔坐标是「svg 绝对坐标」
#   （行 A 在 y=115.2、bb_compare 认定 = 144 草图单位 = 115.2×1.25 ✓）。
#   以前写成 y 从 26 起 ⇒ 渲染时整块板被上移 26×1.25=32.5 单位，孔和件全错位 ✗。
#   ⇒ 画布从 y=0 起（板身上方留 30 的白边，无所谓 ✓）。
VB_X, VB_Y, VB_W, VB_H = 0.0, 0.0, 137.04, 127.2
MM = 25.4 / 72.0                            # 1 px（1/72 in）→ mm

BODY = (2.5, 30.0, 132.0, 93.2)             # 板身 (x, y, w, h)
HOLE_R = 2.395                              # 画的孔半径（照 core 的 2.395 ✓）
RING_W = 1.15

GREEN = "#e8e8e8"                           # 板身（浅灰）
EDGE = "#b6b6b6"
CHAN = "#f2f2f2"                            # 中缝（A–E 与 F–J 之间那条）
HOLE_FILL = "#383838"


def hole_x(col):
    return X0 + (col - 1) * PITCH


def hole_ids():
    for c in range(1, NCOL + 1):
        for r in ROWS_TOP + ROWS_BOT:
            yield c, r, "pin%d%s" % (c, r)


def _body_svg(gid):
    bx, by, bw, bh = BODY
    L = [' <g id="%s">\n' % gid]
    L.append('  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="3" ry="3" fill="%s" '
             'stroke="%s" stroke-width="0.6"/>\n' % (bx, by, bw, bh, GREEN, EDGE))
    L.append('  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="none"/>\n'
             % (bx + 3.0, 68.5, bw - 6.0, 13.0, CHAN))
    for c, r, hid in hole_ids():
        L.append('  <circle id="%s" cx="%.2f" cy="%.2f" r="%.3f" fill="%s" stroke="#bfbfbf" '
                 'stroke-width="%.2f"/>\n' % (hid, hole_x(c), ROW_Y[r], HOLE_R, HOLE_FILL, RING_W))
    L.append('  <text x="%.2f" y="%.2f" font-size="5.5" fill="#9a9a9a" font-family="DroidSans" '
             'text-anchor="middle">SYB-170</text>\n' % (bx + bw / 2.0, by + bh - 3.0))
    L.append(' </g>\n')
    return "".join(L)


# 图标用**紧贴板身**的 viewBox（不吃板身上方那 30 的空白）—— 图标不参与孔位对账 ✓
VB_ICON = (0.0, 26.0, 137.04, 101.2)


def _svg(gid, layer_id, vb=None):
    vx, vy, vw, vh = vb or (VB_X, VB_Y, VB_W, VB_H)
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" width="%.3fmm" height="%.3fmm" '
            'viewBox="%.2f %.2f %.2f %.2f">\n%s</svg>\n'
            % (vw * MM, vh * MM, vx, vy, vw, vh, _body_svg(layer_id)))


def breadboard_svg():
    return _svg("breadboard", "breadboardbreadboard")


def icon_svg():
    return _svg("icon", "icon", VB_ICON)


def fzp_xml():
    conns = []
    for c, r, hid in hole_ids():
        conns.append(
            '    <connector id="%s" name="%s" type="female">\n'
            '      <description>breadboard socket</description>\n'
            '      <views>\n'
            '        <breadboardView>\n'
            '          <p layer="breadboardbreadboard" svgId="%s"/>\n'
            '        </breadboardView>\n'
            '      </views>\n'
            '    </connector>\n' % (hid, hid, hid))
    buses = []
    for c in range(1, NCOL + 1):
        for tag, rows in (("A-E", ROWS_TOP), ("F-J", ROWS_BOT)):
            buses.append('    <bus id="bus%d%s">\n' % (c, tag)
                         + "".join('      <nodeMember connectorId="pin%d%s"/>\n' % (c, r)
                                   for r in rows)
                         + '    </bus>\n')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<module moduleId="%s" fritzingVersion="1.0.3">\n'
            '  <version>1</version>\n'
            '  <author>Shi Jinghai</author>\n'
            '  <title>%s</title>\n'
            '  <date>2026-12-18</date>\n'
            '  <label>Breadboard</label>\n'
            '  <tags>\n    <tag>breadboard</tag>\n    <tag>SYB-170</tag>\n    <tag>170</tag>\n'
            '  </tags>\n'
            '  <properties>\n'
            '    <property name="family">Breadboard</property>\n'
            '    <property name="size">SYB-170</property>\n'
            '    <property name="pins">170</property>\n'
            '  </properties>\n'
            '  <taxonomy>prototyping.breadboard.breadboard.breadboard0</taxonomy>\n'
            '  <description>Mini breadboard, 170 tie points: 17 columns x (A-E) + 17 columns x '
            '(F-J); 2.54 mm pitch; no power rails. Hole ids and grid follow the same '
            'convention as the 830-point SYB-118 (pin{col}{row}, 9 sketch units per '
            '2.54 mm) so the repo breadboard tools work unchanged.</description>\n'
            '  <views>\n'
            '    <iconView>\n'
            '      <layers image="icon/%s_icon.svg">\n'
            '        <layer layerId="icon"/>\n'
            '      </layers>\n'
            '    </iconView>\n'
            '    <breadboardView>\n'
            '      <layers image="breadboard/%s_1.svg">\n'
            '        <layer layerId="breadboardbreadboard"/>\n'
            '      </layers>\n'
            '    </breadboardView>\n'
            '    <schematicView>\n'
            '      <layers image="breadboard/%s_1.svg">\n'
            '        <layer layerId="breadboardbreadboard"/>\n'
            '      </layers>\n'
            '    </schematicView>\n'
            '    <pcbView>\n'
            '      <layers image="breadboard/%s_1.svg">\n'
            '        <layer layerId="breadboardbreadboard"/>\n'
            '      </layers>\n'
            '    </pcbView>\n'
            '  </views>\n'
            '  <connectors ignoreTerminalPoints="true">\n%s  </connectors>\n'
            '  <buses>\n%s  </buses>\n'
            '</module>\n'
            % (MODULE_ID, TITLE, PART_ID, PART_ID, PART_ID, PART_ID,
               "".join(conns), "".join(buses)))


def main():
    files = {
        "svg.breadboard.%s_1.svg" % PART_ID: breadboard_svg(),
        "svg.icon.%s_icon.svg" % PART_ID: icon_svg(),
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
