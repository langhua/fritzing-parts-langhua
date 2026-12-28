# -*- coding: utf-8 -*-
r"""Generate **`TPD4E05U06`** —— TI 4 路 ESD / TVS 阵列（**USON-10 / DQA**，2.5 x 1.0 mm，0.5 mm 间距）。

★ 为什么是它：像素台架的 ESD 加固原本用 **4 颗 `PESD5V0S1BA`（SOD-323 单管）**；
  上 PCB 版时换成这一颗 **4 路阵列**（1 颗顶 4 颗，且 Cj 只有 0.5 pF / 漏电 10 nA）——
  选型对照见 `AuroraTessellation-NFC/hardware/pixel/README.md` §9e（15 个候选里排第一：
  4 路**纯共地**、VRWM 5.5 V、+/-12 kV 接触 / +/-15 kV 空气、USON-10 2.5 x 1.0、立创 C138714）。

★ **没有面包板视图**（用户 2026-12-15 定 ✓）：USON-10 是 0.5 mm 间距的无引脚封装，
  插不进面包板 ⇒ 台架上仍用 **4 颗 `PESD5V0S1BA`（经 `TVS-Ada2P` 载体）**；本件只在原理图 / PCB 用 ✓。

★ 引脚（手册 DQA 封装；4 个 I/O 谁接哪条线都行 —— 每路都是"对 GND 的双向钳位"）：
    1 = D1+   2 = D1-   3 = GND   4 = D2+   5 = D2-
    6, 7, 9, 10 = NC（无内部连接；手册说**可悬空、也可接地**，供直通布线用）   8 = GND
  · **3 与 8 两个 GND 焊盘加宽（0.4 mm）**，其余 8 个 I/O 是 0.2 mm ✓（手册 land pattern）
  · 焊盘长 0.565 mm、两排中心距 0.835 mm、间距 0.5 mm ✓（手册 land pattern）
  · 手册要求"**尽量靠近连接器放置**"、"**无需串阻**" ✓
  · 关键参数：VRWM 5.5 V；ILEAK 0.01 nA typ / **10 nA max @ VIO 2.5 V**；Cj 0.5 pF typ；
    钳位 10 V @ 1 A TLP、14 V @ 5 A TLP；IEC 61000-4-2 +/-12 kV 接触 / +/-15 kV 空气

★ NC 脚怎么进件：做成**只在 pcbView 出现的 connector**（`NC`，4 个）—— 原理图符号里不画，
  PCB 上有焊盘、可以拉线接地 ✓（AGENTS §3 允许"板级专用连接器"，`schem_check` 只看原理图 ✓）。

★ 原理图脚序（`schem_check` ④ 要求沿框逆时针**递增**）：
    左(上→下) = 1(D1+) 2(D1-) 3(GND) 4(D2+)　→　右(下→上) = 5(D2-) 8(GND)
  即"脚号沿封装逆时针排"，与实物一致 ✓（左列 4 个、右列 2 个，5 与 4 同一行 ⇒ D2 对左右相对 ✓）。

★ **2026-12-28：不再声明 `<bus id="GND">connector2+connector7</bus>`**（原来那两个 GND 脚并成同一 bus）——
  布线器 `contract_same_bus` 把同一 bus 的脚**折成一个节点** ⇒ 只布一只、另一只的盘还当障碍，
  0.5 mm 脚距上把出口封成口袋（节点板 v200 实测）。两块 GND 焊盘现在都要**物理铜连通** ✓
  （原理图/网表不变：两脚仍是同一张 `GND` 网）。
"""
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PART_ID = "TPD4E05U06"
PCB_SVG = "svg.pcb.%s_pcb.svg" % PART_ID
SCHEM_SVG = "svg.schematic.%s_schematic.svg" % PART_ID
ICON_SVG = "svg.icon.%s_icon.svg" % PART_ID
FZP = "part.%s.fzp" % PART_ID
FZPZ = "%s.fzpz" % PART_ID

# ── 引脚表（connector 号 = 脚号 - 1）────────────────────────────────────────
#   (connector 号, 脚号, 名字, 说明)
PINS = [
    (0, "1", "D1+", "pin 1 - channel 1 I/O (clamps to GND)"),
    (1, "2", "D1-", "pin 2 - channel 1 I/O (clamps to GND)"),
    (2, "3", "GND", "pin 3 - GND (wider 0.4 mm land)"),
    (3, "4", "D2+", "pin 4 - channel 2 I/O (clamps to GND)"),
    (4, "5", "D2-", "pin 5 - channel 2 I/O (clamps to GND)"),
    (5, "6", "NC", "pin 6 - NC (no internal connection; PCB pad only - leave open or tie to GND)"),
    (6, "7", "NC", "pin 7 - NC (no internal connection; PCB pad only - leave open or tie to GND)"),
    (7, "8", "GND", "pin 8 - GND (wider 0.4 mm land)"),
    (8, "9", "NC", "pin 9 - NC (no internal connection; PCB pad only - leave open or tie to GND)"),
    (9, "10", "NC", "pin 10 - NC (no internal connection; PCB pad only - leave open or tie to GND)"),
]

# ── PCB land pattern（mm，中心对称）────────────────────────────────────────
#   (connector 号, x 中心, 行: +1 = 下排(脚 1..5), -1 = 上排(脚 10..6), 焊盘宽)
PAD_W = 0.2          # 8 个 I/O
PAD_W_GND = 0.4      # 脚 3 / 8（手册：加宽的地焊盘）
PAD_L = 0.565        # 焊盘长
ROW_C = 0.4175       # 两排中心距 0.835 mm ⇒ 各偏 0.4175
PADS = [
    (0, -1.0, +1, PAD_W), (1, -0.5, +1, PAD_W), (2, 0.0, +1, PAD_W_GND),
    (3, 0.5, +1, PAD_W), (4, 1.0, +1, PAD_W),
    (5, 1.0, -1, PAD_W), (6, 0.5, -1, PAD_W), (7, 0.0, -1, PAD_W_GND),
    (8, -0.5, -1, PAD_W), (9, -1.0, -1, PAD_W),
]

# ── 原理图（同 `SY8089` 的方框口径：1 单位 = 1/1000 in，字号 35）──────────────
BOX_X0, BOX_Y0, BOX_X1, BOX_Y1 = 340.0, 200.0, 1060.0, 760.0
PIN_OUT_L, PIN_OUT_R = 210.0, 1190.0
FS = 35
#   有原理图脚的 6 个：(connector 号, 脚号, 名字, 侧, 引线 y)
SCHEM_PINS = [
    (0, "1", "D1+", "left", 330.0),
    (1, "2", "D1-", "left", 430.0),
    (2, "3", "GND", "left", 530.0),
    (3, "4", "D2+", "left", 630.0),
    (4, "5", "D2-", "right", 630.0),
    (7, "8", "GND", "right", 430.0),
]

DESCRIPTION = (
    "TPD4E05U06 (TI, order code TPD4E05U06DQAR): 4-channel unidirectional ESD / surge "
    "clamp array in USON-10 (DQA, 2.5 x 1.0 mm, 0.5 mm pitch). Every channel is a "
    "bidirectional clamp from its I/O pin to GND, so any of the 4 I/O pins can be used "
    "for any line.\n"
    "Key data: VRWM 5.5 V; ILEAK 0.01 nA typ / 10 nA max at VIO 2.5 V; Cj 0.5 pF typ; "
    "clamping 10 V @ 1 A TLP and 14 V @ 5 A TLP; IEC 61000-4-2 +/-12 kV contact, "
    "+/-15 kV air gap. LCSC C138714. No series resistor required; place it as close to "
    "the connector as possible.\n"
    "Pins: 1 = D1+, 2 = D1-, 3 = GND, 4 = D2+, 5 = D2-, 6/7/9/10 = NC (no internal "
    "connection - leave open, or tie to GND for straight-through routing), 8 = GND. "
    "Pins 3 and 8 have wider (0.4 mm) lands.\n"
    "No breadboard view: USON-10 is a 0.5 mm-pitch leadless package and cannot be "
    "plugged into a breadboard - on the breadboard use four PESD5V0S1BA (part TVS-Ada2P) "
    "instead. Pins 6/7/9/10 exist only on the PCB view.")


# ---------------------------------------------------------------- icon view
def icon_svg():
    """32x32 顶视：USON-10 本体（2.5 x 1.0 mm，暗色）＋ 两排 10 个焊盘 ＋ pin 1 点。"""
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n'
         '  <g id="breadboard">\n'
         '    <rect x="7" y="12.6" width="18" height="6.8" rx="0.7" ry="0.7" fill="#303030" stroke="none"/>\n')
    for _cid, xc, row, w in PADS:
        y = 19.4 if row > 0 else 10.0
        ix, iw = 16.0 + xc * 7.2, 5.0 * w + 0.6     # mm -> 图标里的像素（0.2 -> 1.6 / 0.4 -> 2.6）
        s += ('    <rect x="%.2f" y="%.2f" width="%.2f" height="2.6" fill="#8d8c8c" stroke="none"/>\n'
              % (ix - iw / 2, y, iw))
    s += ('    <circle cx="9.2" cy="17.8" r="0.65" fill="#c0c0c0" stroke="none"/>\n'
          '  </g>\n</svg>\n')
    return s


# ---------------------------------------------------------------- PCB view
def pcb_svg():
    """USON-10（DQA）land pattern：10 个 0.2/0.4 mm 宽 x 0.565 mm 长的焊盘、
    间距 0.5 mm、两排中心距 0.835 mm；丝印 = 本体两端的竖线 ＋ pin 1 点。"""
    s = ('<?xml version="1.0" encoding="utf-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="3.00mm" height="2.20mm" '
         'viewBox="-1.50 -1.10 3.00 2.20">\n')
    s += ' <g id="copper1">\n'
    for cid, xc, row, w in PADS:
        y = row * ROW_C - PAD_L / 2
        s += ('  <rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" id="connector%dpin" '
              'style="fill:#f7bf13;fill-opacity:1;stroke:none"/>\n'
              % (xc - w / 2, y, w, PAD_L, cid))
    s += ' </g>\n'
    s += ' <g id="silkscreen">\n'
    # 本体两端（2.5 mm 长 ⇒ 端面 x = +/-1.25；丝印退到 1.32，避开焊盘）
    s += '  <line x1="-1.32" y1="-0.5" x2="-1.32" y2="0.5" stroke="#FFFFFF" stroke-width="0.08"/>\n'
    s += '  <line x1="1.32" y1="-0.5" x2="1.32" y2="0.5" stroke="#FFFFFF" stroke-width="0.08"/>\n'
    # pin 1 点（1 号焊盘外侧）
    s += '  <circle cx="-1.0" cy="0.88" r="0.11" fill="#FFFFFF" stroke="none"/>\n'
    s += ' </g>\n</svg>\n'
    return s


# ---------------------------------------------------------- schematic view
def schematic_svg():
    """方框符号：左 1/2/3/4、右（下→上）5/8；NC 脚不画（只在 PCB 出现）。"""
    s = ('<?xml version="1.0" encoding="utf-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="0.990000in" height="0.590000in" '
         'viewBox="205 190 990 590">\n'
         ' <g id="schematic">\n')
    s += ('  <rect class="interior rect" x="%g" y="%g" width="%g" height="%g" fill="#FFFFFF" '
          'stroke="#787878" stroke-width="5"/>\n'
          % (BOX_X0, BOX_Y0, BOX_X1 - BOX_X0, BOX_Y1 - BOX_Y0))
    for cid, num, name, side, y in SCHEM_PINS:
        if side == "left":
            xa, xo, xt = BOX_X0, PIN_OUT_L, (BOX_X0 + PIN_OUT_L) / 2
            nx, anchor, tx = xt, "middle", BOX_X0 + FS + 2.5
            anchor_name = "start"
        else:
            xa, xo, xt = BOX_X1, PIN_OUT_R, (BOX_X1 + PIN_OUT_R) / 2
            nx, anchor, tx = xt, "middle", BOX_X1 - FS - 2.5
            anchor_name = "end"
        s += ('  <line class="pin" id="connector%dpin" connectorname="%s" x1="%g" y1="%g" '
              'x2="%g" y2="%g" stroke="#000000" stroke-width="5"/>\n'
              % (cid, name, xa, y, xo, y))
        s += ('  <rect id="connector%dterminal" x="%g" y="%g" width="22" height="22" '
              'fill="none"/>\n' % (cid, xo - 11, y - 11))
        s += ('  <text x="%g" y="%g" font-size="%d" fill="#000000" text-anchor="%s" '
              'font-family="DroidSans">%s</text>\n' % (nx, y - 24, FS, anchor, num))
        s += ('  <text x="%g" y="%g" font-size="%d" fill="#000000" text-anchor="%s" '
              'font-family="DroidSans">%s</text>\n' % (tx, y + 12, FS, anchor_name, name))
    s += ('  <text x="700" y="500" font-size="60" fill="#000000" text-anchor="middle" '
          'font-family="DroidSans">%s</text>\n' % PART_ID)
    s += ' </g>\n</svg>\n'
    return s


# ------------------------------------------------------------------ .fzp
def fzp_xml():
    in_schematic = {cid for cid, _n, _nm, _s, _y in SCHEM_PINS}
    conns = []
    for cid, num, name, desc in PINS:
        c = "connector%d" % cid
        v = []
        if cid in in_schematic:
            v.append('    <schematicView><p layer="schematic" svgId="%spin" '
                     'terminalId="%sterminal"/></schematicView>\n' % (c, c))
        v.append('    <pcbView><p layer="copper1" svgId="%spin"/></pcbView>\n' % c)
        conns.append('  <connector id="%s" name="%s" type="male">\n'
                     '   <description>%s</description>\n'
                     '   <views>\n%s   </views>\n'
                     '  </connector>\n' % (c, name, desc, "".join(v)))
    # ★ 两个 GND 脚**不写 `<bus>`**（2026-12-28 ✓）：一写就按"同 bus 同节点"折叠 ⇒
    #   布线器只布其中一只、另一只的盘变障碍（脚距 0.5 mm ⇒ 出口被封死）⇒ 见头注。
    bus = ''
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="0.9.9b" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>%s</title>\n'
        ' <label>U</label>\n'
        ' <date>2026-12-15</date>\n'
        ' <tags><tag>diode</tag><tag>tvs</tag><tag>esd</tag><tag>transient</tag>'
        '<tag>protection</tag><tag>clamp</tag><tag>array</tag><tag>4-channel</tag>'
        '<tag>USON-10</tag><tag>DQA</tag><tag>TPD4E05U06</tag><tag>TPD4E05U06DQAR</tag></tags>\n'
        ' <properties>\n'
        '  <property name="family">diode</property>\n'
        '  <property name="package">USON-10 (DQA, 2.5 x 1.0 mm, 0.5 mm pitch)</property>\n'
        '  <property name="part number">TPD4E05U06DQAR</property>\n'
        '  <property name="manufacturer">Texas Instruments</property>\n'
        '  <property name="VRWM">5.5 V</property>\n'
        '  <property name="ILEAK">10 nA max @ VIO 2.5 V (0.01 nA typ)</property>\n'
        '  <property name="Cj">0.5 pF typ</property>\n'
        '  <property name="ESD">+/-12 kV contact, +/-15 kV air gap</property>\n'
        ' </properties>\n'
        ' <description>%s</description>\n'
        ' <views>\n'
        '  <iconView>\n'
        '   <layers image="icon/%s_icon.svg">\n'
        '    <layer layerId="icon"/>\n'
        '   </layers>\n'
        '  </iconView>\n'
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
        ' <connectors>\n%s </connectors>\n'
        '%s'
        '</module>\n'
        % (PART_ID, PART_ID, DESCRIPTION, PART_ID, PART_ID, PART_ID,
           "".join(conns), bus))


def main():
    files = {
        PCB_SVG: pcb_svg(),
        SCHEM_SVG: schematic_svg(),
        ICON_SVG: icon_svg(),
        FZP: fzp_xml(),
    }
    for name, content in files.items():
        with open(os.path.join(HERE, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("wrote", name)

    fzpz_dir = os.path.abspath(os.path.join(HERE, "..", "..", "fzpz"))
    os.makedirs(fzpz_dir, exist_ok=True)
    path = os.path.join(fzpz_dir, FZPZ)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in files:
            z.write(os.path.join(HERE, name), arcname=name)
    print("wrote", path)


if __name__ == "__main__":
    main()
