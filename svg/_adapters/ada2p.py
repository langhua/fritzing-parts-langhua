# -*- coding: utf-8 -*-
r"""**`TVS on 2.54 mm 2-pad carrier` 的模板**（2026-12-14 ✓）

一个件 = 5.08 × 7.62 mm 小载板 ＋ **2 个 2.54 mm 过孔**（= 100 mil，正好跨相邻两孔）
＋ 板上已焊一颗 TVS（SOD-523 / SOT-23 单管，画在丝印上 ✓）。

★ 为什么不能沿用 `ada7510.py`（7.5 × 10 mm 三孔）✗：
  · 它的三个孔是 **100 mil 间距**，但**一排三个** ⇒ 插进导轨时第三个孔必须也有孔位；
    而我们最需要的位置是 **Y 轨 ↔ Z 轨之间（正好 100 mil、只有两排）** ⇒ 三孔会多出一条腿无处可插 ✗
  · 5.08 × 7.62 mm 刚够放两颗过孔 ＋ 一颗 SOD-523 ⇒ 面积最小、挡住的孔最少 ✓

★ 极性：**双向 TVS ⇒ 脚 `1` / `2` 不分极性** ✓（插反了也不会把 5 V 短到地 ⇒ 台架接线更保险）
  型号举例 **`SMAJ5.0CA`**（双向，5 V 工作 / 击穿 ≈6.4–7.0 V / 400 W）；
  单向的 `SMAJ5.0A`、SOT-23 的 `PESD5V0S1BA` 也能焊在同一块载板上（那时要看清 K/A 朝向）✓

坐标口径与 `ada7510.py` 同源：单位 = 0.001 in；孔心 `y = 250`、`x = 50 / 150`（= 100 mil）；
**本体画在孔的"上方"**（`y=56..114`）⇒ 插进去后本体正好落在两排孔之间的空档里 ✓
"""
import os
import zipfile

# ── 几何（单位 = 0.001 in ✓）──
#   ★★ 2026-12-14 改到 **5.08 × 2.54 mm**：本体只占**一行**高度（±4.5 sketch 单位 = 半个孔距）
#     ⇒ 插进去后**不会盖住上下相邻那两排孔** ✓（7.62 mm 高的载板会盖住 2–3 排 ⇒ `audit_layout` ④ 报警 ✗）
W, H = 200.0, 100.0                  # 5.08 × 2.54 mm
PAD_Y = 50.0                         # 孔心在板子中线
PAD_X = {"connector0": 50.0,         # 左 = 丝印 `1`
         "connector1": 150.0}        # 右 = 丝印 `2`
PAD_NAME = {"connector0": "1", "connector1": "2"}
CONN_NAME = {"connector0": "1", "connector1": "2"}      # **双向** TVS ⇒ 不分极性 ✓
R_OUT, R_HOLE = 30.0, 13.0

# TVS 本体（SOD-523 级，骑在两孔中间 ✓）
BODY = (78.0, 22.0, 122.0, 78.0)     # x0,y0,x1,y1


# ───────────────────────── 面包板视图 ─────────────────────────
def breadboard_svg(silk):
    s = '<?xml version="1.0" encoding="utf-8"?>\n'
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="5.08mm" height="2.54mm" '
          'viewBox="0 0 %.4f %.4f">\n' % (W, H))
    s += ' <g id="breadboard">\n'
    s += ('  <rect x="0" y="0" width="%.4f" height="%.4f" fill="#00aa44" '
          'stroke="#00772f" stroke-width="3"/>\n' % (W, H))
    # 本体两侧各一条"腿"接到过孔（同一行，直着过去 ✓）
    for cid in ("connector0", "connector1"):
        hx = PAD_X[cid]
        bx = BODY[2] if cid == "connector1" else BODY[0]
        s += ('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#0a9b46" '
              'stroke-width="14" stroke-linecap="round"/>\n' % (bx, PAD_Y, hx, PAD_Y))
    # TVS 本体（黑）＋ 阴极带（左）
    x0, y0, x1, y1 = BODY
    s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="5" ry="5" '
          'fill="#303030" stroke="none"/>\n' % (x0, y0, x1 - x0, y1 - y0))
    s += ('  <rect x="%.1f" y="%.1f" width="10" height="%.1f" fill="#c0c0c0" '
          'stroke="none"/>\n' % (x0 + 3, y0 + 3, (y1 - y0) - 6))
    for cid, cx in sorted(PAD_X.items()):
        s += ('  <circle id="%spin" connectorname="%s" cx="%.1f" cy="%.1f" r="%.1f" '
              'fill="#f7bf13" stroke="#b98900" stroke-width="4"/>\n'
              % (cid, PAD_NAME[cid], cx, PAD_Y, R_OUT))
        s += ('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="#eeeeee" stroke="#b98900" '
              'stroke-width="2"/>\n' % (cx, PAD_Y, R_HOLE))
    s += ' </g>\n</svg>\n'
    return s


# ───────────────────────── icon ─────────────────────────
def icon_svg(mark):
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n')
    s += '  <g id="breadboard">\n'
    s += ('    <rect x="10" y="2" width="12" height="28" rx="1" ry="1" fill="#00aa44" '
          'stroke="#00772f" stroke-width="0.8"/>\n')
    for cy in (7.0, 25.0):
        s += '    <circle cx="16" cy="%.1f" r="2.0" fill="#f7bf13"/>\n' % cy
    s += '    <rect x="12.5" y="12" width="7" height="8" rx="0.8" fill="#1b1b1b"/>\n'
    s += ('    <text x="16" y="18" font-family="OCRA" font-size="4.4" fill="#e8e8e8" '
          'text-anchor="middle">%s</text>\n' % mark)
    s += '  </g>\n</svg>\n'
    return s


# ───────────────────────── PCB（2 个通孔焊盘，2.54 mm 间距）─────────────────────────
def pcb_svg():
    s = ('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="5.08mm" height="2.54mm" '
         'viewBox="0 0 508 254" id="svg2">\n')
    s += ('  <g id="copper1">\n'
          '    <rect width="190" height="190" x="32" y="32" id="connector0pin" '
          'style="fill:#f7bf13;fill-opacity:1;stroke:none"/>\n'
          '    <rect width="190" height="190" x="286" y="32" id="connector1pin" '
          'style="fill:#f7bf13;fill-opacity:1;stroke:none"/>\n'
          '  </g>\n')
    s += ('  <g id="silkscreen">\n'
          '    <rect width="480" height="226" x="14" y="14" '
          'style="fill:none;stroke:#ffffff;stroke-width:12;stroke-opacity:1"/>\n'
          '    <rect width="150" height="94" x="179" y="80" '
          'style="fill:none;stroke:#ffffff;stroke-width:10;stroke-opacity:1"/>\n'
          '    <rect width="26" height="94" x="179" y="80" '
          'style="fill:#ffffff;fill-opacity:1;stroke:none"/>\n'
          '  </g>\n')
    s += '</svg>\n'
    return s


# ───────────────────────── 原理图符号（双向 TVS）─────────────────────────
_SCHEM_HEAD = ('<?xml version="1.0" encoding="utf-8"?>\n'
               '<svg version="1.1" xmlns="http://www.w3.org/2000/svg" x="0px" y="0px" '
               'width="0.6477778in" height="0.3278889in" viewBox="0 0 58.3 29.51" '
               'xml:space="preserve">\n <g id="schematic">\n')
_SCHEM_BODY = ('  <polygon fill="#FFFFFF" stroke="#000000" stroke-width="0.9" stroke-linecap="round" '
               'points="14.75,14.76 29.15,14.76 43.55,14.76 43.55,7.56 43.55,0.36 14.75,0.36 '
               '14.75,7.56"/>\n')
_PINS = (("connector0", "1", "0.35", "7.56", "14.75", "7.56", "6.86", "6.51"),
         ("connector1", "2", "57.951", "7.56", "43.55", "7.56", "50.06", "6.51"))


def _pins_svg():
    s = ""
    for cid, name, x1, y1, x2, y2, tx, ty in _PINS:
        s += ('  <line class="pin" id="%spin" connectorname="%s" fill="none" stroke="#787878" '
              'stroke-width="0.75" stroke-linecap="round" x1="%s" y1="%s" x2="%s" y2="%s"/>\n'
              % (cid, name, x1, y1, x2, y2))
        s += ('  <rect class="terminal" id="%sterminal" x="%s" y="%s" width="0.0001" '
              'height="0.0001" stroke="none" stroke-width="0" fill="none"/>\n' % (cid, x1, y1))
        s += ('  <text transform="matrix(1 0 0 1 %s %s)" fill="#8C8C8C" '
              'font-family="DroidSans" font-size="2.5">%s</text>\n' % (tx, ty, name))
    return s


def _segs(seg):
    s = ""
    for x1, y1, x2, y2 in seg:
        s += ('  <line fill="none" stroke="#000000" stroke-width="0.5" stroke-linecap="round" '
              'x1="%s" y1="%s" x2="%s" y2="%s"/>\n' % (x1, y1, x2, y2))
    return s


def schematic_tvs():
    """**双向 TVS** 符号（脚 `1` / `2` **不分极性** ✓）

    画法：两只三角形**尖对尖**（中间共用一条 Z 形阴极条）——
    这是双向 TVS / 双向稳压管的写法 ✓（单向那颗才是"一个三角 + 一条 Z 条"）
    ★ 为什么用**双向**（2026-12-14 ✓）：台架接线时**插反了也不会把 5 V 短到地** ✓；
      ESD 有正有负 ⇒ 双向本来就合适（漏电 nA 级、结电容比单向略大，直流侧无所谓）✓
    """
    seg = [("14.75", "7.56", "22.02", "7.56"),        # 脚1 → 左三角
           ("22.02", "4.68", "22.02", "10.44"),       # 左三角底边
           ("22.02", "4.68", "26.20", "7.56"),        # 左三角（尖朝右）
           ("22.02", "10.44", "26.20", "7.56"),
           ("26.20", "4.68", "26.20", "10.44"),       # 中间阴极条（共用）
           ("26.20", "4.68", "28.30", "2.90"),        # Z 形上折
           ("26.20", "10.44", "24.10", "12.22"),      # Z 形下折
           ("31.08", "4.68", "31.08", "10.44"),       # 右三角底边
           ("31.08", "4.68", "26.20", "7.56"),        # 右三角（尖朝左）
           ("31.08", "10.44", "26.20", "7.56"),
           ("31.08", "7.56", "43.55", "7.56")]        # 右三角 → 脚2
    return _SCHEM_HEAD + _SCHEM_BODY + _segs(seg) + _pins_svg() + " </g>\n</svg>\n"


# ───────────────────────── fzp ─────────────────────────
def fzp_xml(spec):
    conns = []
    cname = spec.get("conn_name", CONN_NAME)
    for cid, cx in sorted(PAD_X.items()):
        conns.append(
            '  <connector id="%s" name="%s" type="male">\n'
            '   <description>Carrier hole %s at %.4f, %.1f (%s)</description>\n'
            '   <views>\n'
            '    <breadboardView><p layer="breadboard" svgId="%spin"/></breadboardView>\n'
            '    <schematicView><p layer="schematic" svgId="%spin" '
            'terminalId="%sterminal"/></schematicView>\n'
            '    <pcbView><p layer="copper1" svgId="%spin"/></pcbView>\n'
            '   </views>\n'
            '  </connector>\n' % (cid, cname[cid], PAD_NAME[cid], cx, PAD_Y, cname[cid],
                                   cid, cid, cid, cid))
    tags = "".join("<tag>%s</tag>" % t for t in spec["tags"])
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="0.9.9b" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>%s</title>\n'
        ' <label>%s</label>\n'
        ' <date>%s</date>\n'
        ' <tags>%s</tags>\n'
        ' <properties>\n'
        '  <property name="family">%s</property>\n'
        '  <property name="package">TVS on 2.54 mm 2-pad carrier</property>\n'
        '  <property name="part number">%s</property>\n'
        '  <property name="silk">%s</property>\n'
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
        '   </layers>\n'
        '  </pcbView>\n'
        ' </views>\n'
        ' <connectors>\n'
        '%s'
        ' </connectors>\n'
        '</module>\n'
        % (spec["part_id"], spec["title"], spec["label"], spec["date"], tags,
           spec["family"], spec.get("mpn", spec["part_id"]), spec["silk"],
           spec["description"],
           spec["part_id"], spec["part_id"], spec["part_id"], spec["part_id"],
           "".join(conns)))


def build(part_dir, spec):
    pid = spec["part_id"]
    files = {
        "svg.breadboard.%s_breadboard.svg" % pid: breadboard_svg(spec["silk"]),
        "svg.icon.%s_icon.svg" % pid: icon_svg(spec["mark"]),
        "svg.pcb.%s_pcb.svg" % pid: pcb_svg(),
        "svg.schematic.%s_schematic.svg" % pid: spec["schematic"](),
        "part.%s.fzp" % pid: fzp_xml(spec),
    }
    for name, content in files.items():
        with open(os.path.join(part_dir, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("wrote", name)

    fzpz_dir = os.path.abspath(os.path.join(part_dir, "..", "..", "fzpz"))
    os.makedirs(fzpz_dir, exist_ok=True)
    path = os.path.join(fzpz_dir, "%s.fzpz" % pid)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in files:
            z.write(os.path.join(part_dir, name), arcname=name)
    print("wrote", path)
