# -*- coding: utf-8 -*-
r"""Generate **`PESD5V0S1BA`** —— 裸 **SOD-323** 双向 ESD / TVS 管（**只有原理图 + PCB**）。

★ 为什么要有这一颗（与 `TVS-Ada2P` 的关系）：
  · `TVS-Ada2P` = **面包板载体**（SOD-323 横焊在 2 针 2.54 mm 排针顶端）⇒ 它有面包板视图；
    它的 PCB 视图虽然画的是 SOD-323 焊盘，但那个件本身"带两根针"，**不该被摆进 PCB** ✗。
  · 本件 = **管子本身**（裸 SOD-323）⇒ **没有面包板视图**（贴片封装插不进面包板）。
  ⇒ 面包板用 `TVS-Ada2P`；上 PCB 用本件。两件的 **PCB 焊盘同一套数**（都来自
    `_adapters/ada2p.py` 的 `pcb_svg()`）、**原理图同一份符号**（`schematic_tvs()`）⇒ 电气/几何完全等价 ✓。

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
PCB_SVG = "svg.pcb.%s_pcb.svg" % PART_ID
SCHEM_SVG = "svg.schematic.%s_schematic.svg" % PART_ID
ICON_SVG = "svg.icon.%s_icon.svg" % PART_ID
FZP = "part.%s.fzp" % PART_ID
FZPZ = "%s.fzpz" % PART_ID

DESCRIPTION = (
    "PESD5V0S1BA: bidirectional ESD / transient voltage suppressor in SOD-323 (Nexperia). "
    "VRWM 5 V, VBR 5.5-9.5 V, clamping 10 V @ 1 A (8/20 us), peak pulse 130 W / 12 A "
    "(8/20 us), IR 5 nA typ / 100 nA max, Cj 35 pF typ. Pins 1 and 2 are interchangeable "
    "(bidirectional part).\n"
    "Bare SMD part: schematic + PCB only - an SOD-323 cannot be plugged into a breadboard, "
    "so there is no breadboard view; for the breadboard use TVS-Ada2P (the same SOD-323 "
    "soldered across a 2-pin 2.54 mm header). PCB footprint = 0.7 x 0.7 mm pads on a "
    "2.15 mm pitch, identical to the SOD-323 part and to TVS-Ada2P's PCB view.")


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
        '<tag>PESD5V0S1BA</tag><tag>PESD5V0</tag></tags>\n'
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
        '   <description>pin 1 - bidirectional TVS terminal (no polarity)</description>\n'
        '   <views>\n'
        '    <schematicView><p layer="schematic" svgId="connector0pin" terminalId="connector0terminal"/></schematicView>\n'
        '    <pcbView><p layer="copper1" svgId="connector0pin"/></pcbView>\n'
        '   </views>\n'
        '  </connector>\n'
        '  <connector id="connector1" name="2" type="male">\n'
        '   <description>pin 2 - bidirectional TVS terminal (no polarity)</description>\n'
        '   <views>\n'
        '    <schematicView><p layer="schematic" svgId="connector1pin" terminalId="connector1terminal"/></schematicView>\n'
        '    <pcbView><p layer="copper1" svgId="connector1pin"/></pcbView>\n'
        '   </views>\n'
        '  </connector>\n'
        ' </connectors>\n'
        '</module>\n'
        % (PART_ID, PART_ID, DESCRIPTION, PART_ID, PART_ID, PART_ID))


def main():
    files = {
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
