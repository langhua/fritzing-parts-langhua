# -*- coding: utf-8 -*-
r"""**`TVS on 2-pin 2.54 mm header` 的模板**（2026-12-14 ✓）

一个件 = **2 针 2.54 mm 排针**（黑塑料体 5.08 × 2.54 mm，两针相距 **100 mil**）
＋ **针顶上横焊一颗 SOD-323（在两根针的顶端跨过去）** ⇒ 插进面包板时**两根针就是那两个孔** ✓
（用户 2026-12-14 实拍的做法；之前画成"5.08 × 2.54 小载板"，两者电气完全等价 ——
 现在按实物画 ✓）

★ 为什么不能用 `ada7510.py`（7.5 × 10 mm 三孔）✗：
  · 它**一排三个孔**，而我们要塞的位置（Y 轨 ↔ Z 轨、`J1` 的 5V/GND 两列、`SWIO` 与 GND）
    **只有相邻两个孔**（100 mil）⇒ 第三个孔无处可插 ✗

★ 尺寸为什么是 **5.08 × 2.54 mm**（不是更高）：
  · 本体在俯视图里**只占一行**（±4.5 sketch 单位 = 半个孔距）⇒ 插进去不会盖住上下两排孔 ✓
    （7.62 mm 高会盖住 2–3 排 ⇒ `audit_layout` ④ 报警 ✗）

★ 极性：**双向 ESD 管（`PESD5V0S1BA`）⇒ 脚 `1` / `2` 不分极性** ✓
  （实物上的阴极带是封装自带的，双向件不用管它）

坐标口径与 `ada7510.py` 同源：单位 = 0.001 in；孔（针）心 `y = 50`、`x = 50 / 150`（= 100 mil）。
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

# SOD-323 本体（骑在两根针中间、焊在针顶 ✓）
BODY = (78.0, 26.0, 122.0, 74.0)     # x0,y0,x1,y1


# ───────────────────────── 面包板视图 ─────────────────────────
def breadboard_svg(silk):
    """**2 针 2.54 mm 排针 ＋ 针顶上焊一颗 SOD-323**（用户 2026-12-14 实拍的样子 ✓）

    俯视图（Fritzing 面包板视图就是这个视角）：
      · 黑色塑料体 5.08 × 2.54 mm（= 整块画布）＋ 中间那道断针用的凹槽
      · 两根针的**顶面**（0.64 mm 见方，镀金）落在两个孔心 `(50,50)` / `(150,50)` 上
        ⇒ 插进面包板时**针就落在这两个孔** ✓
      · SOD-323 横跨两针、**焊在针顶**：暗色本体 ＋ 阴极带 ＋ 两端锡点
    整体包围盒仍是 200 × 100 单位（±4.5 sketch 单位 = 半个孔距）
    ⇒ 插进去**只占自己那一行**，不会盖住上下相邻两排孔 ✓
    """
    s = '<?xml version="1.0" encoding="utf-8"?>\n'
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="5.08mm" height="2.54mm" '
          'viewBox="0 0 %.4f %.4f">\n' % (W, H))
    s += ' <g id="breadboard">\n'
    # 塑料体
    s += ('  <rect x="2" y="2" width="%.1f" height="%.1f" rx="7" ry="7" fill="#1b1b1b" '
          'stroke="#000000" stroke-width="3"/>\n' % (W - 4, H - 4))
    # 中间的断针凹槽
    s += ('  <line x1="100" y1="8" x2="100" y2="92" stroke="#333333" '
          'stroke-width="4" stroke-linecap="round"/>\n')
    # 两根针的顶面（0.64 mm = 25 单位见方）
    for cid, cx in sorted(PAD_X.items()):
        s += ('  <rect x="%.1f" y="%.1f" width="25" height="25" fill="#d9b64a" '
              'stroke="#8a6d00" stroke-width="3"/>\n' % (cx - 12.5, PAD_Y - 12.5))
    # SOD-323：两端锡点（从针顶跨到本体）＋ 本体 ＋ 阴极带
    x0, y0, x1, y1 = BODY
    for pinx, bx in ((PAD_X["connector0"], x0), (PAD_X["connector1"], x1)):
        s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="16" fill="#cfcfcf" '
              'stroke="#9a9a9a" stroke-width="2"/>\n'
              % (min(pinx, bx), PAD_Y - 8, abs(bx - pinx)))
    s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="6" ry="6" fill="#262626" '
          'stroke="#0b0b0b" stroke-width="3"/>\n' % (x0, y0, x1 - x0, y1 - y0))
    s += ('  <rect x="%.1f" y="%.1f" width="13" height="%.1f" fill="#c8c8c8" '
          'stroke="none"/>\n' % (x0 + 4, y0 + 4, (y1 - y0) - 8))
    # 丝印：脚号（上）＋ 件名（下）
    for cid, cx in sorted(PAD_X.items()):
        s += ('  <text x="%.1f" y="23" font-family="OCRA" font-size="20" fill="#e8e8e8" '
              'text-anchor="middle" stroke="none">%s</text>\n' % (cx, PAD_NAME[cid]))
    s += ('  <text x="100" y="95" font-family="OCRA" font-size="16" fill="#9e9e9e" '
          'text-anchor="middle" stroke="none">%s</text>\n' % silk)
    # 连接器（孔心 = 针的位置 ✓）
    for cid, cx in sorted(PAD_X.items()):
        s += ('  <circle id="%spin" connectorname="%s" cx="%.1f" cy="%.1f" r="%.1f" '
              'fill="none" stroke="#f7bf13" stroke-width="2"/>\n'
              % (cid, PAD_NAME[cid], cx, PAD_Y, 15.0))
    s += ' </g>\n</svg>\n'
    return s


# ───────────────────────── icon ─────────────────────────
def icon_svg(mark):
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n')
    s += '  <g id="breadboard">\n'
    # 排针塑料体（黑）＋ 两根针的顶面 ＋ 针顶上那颗 SOD-323
    s += ('    <rect x="8" y="2" width="16" height="28" rx="2" ry="2" fill="#1b1b1b" '
          'stroke="#000000" stroke-width="0.8"/>\n')
    for cy in (7.0, 25.0):
        s += ('    <rect x="13" y="%.1f" width="6" height="6" fill="#d9b64a" '
              'stroke="#8a6d00" stroke-width="0.5"/>\n' % (cy - 3))
    s += '    <rect x="11.5" y="12" width="9" height="8" rx="1" fill="#262626"/>\n'
    s += '    <rect x="12" y="12.6" width="2.2" height="6.8" fill="#c8c8c8"/>\n'
    s += ('    <text x="17" y="18.6" font-family="OCRA" font-size="4" fill="#bdbdbd" '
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
          '    <circle cx="127" cy="127" r="30" '
          'style="fill:none;stroke:#ffffff;stroke-width:10;stroke-opacity:1"/>\n'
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
