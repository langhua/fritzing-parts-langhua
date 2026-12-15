# -*- coding: utf-8 -*-
r"""Generate **`PESD5V0S1BA`** —— 双向 ESD / TVS 管（SOD-323，**料号即件名**）。

★ 四个视图（与 `TVS-Ada2P` 的关系）：
  · **面包板视图 = 两针 2.54 mm 排针 ＋ 针顶横焊的 SOD-323** ✓（用户 2026-12-15 定：
    「之前是用两针[排针]」）⇒ 直接复用 `_adapters/ada2p.breadboard_svg()` ——
    与 `TVS-Ada2P` 的面包板图**逐字同一张**（两针 100 mil、只占一行）⇒ 两件在面包板里
    **孔位完全相同、可互换不挪位** ✓
  · **PCB 视图 = 裸 SOD-323 的贴片焊盘**（`ada2p.pcb_svg()`；与库里 `SOD-323` 同一套数）——
    真上 PCB 时焊的是管子，不是排针 ✓
  · **原理图 = 双向 TVS 符号**（`ada2p.schematic_tvs()`；脚 `1`/`2` 不分极性）✓
  · **icon = SOC-323 顶视 + 丝印 `TVS`**（`TVS-Ada2P` 的 icon 用的是它的面包板图 ⇒
    两件在元件箱里靠图标就能分开 ✓）
  与 `TVS-Ada2P` 的唯一区别就是**件名/料号**：那个用家族名 `TVS`（可换 `TPD1E05U06`），
  本件直接叫料号 `PESD5V0S1BA`。

★ 数据（Nexperia `PESD5V0S1BA`，SOD-323；出处 = 手册，像素台架 §9c/§9d 引过）：
  · VRWM 5 V；VBR 5.5–9.5 V；钳位 10 V @ 1 A（8/20 us）；峰值脉冲 130 W / 12 A（8/20 us）
  · IR 5 nA typ / 100 nA max；Cj 35 pF typ
  · **双向** ⇒ 脚 `1` / `2` 不分极性 ✓（封装上的阴极带只是外观）
"""
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "_adapters")))
import ada2p  # noqa: E402

PART_ID = "PESD5V0S1BA"
BB_SVG = "svg.breadboard.%s_breadboard.svg" % PART_ID
PCB_SVG = "svg.pcb.%s_pcb.svg" % PART_ID
SCHEM_SVG = "svg.schematic.%s_schematic.svg" % PART_ID
ICON_SVG = "svg.icon.%s_icon.svg" % PART_ID
FZP = "part.%s.fzp" % PART_ID
FZPZ = "%s.fzpz" % PART_ID

SILK = "TVS"

DESCRIPTION = (
    "PESD5V0S1BA: bidirectional ESD / transient voltage suppressor in SOD-323 (Nexperia). "
    "VRWM 5 V, VBR 5.5-9.5 V, clamping 10 V @ 1 A (8/20 us), peak pulse 130 W / 12 A "
    "(8/20 us), IR 5 nA typ / 100 nA max, Cj 35 pF typ. Pins 1 and 2 are interchangeable "
    "(bidirectional part).\n"
    "Breadboard view = the SOD-323 soldered across the top of a 2-pin 2.54 mm pin header "
    "(the way it is actually built, and exactly the same drawing as TVS-Ada2P): the two "
    "pins are 100 mil apart, so it plugs straight between two adjacent breadboard holes "
    "(and the two parts can be swapped without moving anything). PCB view = the bare "
    "SOD-323 footprint (0.7 x 0.7 mm pads on a 2.15 mm pitch), identical to the SOD-323 "
    "part and to TVS-Ada2P's PCB view.")


# ---------------------------------------------------------------- icon view
def icon_svg():
    """32x32 顶视：SOD-323 本体（1.7 x 1.25 mm，暗色）＋ 两端引线 ＋ 封装自带的阴极带
    ＋ 本体上丝印 `TVS`（与 `TVS-Ada2P` 的图标同一口径：这颗和 `SOD-323` 长得一模一样，
    元件箱里得一眼看出是 ESD 管）。"""
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n'
            '  <g id="breadboard">\n'
            '    <rect x="2" y="14" width="5" height="4" fill="#868584" stroke="none"/>\n'
            '    <rect x="25" y="14" width="5" height="4" fill="#868584" stroke="none"/>\n'
            '    <rect x="7" y="10" width="18" height="12" rx="0.9" ry="0.9" fill="#1a1a1a" stroke="none"/>\n'
            '    <rect x="9.2" y="10.6" width="2.4" height="10.8" fill="#ffffff" fill-opacity="0.75" stroke="none"/>\n'
            '    <rect x="8.4" y="11.4" width="15.2" height="1.2" fill="#ffffff" fill-opacity="0.16" stroke="none"/>\n'
            '    <text x="18.6" y="17.9" font-family="DroidSans" font-size="4.4" fill="#c8c8c8" '
            'text-anchor="middle" stroke="none">TVS</text>\n'
            '  </g>\n'
            '</svg>\n')


# ------------------------------------------------------------------ .fzp
def fzp_xml():
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="0.9.9b" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>%s</title>\n'
        ' <label>D</label>\n'
        ' <date>2026-12-15</date>\n'
        ' <tags><tag>diode</tag><tag>tvs</tag><tag>esd</tag><tag>transient</tag>'
        '<tag>protection</tag><tag>clamp</tag><tag>bidirectional</tag><tag>SOD-323</tag>'
        '<tag>PESD5V0S1BA</tag><tag>PESD5V0</tag>'
        '<tag>breadboard</tag><tag>2.54mm</tag><tag>pin header</tag></tags>\n'
        ' <properties>\n'
        '  <property name="family">diode</property>\n'
        '  <property name="package">SOD-323</property>\n'
        '  <property name="part number">PESD5V0S1BA</property>\n'
        '  <property name="manufacturer">Nexperia</property>\n'
        '  <property name="VRWM">5 V</property>\n'
        '  <property name="VBR">5.5 - 9.5 V</property>\n'
        '  <property name="IR">5 nA typ / 100 nA max</property>\n'
        '  <property name="Cj">35 pF typ</property>\n'
        '  <property name="peak pulse">130 W / 12 A (8/20 us)</property>\n'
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
        '  <connector id="connector0" name="1" type="male">\n'
        '   <description>pin 1 - bidirectional TVS terminal (no polarity); on the breadboard '
        'this is the left pin of the 2.54 mm header</description>\n'
        '   <views>\n'
        '    <breadboardView><p layer="breadboard" svgId="connector0pin"/></breadboardView>\n'
        '    <schematicView><p layer="schematic" svgId="connector0pin" terminalId="connector0terminal"/></schematicView>\n'
        '    <pcbView><p layer="copper1" svgId="connector0pin"/></pcbView>\n'
        '   </views>\n'
        '  </connector>\n'
        '  <connector id="connector1" name="2" type="male">\n'
        '   <description>pin 2 - bidirectional TVS terminal (no polarity); on the breadboard '
        'this is the right pin of the 2.54 mm header</description>\n'
        '   <views>\n'
        '    <breadboardView><p layer="breadboard" svgId="connector1pin"/></breadboardView>\n'
        '    <schematicView><p layer="schematic" svgId="connector1pin" terminalId="connector1terminal"/></schematicView>\n'
        '    <pcbView><p layer="copper1" svgId="connector1pin"/></pcbView>\n'
        '   </views>\n'
        '  </connector>\n'
        ' </connectors>\n'
        '</module>\n'
        % (PART_ID, PART_ID, DESCRIPTION, PART_ID, PART_ID, PART_ID, PART_ID))


def main():
    files = {
        # 面包板 = **两针 2.54 mm 排针 ＋ 针顶横焊的 SOD-323**（与 `TVS-Ada2P` 逐字同一张图 ✓）
        BB_SVG: ada2p.breadboard_svg(SILK),
        PCB_SVG: ada2p.pcb_svg(),          # SOD-323 焊盘（与库里 SOD-323 / TVS-Ada2P 同一套数）
        SCHEM_SVG: ada2p.schematic_tvs(),  # 双向 TVS 符号（脚 1/2 不分极性）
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
