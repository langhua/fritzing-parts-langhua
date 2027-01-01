# -*- coding: utf-8 -*-
"""Generate a Fritzing part: ThermalPad-QFN20.

QFN20 的**散热盘底托**：一块 1.65 x 1.65 mm 铜块 ＋ 3x3 个 Ø0.20 通孔热过孔。
放在**顶层**、位置对准芯片的 EPAD（芯片本体在底层，EPAD 焊盘在 QFN 件里）。

为什么单独成一个件（2027-01-01 用户定）：
  用户报「QFN20 件放背面后**引脚**也在顶层画了一份」，同时「中心盘是双面铜、散热的」。
  Fritzing 的口径（`modelpartshared.cpp::flipSMDAnd()` / `itembase.cpp::getFlipDoc()`）：
    - 件里声明了 copper0 ⇒ 按 THT 处理 ⇒ 放背面时**整组铜两层各画一份**；
    - 只声明 copper1 ⇒ 纯 SMD ⇒ 放背面时整件只在底层。
  ⇒ **同一个件做不到「引脚单面 + 中心盘双面」**，所以拆成两个件：
    `CH32V00xFxxx`（单层 SMD：20 脚 ＋ 实心 EPAD）＋ 本件（THT：双面铜 ＋ 通孔过孔）。

Views: icon + pcb only (like svg/NetLabel-Pad -- no breadboard/schematic view needed:
  在原理图里它就是「一块散热的铜」，9 个过孔脚只出现在 PCB 视图，和以前挂在
  U1 名下的 EPAD_VIA1..9 完全一样)。

Connectors: connector0..connector8 = VIA1..VIA9，每个都是**通孔**（copper0+copper1
   都声明同一个 svgId）⇒ Fritzing 会钻孔（Ø0.20）并在两面画铜环。
"""

import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

PART_ID = "ThermalPad-QFN20_1"
TITLE = "QFN20 THERMAL PAD"
LABEL = "TH"

PCB_SVG = "svg.pcb.%s_pcb.svg" % PART_ID
ICON_SVG = "svg.icon.%s_icon.svg" % PART_ID
SCHEM_SVG = "svg.schematic.%s_schematic.svg" % PART_ID
FZP = "part.%s.fzp" % PART_ID
FZPZ = "ThermalPad-QFN20.fzpz"

PCB_REF = "pcb/%s_pcb.svg" % PART_ID
ICON_REF = "icon/%s_icon.svg" % PART_ID
SCHEM_REF = "schematic/%s_schematic.svg" % PART_ID

# ---- geometry (mm) -- 与 svg/CH32V002F4U6 的 EPAD / 热过孔口径一致 ------------
EPAD_MM = 1.65            # 铜块边长
VIA_DRILL = 0.20          # 钻孔
VIA_RING = 0.10           # 铜环宽（外径 = VIA_DRILL + 2*VIA_RING = 0.40）
VIA_PITCH = 0.50          # 过孔间距（3x3）
HALF = EPAD_MM / 2.0


def via_pts():
    """[(dx, dy), ...]：3x3 过孔，逐行从上到下。"""
    return [(dx, dy) for dy in (-VIA_PITCH, 0.0, VIA_PITCH)
            for dx in (-VIA_PITCH, 0.0, VIA_PITCH)]


def pad_d():
    """铜块 ＋ 把 9 个过孔从铜里挖掉（even-odd）⇒ 孔在铜上看得见。"""
    r = VIA_DRILL / 2.0
    d = ["M%.3f %.3f L%.3f %.3f L%.3f %.3f L%.3f %.3f Z"
         % (-HALF, -HALF, HALF, -HALF, HALF, HALF, -HALF, HALF)]
    for dx, dy in via_pts():
        d.append("M%.3f %.3f a%.3f %.3f 0 1 0 %.3f 0 a%.3f %.3f 0 1 0 %.3f 0 Z"
                 % (dx - r, dy, r, r, 2 * r, r, r, -2 * r))
    return " ".join(d)


# ---------------------------------------------------------------- PCB view
def pcb_svg():
    """铜块 + 9 个通孔环：copper1 外层 > copper0 内层嵌套（Fritzing 的 THT 写法）。"""
    vo = VIA_DRILL + 2 * VIA_RING              # 铜环外径 0.40
    vr = (vo + VIA_DRILL) / 4.0                # 0.150 ⇒ 2r-stroke = 0.20
    vw = (vo - VIA_DRILL) / 2.0                # 0.100
    L = []
    L.append('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n')
    L.append('<!-- %s -->\n' % TITLE)
    L.append('<svg xmlns="http://www.w3.org/2000/svg" width="3.00mm" height="3.00mm" '
             'viewBox="-1.5 -1.5 3 3">\n')
    L.append('  <g id="copper1">\n')
    L.append('<path d="%s" fill="#F7BD13" fill-rule="evenodd" stroke="none"/>\n' % pad_d())
    L.append('    <g id="copper0">\n')
    L.append('<path d="%s" fill="#F7BD13" fill-rule="evenodd" stroke="none"/>\n' % pad_d())
    for k, (dx, dy) in enumerate(via_pts()):
        L.append('<circle id="connector%dpad" connectorname="EPAD_VIA%d" cx="%.3f" '
                 'cy="%.3f" r="%.3f" stroke="#F7BD13" stroke-width="%.3f" '
                 'fill="none"/>\n' % (k, k + 1, dx, dy, vr, vw))
    L.append('    </g>\n')
    L.append('  </g>\n')
    L.append('</svg>\n')
    return "".join(L)


# ---------------------------------------------------------- schematic view
def schematic_svg():
    """原理图符号：一根短引线 + 圆点（照 svg/NetLabel-Pad 的口径；只有 connector0 有符号，
    connector1..8 是 PCB 专用 —— 和以前挂在 U1 名下的 EPAD_VIA1..9 一样）。

    ★ 为什么要有它（2027-01-01）：`pcb_check` 的 ⑤ 按 `EXPECT` 认「焊盘 → 网名」，
      `TH1` 的 9 只脚如果不进 `EXPECT`，它们就会被当成「GND 粘上了别的脚（短接）」✗；
      进了 `EXPECT` 又要求原理图上真有这只脚 ⇒ 给 connector0 一个符号，其余 8 只靠 fzp 的
      `<bus id="EPAD">` 继承网名 ✓（pcb_check 的「同 bus 继承」那条）。
    """
    s = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<svg version="1.1" xmlns="http://www.w3.org/2000/svg" '
        'x="0px" y="0px" width="0.1in" height="0.1333333in" viewBox="0 0 9 12" xml:space="preserve">\n'
        ' <g id="schematic">\n'
        '  <line class="pin" id="connector0pin" connectorname="GND" fill="none" stroke="#787878" '
        'stroke-width="0.75" stroke-linecap="round" x1="0.35" y1="6" x2="5.5" y2="6"/>\n'
        '  <circle cx="0.35" cy="6" r="0.8" fill="none" stroke="#000000" stroke-width="0.5"/>\n'
        '  <rect class="terminal" id="connector0terminal" x="0.35" y="6" width="0.0001" '
        'height="0.0001" fill="none" stroke="none" stroke-width="0"/>\n'
        ' </g>\n'
        '</svg>\n'
    )
    return s


# ---------------------------------------------------------------- icon view
def icon_svg():
    """32x32 icon = the pad graphic itself (same viewBox as the pcb view)."""
    s = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" '
        'viewBox="-1.5 -1.5 3 3">\n'
        '  <g id="breadboard">\n'
        '    <path d="%s" fill="#F7BD13" fill-rule="evenodd" stroke="none"/>\n'
        '  </g>\n'
        '</svg>\n'
    ) % pad_d()
    return s


# ------------------------------------------------------------------ .fzp
def fzp_xml():
    conns = []
    for k in range(len(via_pts())):
        sch = ('    <schematicView><p layer="schematic" svgId="connector0pin" '
               'terminalId="connector0terminal"/></schematicView>\n' if k == 0 else '')
        conns.append(
            '  <connector id="connector%d" name="EPAD_VIA%d" type="male">\n'
            '   <description>thermal via %d - plated through, same copper as the '
            'thermal pad</description>\n'
            '   <views>\n%s'
            '    <pcbView>\n'
            '    <p layer="copper0" svgId="connector%dpad"/>\n'
            '    <p layer="copper1" svgId="connector%dpad"/>\n'
            '   </pcbView></views>\n'
            '  </connector>\n' % (k, k + 1, k + 1, sch, k, k))
    members = "".join('   <nodeMember connectorId="connector%d"/>\n' % k
                      for k in range(len(via_pts())))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="0.9.9b" moduleId="ThermalPad-QFN20">\n'
        ' <version>1</version>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>%s</title>\n'
        ' <label>%s</label>\n'
        ' <date>2027-01-01</date>\n'
        ' <tags><tag>thermal pad</tag><tag>exposed pad</tag><tag>via</tag>'
        '<tag>QFN20</tag><tag>through-hole</tag></tags>\n'
        ' <properties>\n'
        '  <property name="family">thermal pad</property>\n'
        '  <property name="package">EPAD-1.65-VIA3x3</property>\n'
        '  <property name="part number">ThermalPad-QFN20</property>\n'
        ' </properties>\n'
        ' <description>Thermal pad under a QFN20 exposed pad: 1.65 x 1.65 mm copper '
        'with 3 x 3 plated through vias (0.20 mm drill). Place it on the opposite '
        'side of the board, centred on the QFN EPAD, to spread heat onto the other '
        'copper layer.</description>\n'
        ' <views>\n'
        '  <iconView><layers image="%s"><layer layerId="icon"/></layers></iconView>\n'
        '  <schematicView><layers image="%s"><layer layerId="schematic"/></layers>'
        '</schematicView>\n'
        '  <pcbView><layers image="%s"><layer layerId="copper1"/>'
        '<layer layerId="copper0"/></layers></pcbView>\n'
        ' </views>\n'
        ' <buses>\n'
        '  <bus id="EPAD">\n%s  </bus>\n'
        ' </buses>\n'
        ' <connectors>\n%s </connectors>\n'
        '</module>\n'
    ) % (TITLE, LABEL, ICON_REF, SCHEM_REF, PCB_REF, members, "".join(conns))


def main():
    files = {
        PCB_SVG: pcb_svg(),
        SCHEM_SVG: schematic_svg(),
        ICON_SVG: icon_svg(),
        FZP: fzp_xml(),
    }
    for name, content in files.items():
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("wrote %-46s %d bytes" % (name, len(content)))

    fzpz_dir = os.path.abspath(os.path.join(OUT_DIR, "..", "..", "fzpz"))
    os.makedirs(fzpz_dir, exist_ok=True)
    fzpz_path = os.path.join(fzpz_dir, FZPZ)
    with zipfile.ZipFile(fzpz_path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in files:
            z.write(os.path.join(OUT_DIR, name), arcname=name)
    print("wrote %-46s (%d bytes)" % (fzpz_path, os.path.getsize(fzpz_path)))


if __name__ == "__main__":
    main()
