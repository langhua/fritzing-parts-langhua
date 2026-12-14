# -*- coding: utf-8 -*-
r"""**`SOT-23 on 7.5 × 10 mm carrier` 家族的共用模板**（2026-12-14 起 ✓）

一个件 = 转接小板（绿板 ＋ 3 个 2.54 mm 过孔）＋ 板上已焊的一颗 SOT-23 器件（画在丝印层 ✓）。
几何、过孔、焊盘、fzp 结构**只在这里定义一次** ✓，各部件目录只留一个薄的 `gen_part.py`。

★ 已用它生成的件：
  · `BAT54C-Ada7510` —— 双管**共阴**肖特基（丝印 `KL3`）：1=A1、2=A2、3=K ✓
  · `PMOS-Ada7510` —— **通用 P 沟道 MOS**（原理图沿用 Fritzing 核心件）：1=G、2=S、3=D ✓

★ **不做"理想二极管"同款** ✗（2026-12-14 用户定 ✓）：库里的 `CH213K` 那件**面包板视图本身
  就是 2.54 mm 插件**（SOT-23 本体 ＋ 三个过孔焊盘），原理图也是现成的理想二极管符号 ⇒
  直接用它，别再另做一颗「焊死在转接板上」的整体件 ✓（我先前做的 `IdealDiode-Ada7510` 已删）。

★ 为什么要有这两个件（2026-12-14 ✓，见 `AuroraTessellation-NFC/hardware/pixel/README.md` §七十一.7/§8b）：
  · `BAT54C`：一颗同时把 `RC` 与 `BR+` 钳到 5 V（`BAT54` 只有一个二极管 ✗、`BAT54S` 是串联 ✗）；
  · `AO3401`：电源入口的理想二极管（S=电源、D=板内 5V、G→100 kΩ→GND），
    ⚠ **这条 2026-12-14 复核后已作废** ✗：P-MOS 体二极管是 D→S，且拔电时 `Vgs` 反而让沟道导通
    ⇒ 一个栅极电阻挡不住倒灌；防倒灌改用 `CH213K`（3 脚理想二极管，见上）。

★★ 坐标口径（与 `SOT23-Adapter-7510` / `BAT54-Ada7510` / `BAT54S-Ada7510` 同源 ✓）：
    单位 = 0.001 in；板 295.2756 × 393.7008（= 7.5 × 10 mm）；过孔圆心 y = 50，
    x = 47.6378（丝印 `1`）/ 147.6378（`3`）/ 247.6378（`2`）⇒ **左→右 = 1 3 2** ✓（实物丝印就这样）
"""
import os
import zipfile

# ── 几何（与 SOT23-Adapter-7510 完全一致 ✓）──
W, H = 295.2756, 393.7008
PAD_Y = 50.0
PAD_X = {"connector0": 47.6378,       # 左  = 丝印 `1`
         "connector2": 147.6378,      # 中  = 丝印 `3`
         "connector1": 247.6378}      # 右  = 丝印 `2`
PAD_NAME = {"connector0": "1", "connector1": "2", "connector2": "3"}
R_OUT, R_HOLE = 32.0, 14.0

# 连接器**名**（fzp 里 `name=`）默认 = 丝印编号；需要 G/S/D 这类功能名时由 spec 覆盖 ✓
CONN_NAME = dict(PAD_NAME)

# SOT-23 三块 SMD 焊盘（上二下一 ✓）
SMD = ((110.3, 290.0), (185.0, 290.0), (147.6378, 212.0))


# ───────────────────────── 面包板视图 ─────────────────────────
def breadboard_svg(silk):
    s = '<?xml version="1.0" encoding="utf-8"?>\n'
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="7.5mm" height="10mm" '
          'viewBox="0 0 %.4f %.4f">\n' % (W, H))
    s += ' <g id="breadboard">\n'
    s += ('  <rect x="0" y="0" width="%.4f" height="%.4f" fill="#00aa44" '
          'stroke="#00772f" stroke-width="3"/>\n' % (W, H))
    for cx, cy, hx in ((110.3, 290.0, 47.6378), (185.0, 290.0, 247.6378),
                       (147.6378, 212.0, 147.6378)):
        s += ('  <path d="M %.1f,%.1f L %.1f,%.1f L %.1f,%.1f" fill="none" stroke="#0a9b46" '
              'stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>\n'
              % (cx, cy, hx, (cy + 84) / 2.0, hx, 84.0))
    for cx, cy in SMD:
        s += ('  <rect x="%.1f" y="%.1f" width="44" height="46" rx="4" fill="#c9c9c9" '
              'stroke="#8c8c8c" stroke-width="2"/>\n' % (cx - 22, cy - 23))
    # SOT-23 本体（黑）＋ 极性点 ＋ 丝印标记（缩放让三条腿压住三块焊盘 ✓）
    K, TX, TY = 8.893, 5.36, 109.7
    s += '  <g transform="translate(%.3f,%.3f) scale(%.4f)">\n' % (TX, TY, K)
    s += ('   <rect x="8" y="11.8" width="16" height="7.2" rx="1" ry="1" fill="#303030" '
          'stroke="none"/>\n')
    s += '   <circle cx="11.8" cy="17.6" r="0.8" fill="#c0c0c0" stroke="none"/>\n'
    s += ('   <text x="16.5" y="17.2" font-family="sans-serif" font-size="4.2" '
          'font-weight="bold" fill="#c0c0c0" text-anchor="middle">%s</text>\n' % silk)
    s += '   <rect x="10.6" y="19.0" width="2.4" height="2.4" fill="#8d8c8c"/>\n'
    s += '   <rect x="19.0" y="19.0" width="2.4" height="2.4" fill="#8d8c8c"/>\n'
    s += '   <rect x="14.8" y="9.4" width="2.4" height="2.4" fill="#8d8c8c"/>\n'
    s += '  </g>\n'
    for cid, cx in sorted(PAD_X.items()):
        s += ('  <text x="%.1f" y="132" font-family="OCRA" font-size="52" fill="#ffffff" '
              'text-anchor="middle" stroke="none">%s</text>\n' % (cx, PAD_NAME[cid]))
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
    s += ('    <rect x="9" y="3" width="14" height="26" rx="1" ry="1" fill="#00aa44" '
          'stroke="#00772f" stroke-width="0.8"/>\n')
    for cx in (12.0, 16.0, 20.0):
        s += '    <circle cx="%.1f" cy="26" r="1.7" fill="#f7bf13"/>\n' % cx
    s += '    <rect x="13" y="8" width="6" height="8" rx="0.8" fill="#1b1b1b"/>\n'
    s += ('    <text x="16" y="14" font-family="OCRA" font-size="4.4" fill="#e8e8e8" '
          'text-anchor="middle">%s</text>\n' % mark)
    s += '  </g>\n</svg>\n'
    return s


# ───────────────────────── PCB ─────────────────────────
def pcb_svg():
    s = ('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="3.0mm" height="2.9mm" '
         'viewBox="0 0 300 290" id="svg2">\n')
    s += ('  <g id="copper1">\n'
          '    <rect width="80" height="90" x="15" y="200" id="connector0pin" '
          'style="fill:#f7bf13;fill-opacity:1;stroke:none"/>\n'
          '    <rect width="80" height="90" x="205" y="200" id="connector1pin" '
          'style="fill:#f7bf13;fill-opacity:1;stroke:none"/>\n'
          '    <rect width="80" height="90" x="110" y="0" id="connector2pin" '
          'style="fill:#f7bf13;fill-opacity:1;stroke:none"/>\n'
          '  </g>\n')
    s += ('  <g id="silkscreen">\n'
          '    <rect width="290" height="90" x="5" y="100" '
          'style="fill:none;stroke:#ffffff;stroke-width:10;stroke-opacity:1"/>\n'
          '    <circle cx="55" cy="195" r="10" '
          'style="fill:#ffffff;fill-opacity:1;stroke:none"/>\n'
          '  </g>\n')
    s += '</svg>\n'
    return s


# ───────────────────────── 原理图符号 ─────────────────────────
_SCHEM_HEAD = ('<?xml version="1.0" encoding="utf-8"?>\n'
               '<svg version="1.1" xmlns="http://www.w3.org/2000/svg" x="0px" y="0px" '
               'width="0.6477778in" height="0.3278889in" viewBox="0 0 58.3 29.51" '
               'xml:space="preserve">\n <g id="schematic">\n')
_SCHEM_BODY = ('  <polygon fill="#FFFFFF" stroke="#000000" stroke-width="0.9" stroke-linecap="round" '
               'points="14.75,14.76 29.15,14.76 43.55,14.76 43.55,7.56 43.55,0.36 14.75,0.36 '
               '14.75,7.56"/>\n')
_PINS = (("connector0", "1", "0.35", "7.56", "14.75", "7.56", "6.86", "6.51"),
         ("connector1", "2", "57.951", "7.56", "43.55", "7.56", "50.06", "6.51"),
         ("connector2", "3", "29.15", "29.159", "29.15", "14.76", "26.0", "27.8"))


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


def schematic_dual_diode():
    """**双管共阴**肖特基符号（= `BAT54C`）：脚 1=A1、脚 2=A2、脚 3=K（共用阴极）✓

    ★★ 2026-12-14 修正（用户指正 ✓）：**不能照抄 `BAT54S` 那张图** ✗ ——
      那张是**串联**（`A1→K1=A2→K2`）：左管阴极在中间，**右管阴极却在脚 2** ✗。
      本图是**共阴**：两只的**阴极条都朝中间**，中间节点经竖线接到脚 3 ✓
        · 左管：阳极竖边 `x=19.07`（接脚 1）、尖端＋阴极条 `x=24.11`
        · 右管：阳极竖边 `x=39.23`（接脚 2）、尖端＋阴极条 `x=34.19`
        · 两条阴极各出一条线到 `x=29.15`，再竖下到脚 3（`y=14.76 → 29.159`）✓
    """
    seg = [
        ("14.75", "7.56", "19.07", "7.56"),          # 脚1 → 阳极竖边
        ("19.07", "4.68", "19.07", "10.44"),         # 阳极竖边（左管）
        ("19.07", "4.68", "24.11", "7.56"),          # 三角（尖朝右）
        ("19.07", "10.44", "24.11", "7.56"),
        ("24.11", "4.68", "24.11", "10.44"),         # 阴极条（左管）
        ("24.11", "7.56", "29.15", "7.56"),          # 阴极 → 中间节点
        ("43.55", "7.56", "39.23", "7.56"),          # 脚2 → 阳极竖边
        ("39.23", "4.68", "39.23", "10.44"),         # 阳极竖边（右管）
        ("39.23", "4.68", "34.19", "7.56"),          # 三角（尖朝左 ⇒ 朝中间）
        ("39.23", "10.44", "34.19", "7.56"),
        ("34.19", "4.68", "34.19", "10.44"),         # 阴极条（右管）
        ("34.19", "7.56", "29.15", "7.56"),          # 阴极 → 中间节点
        ("29.15", "14.76", "29.15", "7.56")]         # 中间节点 → 脚 3
    return _SCHEM_HEAD + _SCHEM_BODY + _segs(seg) + _pins_svg() + " </g>\n</svg>\n"


def schematic_pmos():
    """**P 沟道 MOS** 符号（= `AO3401`）：脚 1=G（左）、脚 2=S（右）、脚 3=D（下中）✓

    ★ 2026-12-14 修正（自查 ✓）：`S` 走**上支路 → 右**、`D` 走**下支路 → 下中**，
      两条竖线在 `x=26` 上**错开**（S 在 `y=4.6..7.56`、D 在 `y=10.6..13.6`）
      ⇒ **不会把 D 与 S 画成一条线（第一版就短路过 ✗）**。
    """
    seg = [("14.75", "7.56", "19.60", "7.56"),          # 栅极引线
           ("19.60", "3.60", "19.60", "11.60"),          # 栅极板
           ("21.80", "3.60", "21.80", "11.60"),          # 沟道
           ("21.80", "4.60", "26.00", "4.60"),           # S：上支路
           ("26.00", "4.60", "26.00", "7.56"),
           ("26.00", "7.56", "43.55", "7.56"),
           ("21.80", "10.60", "26.00", "10.60"),         # D：下支路
           ("26.00", "10.60", "26.00", "13.60"),
           ("26.00", "13.60", "29.15", "13.60"),
           ("29.15", "13.60", "29.15", "14.76")]
    s = _SCHEM_HEAD + _SCHEM_BODY + _segs(seg)
    # P 沟道箭头：**由沟道朝外**（画在 S 支路上 ✓）
    s += ('  <polygon fill="#000000" stroke="none" '
          'points="23.10,3.70 23.10,5.50 24.50,4.60"/>\n')
    return s + _pins_svg() + " </g>\n</svg>\n"


# ───────────────────────── fzp ─────────────────────────
def fzp_xml(spec):
    conns = []
    cname = spec.get("conn_name", CONN_NAME)
    for cid, cx in sorted(PAD_X.items()):
        conns.append(
            '  <connector id="%s" name="%s" type="male">\n'
            '   <description>Header hole %s at %.4f, %.1f (%s)</description>\n'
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
        '  <property name="package">SOT-23 on 7.5 x 10 mm carrier</property>\n'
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
           spec["family"], spec["part_id"], spec["silk"], spec["description"],
           spec["part_id"], spec["part_id"], spec["part_id"], spec["part_id"],
           "".join(conns)))


def build(part_dir, spec):
    """按 spec 生成 4 个 svg ＋ fzp ＋ `fzpz/` 里的装箱 ✓"""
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
