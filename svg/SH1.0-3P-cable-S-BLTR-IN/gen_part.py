# -*- coding: utf-8 -*-
r"""SH1.0-3P-cable-S-BLTR-IN —— **SH1.0 3P 双头端子线**（short, bottom-left to top-right, contacts inward (both plugs contact points face each other)）（2027-01-01 加）。

★ 2027-01-01 用户定：**画布裁到最小**（原来看不见的留白太大，选框比线粗一大截、不好拖小板子绕线）：
  设计坐标一行不改，只加一个 `OX, OY` 平移 + 把 `W, H` 换成紧包围盒（插头 + 线 + 6 个锚点，各边 +2 余量）；
  本颗 `OX, OY = (18, 0)`、画布 **67×268**（原 114×317）。
  锚点（**svg 坐标**，都仍 ≡0 mod 9）：A [(9, 234), (18, 234), (27, 234)] ｜ B [(45, 36), (54, 36), (63, 36)]
  ⚠ 草图里已经摆了这颗件 ⇒ 实例 `geometry` 要跟着 **+(18, 0)** 才原地不动（元件原点 = svg 左上角）。

**全 12 颗矩阵**（2 长度 × 2 方向 × 3 接触方向，母版是「长 · 左上右下 · 同向」）：
  · 长度：长 Δ=(72,405)=8 格×45 格（≈114 mm）／短 Δ=(36,198)=4 格×22 格（≈56 mm）；
  · 方向：左上右下（A 左上、B 右下）／左下右上（A 左下、B 右上 = 上下镜像）；
  · 接触方向（`connectorNpin` 锚点在插头的哪一侧）：
      - **同向** MIX：两头锚点都在插头**下方**（母版那样 = 两个插座朝同一侧）；
      - **都内** IN ：两头接触点**对着彼此**（左上右下时 A 在下、B 在上）；
      - **都外** OUT：两头接触点**背对彼此**（左上右下时 A 在上、B 在下）。

**本颗 = 短 · 左下右上 · 都朝内（两头接触点对着彼此）**：
  · 锚点行 A y=234 ｜ B y=36（x：A 27,36,45 ｜ B 63,72,81）
    ⇒ 6 个点**全在 2.54 mm（9 单位）格点**、两头间距 Δ=(36, -198) **也是整格** ✓（AGENTS §5c）
  · 插头中心 A (36.5, 260.7) ｜ B (72.5, 9.3)：锚点行 = 中心 ± 26.7（符号见 SIGN_A/SIGN_B）
  · 画布 114×317 ＋ 三根线的贝塞尔控制点（148.3 / 111.6）按插头位置算
  · 和母版只有上面这些几何差别：脚名 `1A 2A 3A`（`connector0..2`）／`1B 2B 3B`（`connector3..5`）、
    `type="male"`、3 条 `<bus>` 把 `1A↔1B` `2A↔2B` `3A↔3B` 连起来、插头 19×9.5、触点 r=1.3、线径 2.2、
    线距 5.0、三视图（icon / breadboard / schematic，**没有 pcb**）全都照母版 ✓

跑法：`py -3.13 svg\SH1.0-3P-cable-S-BLTR-IN\gen_part.py`（写 4 个源文件 ＋ 重打 `fzpz\SH1.0-3P-cable-S-BLTR-IN.fzpz`；之后按库规再跑
      一次 `py -3.13 tools\repack_fzpz.py`）
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
FZPZ_DIR = os.path.normpath(os.path.join(OUT_DIR, "..", "..", "fzpz"))

PART_ID = "SH1.0-3P-cable-S-BLTR-IN"
TITLE = "1.0mm 3P double-ended cable (SH1.0-3P) short bottom-left to top-right contacts inward"
LABEL = "W"
DATE = "2027-01-01"
VARIANT = "short, bottom-left to top-right, contacts inward (both plugs contact points face each other)"

MMU = 25.4 / 90.0            # 1 个 sketch 单位 = 1/90 in（面包板/icon 视图的 viewBox 用 sketch 单位 ✓）

PARAMS = {
    "plug_w": 19.0,
    "plug_h": 9.5,
    "dot_r": 1.3,
    "wire_w": 2.2,
    "wire_gap": 5.0,
    "colors": ("#e03030", "#1a1a1a", "#f0d000"),   # 红 / 黑 / 黄
}
W, H = 67, 268                 # ★ 紧包围盒（2027-01-01 裁掉四周留白；原 114×317）
ANCHOR_DY = 26.7
# ★ 2027-01-01：画布裁到「插头 + 线 + 6 个锚点」的紧包围盒（用户：原来选框比线粗一大截，不好拖小板子）
#   设计坐标一律不动，只整体平移 (OX, OY) 再取景；★ OX/OY 必须 ≡0 mod 9 ⇒ 锚点仍在 2.54 mm 格点、Δ 不变
#   ⚠ 草图里已经摆了这颗件的话，实例的 geometry 要跟着 +(OX, OY) 才**原地不动**
OX, OY = 18, 0
ANCHOR_ROW_A, ANCHOR_ROW_B = 234, 36
ANCHOR_X_A, ANCHOR_X_B = 27, 63
SIGN_A, SIGN_B = -1, 1      # 锚点相对插头中心：+1 = 在下方，-1 = 在上方
WIRE_DOWN = False             # True = 线从 A 的下沿出、进 B 的上沿（左上右下）；False = 反过来
K1, K2 = 0.444879, 0.596587     # 贝塞尔控制点比例（照母版 175.95/395.5、235.95/395.5）

SOCKET_A = (ANCHOR_X_A + 9.5, ANCHOR_ROW_A - ANCHOR_DY * SIGN_A)
SOCKET_B = (ANCHOR_X_B + 9.5, ANCHOR_ROW_B - ANCHOR_DY * SIGN_B)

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
    if WIRE_DOWN:
        y0 = ay + p["plug_h"] / 2.0          # A 的下沿
        y1 = by - p["plug_h"] / 2.0          # B 的上沿
    else:
        y0 = ay - p["plug_h"] / 2.0          # A 的上沿
        y1 = by + p["plug_h"] / 2.0          # B 的下沿
    chi = y0 + K1 * (y1 - y0)
    clo = y0 + K2 * (y1 - y0)
    wires = ""
    for i, col in enumerate(p["colors"]):
        dx = (i - 1) * gap
        wires += ('  <path d="M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="%s" '
                  'stroke-width="%g" stroke-linecap="round"/>\n'
                  % (ax + dx, y0, ax + dx, chi, bx + dx, clo, bx + dx, y1, col, p["wire_w"]))
    plugs = _plug(ax, ay, p) + _plug(bx, by, p)
    anchors = "".join(
        '  <circle id="connector%dpin" cx="%g" cy="%g" r="1" fill="none" stroke="none"/>\n'
        % (i, (ANCHOR_X_A if i < 3 else ANCHOR_X_B) + 9 * (i % 3) - OX,
           (ANCHOR_ROW_A if i < 3 else ANCHOR_ROW_B) - OY)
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
