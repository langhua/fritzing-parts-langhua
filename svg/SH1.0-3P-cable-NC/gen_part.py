# -*- coding: utf-8 -*-
r"""SH1.0-3P-cable-NC —— **示意版**（没有电连接点的 SH1.0 3P 双头线）。

★ 2027-01-01 用户定：需要一根「画上去但不占孔、不接网」的线（台架图里虚挂着的那根线）
  ⇒ 把 `SH1.0-3P-cable` 的图形原样搬来，去掉全部电连接点：

  · `.fzp` 里 `<connectors></connectors>` **空着**、没有 `<bus>`；svg 里**没有** `connectorNpin`
    ⇒ Fritzing 不给它吸附，`bb_precheck` / `audit_layout` 也不会把它算成"占了孔的件"；
  · 画布 = **插头 ＋ 线**的紧包围盒 ＋ 每边 2 单位余量（不再给看不见的锚点留空档）：
    本颗 **96×420**（带接触点版是 103×444）；
  · ⚠ 元件原点 = svg 左上角 ⇒ 因为裁掉了锚点那两段，本颗的 origin 与带接触点版**不同**
    （不能"原地换件"，换件要重新对位）；也没有 2.54 mm 格点约束（没有锚点要落格）；
  · 图形（插头 19×9.5 ／ 触点 r=1.3 ／ 线径 2.2 ／ 线距 5.0 ／ 红黑黄）与母版**逐个相同**。

跑法：`py -3.13 svg\SH1.0-3P-cable-NC\gen_part.py`（写 4 个源文件 ＋ 重打 `fzpz\SH1.0-3P-cable-NC.fzpz`；之后按库规再跑
      一次 `py -3.13 tools\repack_fzpz.py`）
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
FZPZ_DIR = os.path.normpath(os.path.join(OUT_DIR, "..", "..", "fzpz"))

PART_ID = "SH1.0-3P-cable-NC"
TITLE = "1.0mm 3P double-ended cable (SH1.0-3P), illustration (no contacts)"
LABEL = "W"
DATE = "2027-01-01"

MMU = 25.4 / 90.0            # 1 个 sketch 单位 = 1/90 in（面包板/icon 视图的 viewBox 用 sketch 单位 ✓）

# ── 画面参数（★ 要改就改这里；改完重跑本脚本 ＋ `repack_fzpz.py`）──────────────────
PARAMS = {
    "plug_w": 19.0,          # 插头宽（= SH1.0-3P 插座开口；插座实测 ≈ 20，绿板 27）
    "plug_h": 9.5,           # 插头厚
    "dot_r": 1.3,            # 插头里那 3 个触点
    "wire_w": 2.2,           # 导线线宽
    "wire_gap": 5.0,         # 三根线的间距
    "curve_hi": 190.0,       # 贝塞尔第 1 个控制点 y
    "curve_lo": 250.0,       # 贝塞尔第 2 个控制点 y
    "colors": ("#e03030", "#1a1a1a", "#f0d000"),   # 红 / 黑 / 黄
}
W, H = 96, 420                 # 示意版画布（只包「插头 + 线」；原 103×444）
# 两个插头（卡座）的中心（svg 坐标）：A 在上、B 在下
# ⚠ 这两个数不能随手改 —— 要保证**两头的连接点都落在 9 单位格点上、且间距 Δ 也是整格**
#   （连接点 = 中心 - 9.5/… 、中心往下 26.7；见上面说明 ✓）
SOCKET_A = (36.5, 9.3)          # A 连接点 (27,36)(36,36)(45,36) —— ≡0 mod 9
SOCKET_B = (108.5, 414.3)       # B 连接点 (99,441)(108,441)(117,441) —— ≡0 mod 9，Δ=(72,405)=8×45 格
ANCHOR_DY = 26.7                # 插头中心 → 连接点（插头下方的面包板孔）的纵向距离
# ★ 示意版（-NC）：设计坐标照旧，`OX, OY` 只是取景平移 —— 本颗**没有锚点**，
#   所以把给 6 个锚点留的空档也裁掉了（不再受"≡0 mod 9"约束）
OX, OY = 24.5, 2.1

# ── 原理图口径（沿用 SH-1.0-3P-V 那颗插座的符号：mm 单位、脚距 2.54）──────────────
S_PIN_Y = (2.07, 4.61, 7.15)    # 三个脚的行高（2.54 间距）
S_PIN_LEN = 2.54                # 引线长度
S_BODY_W, S_BODY_X0 = 1.80, 2.54   # 本体宽 / 左本体左缘（= 引线末端）
S_GAP = 6.00                    # 两个本体之间那段（三根"线"）
S_X1 = S_BODY_X0 + S_BODY_W + S_GAP                 # 右本体的左缘 = 10.34
S_SVG_W = S_X1 + S_BODY_W + S_PIN_LEN               # 14.68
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
    y0 = ay + p["plug_h"] / 2.0            # 从插头 A 的下沿出来
    y1 = by - p["plug_h"] / 2.0            # 进插头 B 的上沿
    wires = ""
    for i, col in enumerate(p["colors"]):
        dx = (i - 1) * gap
        wires += ('  <path d="M%.1f,%.1f C%.1f,%g %.1f,%g %.1f,%.1f" fill="none" stroke="%s" '
                  'stroke-width="%g" stroke-linecap="round"/>\n'
                  % (ax + dx, y0, ax + dx, p["curve_hi"], bx + dx, p["curve_lo"], bx + dx, y1,
                     col, p["wire_w"]))
    plugs = _plug(ax, ay, p) + _plug(bx, by, p)
    # ★ 电连接点 = 两头各 3 个（2.54 mm = 9 单位间距，对着 `J3` / `N_J1` 那三个排针脚位）：
    #   A 在 (27,36)(36,36)(45,36) ｜ B 在 (99,441)(108,441)(117,441)
    #   ⇒ 一律由插头中心算（`cx - 9.5 + 9*i`、`cy + ANCHOR_DY`），不要再手写坐标：
    #     2026-12-21 踩过三次 —— B 端照抄 A 的 x（偏 74 单位 ✗）、整颗零件不在 9 格点上（新拖出来对不齐 ✗）、
    #     两头同相位但 Δ 不是整格（只能一头对孔 ✗）
    anchors = ""            # 示意版：**没有**电连接点（不画 connectorNpin）
    return SVG_BB % {"w": W * MMU, "h": H * MMU, "W": W, "H": H, "layer": layer,
                     "wires": wires, "plugs": plugs, "anchors": anchors}


# ------------------------------------------------------------------ schematic
def schematic_svg(p):
    """两个 3 脚连接器符号（口袋式轮廓 ＋ 灰引线）＋ 中间三根"线"（红/黑/黄，照面包板那张的线色）。

    口径照 `SH-1.0-3P-V` 的原理图（同为连接器类符号）：mm 单位、脚距 2.54、引线长 2.54、
    端子 = 极小 rect 落在引线**外端**、脚号灰字 1.30 贴引线、`class="pin"` ＋ `connectorname` ✓。
    """
    L = ['<?xml version="1.0" encoding="UTF-8"?>\n',
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="0.00 -0.50 %.2f %.2f">\n' % (S_SVG_W, S_SVG_H, S_SVG_W, S_SVG_H),
         ' <g id="schematic">\n']

    def body(x0):
        x1 = x0 + S_BODY_W
        return ('  <polyline points="%.2f,0.97 %.2f,0.97 %.2f,8.25 %.2f,8.25 %.2f,0.97" '
                'fill="none" stroke="#000000" stroke-width="0.30" stroke-linejoin="round"/>\n'
                % (x0, x1, x1, x0, x0))

    L.append(body(S_BODY_X0))                    # 插头 A 的本体（左）
    L.append(body(S_X1))                         # 插头 B 的本体（右）

    # 三根线：两个本体之间（红/黑/黄，和面包板视图同一套色 ✓）
    for i, col in enumerate(p["colors"]):
        y = S_PIN_Y[i]
        L.append('  <line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.30" '
                 'stroke-linecap="round"/>\n' % (S_BODY_X0 + S_BODY_W, y, S_X1, y, col))

    # 两排引线 ＋ 端子（A 朝左、B 朝右；端子落在引线外端 ✓）
    xr = S_X1 + S_BODY_W
    for i, y in enumerate(S_PIN_Y):
        L.append('  <line class="pin" x1="0" y1="%.2f" '
                 'x2="%.2f" y2="%.2f" stroke="#787878" stroke-width="0.246944" '
                 'stroke-linecap="round" stroke-linejoin="round"/>\n' % (y, S_PIN_LEN, y))
        L.append('  <text x="%.2f" y="%.2f" font-size="1.30" fill="#8C8C8C" text-anchor="middle" '
                 'font-family="DroidSans">%d</text>\n' % (S_PIN_LEN / 2.0, y - 0.28, i + 1))

        L.append('  <line class="pin" x1="%.2f" y1="%.2f" '
                 'x2="%.2f" y2="%.2f" stroke="#787878" stroke-width="0.246944" '
                 'stroke-linecap="round" stroke-linejoin="round"/>\n'
                 % (xr, y, xr + S_PIN_LEN, y))
        L.append('  <text x="%.2f" y="%.2f" font-size="1.30" fill="#8C8C8C" text-anchor="middle" '
                 'font-family="DroidSans">%d</text>\n' % (xr + S_PIN_LEN / 2.0, y - 0.28, i + 1))

    # 本体下的字：A ／ B ＋ 中间的系列名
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
  <property name="pins">0</property>
%(props)s
 </properties>
 <description>SH1.0 1mm 3P double-ended cable harness: no electrical connectors - illustration only (do not wire).</description>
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
    return FZP % {"id": PART_ID, "title": TITLE, "label": LABEL, "date": DATE,
                  "conn": "", "bus": "", "props": "\n".join(props)}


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
