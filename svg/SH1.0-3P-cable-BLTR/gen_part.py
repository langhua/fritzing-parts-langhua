# -*- coding: utf-8 -*-
r"""

★ 2027-01-01 用户定：**画布裁到最小**（原来看不见的留白太大，选框比线粗一大截、不好拖小板子绕线）：
  设计坐标一行不改，只加一个 `OX, OY` 平移 + 把 `W, H` 换成紧包围盒（插头 + 线 + 6 个锚点，各边 +2 余量）；
  本颗 `OX, OY = (18, 0)`、画布 **103×444**（原 150×470）。
  锚点（**svg 坐标**，都仍 ≡0 mod 9）：A [(9, 441), (18, 441), (27, 441)] ｜ B [(81, 36), (90, 36), (99, 36)]
  ⚠ 草图里已经摆了这颗件 ⇒ 实例 `geometry` 要跟着 **+(18, 0)** 才原地不动（元件原点 = svg 左上角）。
SH1.0-3P-cable-BLTR —— **SH1.0 3P 双头端子线的「左下 → 右上」方向**（2027-01-01 加）。

和母版 `svg/SH1.0-3P-cable/` 只有 **方向** 不同（画面/口径/三视图/总线全同 ✓）：
  · 母版：插头 **A 在左上** (36.5, 9.3)、**B 在右下** (108.5, 414.3) ⇒ 锚点 Δ = (72, +405)
  · 本颗：**A 在左下** (36.5, 414.3)、**B 在右上** (108.5, 9.3) ⇒ 锚点 Δ = (72, **−405**)
    （= 母版上下镜像；两头锚点仍 ≡0 mod 9、Δ 仍是整格 (8 格 × 45 格) ✓）
  · 接触点仍照母版口径：**每个插头中心往下 26.7** ⇒ A (27,441)(36,441)(45,441)、
    B (99,36)(108,36)(117,36)；三根线的贝塞尔控制点跟着镜像（233.6 / 173.6）
  · 画布同母版 150×470 ✓（换件不改变外框大小）

跑法：`py -3.13 svg\SH1.0-3P-cable-BLTR\gen_part.py`（写 4 个源文件 ＋ 重打 `fzpz\SH1.0-3P-cable-BLTR.fzpz`）
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
FZPZ_DIR = os.path.normpath(os.path.join(OUT_DIR, "..", "..", "fzpz"))

PART_ID = "SH1.0-3P-cable-BLTR"
TITLE = "1.0mm 3P double-ended cable (SH1.0-3P) bottom-left to top-right"
LABEL = "W"
DATE = "2027-01-01"
VARIANT = "bottom-left to top-right (plug A bottom-left, plug B top-right)"

MMU = 25.4 / 90.0            # 1 个 sketch 单位 = 1/90 in（面包板/icon 视图的 viewBox 用 sketch 单位 ✓）

PARAMS = {
    "plug_w": 19.0,
    "plug_h": 9.5,
    "dot_r": 1.3,
    "wire_w": 2.2,
    "wire_gap": 5.0,
    "curve_hi": 233.6,       # 贝塞尔第 1 个控制点 y（母版 190 的上下镜像：409.55-175.95 ✓）
    "curve_lo": 173.6,       # 贝塞尔第 2 个控制点 y（母版 250 的镜像：409.55-235.95 ✓）
    "colors": ("#e03030", "#1a1a1a", "#f0d000"),   # 红 / 黑 / 黄
}
W, H = 103, 444                 # ★ 紧包围盒（2027-01-01 裁掉四周留白；原 150×470）
SOCKET_A = (36.5, 414.3)        # ★ 左下：A 连接点 (27,441)(36,441)(45,441) —— ≡0 mod 9
SOCKET_B = (108.5, 9.3)         # ★ 右上：B 连接点 (99,36)(108,36)(117,36) —— Δ=(72,-405)
ANCHOR_DY = 26.7                # 插头中心 → 连接点的纵向距离
# ★ 2027-01-01：画布裁到「插头 + 线 + 6 个锚点」的紧包围盒（用户：原来选框比线粗一大截，不好拖小板子）
#   设计坐标一律不动，只整体平移 (OX, OY) 再取景；★ OX/OY 必须 ≡0 mod 9 ⇒ 锚点仍在 2.54 mm 格点、Δ 不变
#   ⚠ 草图里已经摆了这颗件的话，实例的 geometry 要跟着 +(OX, OY) 才**原地不动**
OX, OY = 18, 0

S_PIN_Y = (2.07, 4.61, 7.15)
S_PIN_LEN = 2.54
S_BODY_W, S_BODY_X0 = 1.80, 2.54
S_GAP = 6.00
S_X1 = S_BODY_X0 + S_BODY_W + S_GAP
S_SVG_W = S_X1 + S_BODY_W + S_PIN_LEN
S_SVG_H = 10.28


def _plug(cx, cy, p):
    x, y = cx - p["plug_w"] / 2.0, cy - p["plug_h"] / 2.0
    iw, ih = p["plug_w"] - 5.0, p["plug_h"] - 4.5
    ix, iy = x + 2.5, y + 2.3
    d = p["wire_gap"]
    dots = "".join(
        '  <circle cx="%.1f" cy="%.1f" r="%g" fill="#c9a227"/>\n' % (cx + (i - 1) * d, cy, p["dot_r"])
        for i in range(3))
    return ('  <rect x="%g" y="%.1f" width="%g" height="%g" rx="2.2" fill="#f4f4ef" stroke="#8a8a8a" stroke-width="1"/>\n'
            '  <rect x="%.1f" y="%.1f" width="%g" height="%g" rx="1.4" fill="#e6e2d2" stroke="#b9b3a0" stroke-width="0.6"/>\n'
            % (x, y, p["plug_w"], p["plug_h"], ix, iy, iw, ih)) + dots


SVG_BB = """<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="%(w).4fmm" height="%(h).4fmm" viewBox="0 0 %(W)d %(H)d">
 <g id="%(layer)s">
%(wires)s
%(plugs)s
%(anchors)s
 </g>
</svg>
"""


def svg_body(p, layer):
    """面包板视图 / icon 视图（同一张图，只换 `<g id=…>` 的名字 ✓）"""
    ax, ay = SOCKET_A[0] - OX, SOCKET_A[1] - OY     # ★ 设计坐标 → 画布坐标（整体平移，见 OX/OY）
    bx, by = SOCKET_B[0] - OX, SOCKET_B[1] - OY
    gap = p["wire_gap"]
    y0 = ay - p["plug_h"] / 2.0        # ★ A 在下：线从 A 的**上沿**出来
    y1 = by + p["plug_h"] / 2.0        # ★ B 在上：线进 B 的**下沿**
    wires = ""
    for i, col in enumerate(p["colors"]):
        dx = (i - 1) * gap
        wires += ('  <path d="M%.1f,%.1f C%.1f,%g %.1f,%g %.1f,%.1f" fill="none" stroke="%s" '
                  'stroke-width="%g" stroke-linecap="round"/>\n'
                  % (ax + dx, y0, ax + dx, p["curve_hi"], bx + dx, p["curve_lo"], bx + dx, y1,
                     col, p["wire_w"]))
    plugs = _plug(ax, ay, p) + _plug(bx, by, p)
    anchors = "".join(
        '  <circle id="connector%dpin" cx="%g" cy="%g" r="1" fill="none" stroke="none"/>\n'
        % (i, (ax if i < 3 else bx) - 9.5 + 9 * (i % 3), (ay if i < 3 else by) + ANCHOR_DY)
        for i in range(6))
    return SVG_BB % {"w": W * MMU, "h": H * MMU, "W": W, "H": H, "layer": layer,
                     "wires": wires, "plugs": plugs, "anchors": anchors}


# ------------------------------------------------------------------ schematic
def schematic_svg(p):
    L = ['<?xml version="1.0" encoding="UTF-8"?>\n',
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="0.00 -0.50 %.2f %.2f">\n' % (S_SVG_W, S_SVG_H, S_SVG_W, S_SVG_H),
         ' <g id="schematic">\n']

    def body(x0):
        x1 = x0 + S_BODY_W
        return ('  <polyline points="%.2f,0.97 %.2f,0.97 %.2f,8.25 %.2f,8.25 %.2f,0.97" '
                'fill="none" stroke="#000000" stroke-width="0.30" stroke-linejoin="round"/>\n'
                % (x0, x1, x1, x0, x0))

    L.append(body(S_BODY_X0))
    L.append(body(S_X1))

    for i, col in enumerate(p["colors"]):
        y = S_PIN_Y[i]
        L.append('  <line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.30" '
                 'stroke-linecap="round"/>\n' % (S_BODY_X0 + S_BODY_W, y, S_X1, y, col))

    xr = S_X1 + S_BODY_W
    for i, y in enumerate(S_PIN_Y):
        L.append('  <line class="pin" id="connector%dpin" connectorname="%dA" x1="0" y1="%.2f" '
                 'x2="%.2f" y2="%.2f" stroke="#787878" stroke-width="0.246944" '
                 'stroke-linecap="round" stroke-linejoin="round"/>\n' % (i, i + 1, y, S_PIN_LEN, y))
        L.append('  <rect id="connector%dterminal" x="0" y="%.4f" width="0.0001" height="0.0001" '
                 'stroke="none" fill="none"/>\n' % (i, y))
        L.append('  <text x="%.2f" y="%.2f" font-size="1.30" fill="#8C8C8C" text-anchor="middle" '
                 'font-family="DroidSans">%d</text>\n' % (S_PIN_LEN / 2.0, y - 0.28, i + 1))

        L.append('  <line class="pin" id="connector%dpin" connectorname="%dB" x1="%.2f" y1="%.2f" '
                 'x2="%.2f" y2="%.2f" stroke="#787878" stroke-width="0.246944" '
                 'stroke-linecap="round" stroke-linejoin="round"/>\n'
                 % (i + 3, i + 1, xr, y, xr + S_PIN_LEN, y))
        L.append('  <rect id="connector%dterminal" x="%.2f" y="%.4f" width="0.0001" height="0.0001" '
                 'stroke="none" fill="none"/>\n' % (i + 3, xr + S_PIN_LEN, y))
        L.append('  <text x="%.2f" y="%.2f" font-size="1.30" fill="#8C8C8C" text-anchor="middle" '
                 'font-family="DroidSans">%d</text>\n' % (xr + S_PIN_LEN / 2.0, y - 0.28, i + 1))

    L.append('  <text x="%.2f" y="9.40" font-size="1.00" fill="#8C8C8C" text-anchor="middle" '
             'font-family="DroidSans">A</text>\n' % (S_BODY_X0 + S_BODY_W / 2.0))
    L.append('  <text x="%.2f" y="9.40" font-size="1.00" fill="#8C8C8C" text-anchor="middle" '
             'font-family="DroidSans">B</text>\n' % (S_X1 + S_BODY_W / 2.0))
    L.append('  <text x="%.2f" y="9.40" font-size="1.00" fill="#8C8C8C" text-anchor="middle" '
             'font-family="DroidSans">SH1.0-3P</text>\n' % ((S_BODY_X0 + S_BODY_W + S_X1) / 2.0))
    L.append(' </g>\n</svg>\n')
    return "".join(L)


# ----------------------------------------------------------------------- fzp
FZP = """<?xml version="1.0" encoding="UTF-8"?>
<module fritzingVersion="1.0.3" moduleId="%(id)s">
 <version>1</version>
 <author>langhua</author>
 <title>%(title)s</title>
 <label>%(label)s</label>
 <date>%(date)s</date>
 <tags><tag>cable</tag><tag>SH1.0</tag><tag>3P</tag><tag>jumper</tag></tags>
 <properties>
  <property name="family">cable</property>
  <property name="series">SH1.0</property>
  <property name="part number">%(id)s</property>
  <property name="pitch">1mm</property>
  <property name="pins">3</property>
%(props)s
 </properties>
 <description>SH1.0 1mm 3P double-ended cable harness (%(variant)s): plug A = connector0..2, plug B = connector3..5 (A_i and B_i are the same wire).</description>
 <views>
  <iconView><layers image="icon/%(id)s_icon.svg"><layer layerId="icon"/></layers></iconView>
  <breadboardView><layers image="breadboard/%(id)s_breadboard.svg"><layer layerId="breadboard"/></layers></breadboardView>
  <schematicView><layers image="schematic/%(id)s_schematic.svg"><layer layerId="schematic"/></layers></schematicView>
 </views>
 <connectors>
%(conn)s
 </connectors>
 <buses>
%(bus)s
 </buses>
</module>
"""

CONN = """  <connector id="connector%(i)d" name="%(nm)s" type="male">
   <description>%(desc)s</description>
   <views>
    <breadboardView><p layer="breadboard" svgId="connector%(i)dpin"/></breadboardView>
    <schematicView><p layer="schematic" svgId="connector%(i)dpin" terminalId="connector%(i)dterminal"/></schematicView>
   </views>
  </connector>"""

BUS = """  <bus id="w%(i)d">
   <nodeMember connectorId="connector%(i)d"/>
   <nodeMember connectorId="connector%(b)d"/>
  </bus>"""


def fzp_text(p):
    conns, buses, props = [], [], []
    for i in range(6):
        plug, num = ("A", i + 1) if i < 3 else ("B", i - 2)
        conns.append(CONN % {"i": i, "nm": "%d%s" % (num, plug),
                             "desc": "plug %s pin %d" % (plug, num)})
    for i in range(3):
        buses.append(BUS % {"i": i, "b": i + 3})
    props.append('  <property name="plug size">%g x %g</property>' % (p["plug_w"], p["plug_h"]))
    props.append('  <property name="wire width">%g</property>' % p["wire_w"])
    props.append('  <property name="wire colors">red / black / yellow</property>')
    props.append('  <property name="variant">%s</property>' % VARIANT)
    return FZP % {"id": PART_ID, "title": TITLE, "label": LABEL, "date": DATE,
                  "variant": VARIANT,
                  "conn": "\n".join(conns), "bus": "\n".join(buses), "props": "\n".join(props)}


def main():
    files = {
        "svg.icon.%s_icon.svg" % PART_ID: svg_body(PARAMS, "icon"),
        "svg.breadboard.%s_breadboard.svg" % PART_ID: svg_body(PARAMS, "breadboard"),
        "svg.schematic.%s_schematic.svg" % PART_ID: schematic_svg(PARAMS),
        "part.%s.fzp" % PART_ID: fzp_text(PARAMS),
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
