# -*- coding: utf-8 -*-
"""Generate a Fritzing part for the **DreamSourceLab nanoDLA**（8 通道 USB 逻辑分析仪）。

★ 只能当**台面仪器**用（`family = Logic Analyzer`）⇒ 只声明 **breadboard + icon** 两个视图 ✓
  —— 和 `WCH-LinkE` 同一个理由：仪器**永远不会被焊到板上** ✗（`fzp_check` 的 `TOOL_FAMILIES`
  已把 `logic analyzer` 加进例外 ✓）。

★★ 画法**照抄 `WCH-LinkE`**（用户 2026-12-08 明确要求 ✓）：
  · 引脚 = **2×5 过孔排针**（金色圆环 r=37.4 ＋ 中间暗孔 r=17.7、脚距 2.54mm=100 单位 ✓）
    —— ✗ 不是 SMD 方焊盘 ✗（第一版画成方焊盘，用户一眼否掉 ✓）
  · 丝印通道名 **旋转 90°**（竖排，跟烧录器的 `CLK`/`DIO` 一样 ✓）
  · 本体 = **竖着的 USB 棒**（半透明壳 ＋ 黑 PCB ＋ 金色 USB-A），排针在**上端**、USB 在**下端** ✓

引脚（出处 = 用户 2026-12-08 实物丝印 ✓，2×5 / 2.54mm）

    贴孔那一排（y=0）：  CH0  CH2  CH4  CH6  GND     ← 插进面包板、真的落孔 ✓
    再高一排（y=100）：  CH1  CH3  CH5  CH7  GND     ← 落不了孔（面包板中缝里没有孔 ✗）

★ 为什么只画一排落孔：面包板中缝里没有孔 ✓（模型里 `F`→`E` 是 3 个脚距 ✓）⇒ 2×5 排针插进去
  只有一排能进孔 ✓ —— 与 `WCH-LinkE` 完全一致（它也只落 5 只脚 ✓）。
★ 两只 `GND` 同名 ⇒ 按库规放进同一条 `<buses>` ✓（`fzp_check` ⑦：同名必同总线 ✓）。

机械尺寸：用户**没量** ⇒ 先按 **18 × 48 mm**（含 USB-A 插头）画 ✓ —— 占位值；
  量好后只改 `BODY_W_MM` / `BODY_L_MM` 重跑即可（落点不受影响 ✓）。
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "nanoDLA"

BB_SVG = "svg.breadboard.%s_breadboard.svg" % PART_ID
ICON_SVG = "svg.icon.%s_icon.svg" % PART_ID
FZP = "part.%s.fzp" % PART_ID
FZPZ = "%s.fzpz" % PART_ID
BB_REF = "breadboard/%s_breadboard.svg" % PART_ID
ICON_REF = "icon/%s_icon.svg" % PART_ID

MM = 1000.0 / 25.4          # 1 mm = 39.37 单位（1 单位 = 0.001 in ✓）
PITCH = 100.0               # 2.54 mm
BODY_W_MM, BODY_L_MM = 18.0, 42.0

ROW_LAND = [("connector0", "CH0"), ("connector1", "CH2"), ("connector2", "CH4"),
            ("connector3", "CH6"), ("connector4", "GND")]
ROW_UP = [("connector5", "CH1"), ("connector6", "CH3"), ("connector7", "CH5"),
          ("connector8", "CH7"), ("connector9", "GND")]

R_OUT, R_HOLE = 37.4, 17.7      # 与 `WCH-LinkE` 同口径 ✓（0.95mm / 0.45mm）


def xs():
    return [i * PITCH for i in range(5)]


def breadboard_svg():
    bw, bl = BODY_W_MM * MM, BODY_L_MM * MM
    cx = 2 * PITCH                       # 中间那列（CH4）的 x ＝ 本体中轴
    left, right = cx - bw / 2, cx + bw / 2
    top = -150.0
    bottom = top + bl
    usb_h = 6.0 * MM
    # 画布原点必须从 (0,0) 起算（工具按"元素中心×比例"算接线点，负原点会整体偏 ✗）
    OX, OY = -left + 60.0, -top + 60.0
    W, H = (right - left) + 120.0, (bottom - top) + usb_h + 120.0
    s = '<?xml version="1.0" encoding="utf-8"?>\n'
    s += ('<svg xmlns="http://www.w3.org/2000/svg" width="%.3fmm" height="%.3fmm" '
          'viewBox="0 0 %.1f %.1f">\n' % (W / MM, H / MM, W, H))
    s += ' <g id="breadboard" transform="translate(%.1f,%.1f)">\n' % (OX, OY)
    # 半透明壳
    s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="40" fill="#dfe6ea" '
          'fill-opacity="0.85" stroke="#b9c3c9" stroke-width="8"/>\n'
          % (left, top, bw, bl))
    # 里面的黑 PCB（★ 从 y=300 起 —— 上排/下排的丝印都在它**上面**，不能被它盖住 ✗）
    s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="12" fill="#141419" '
          'stroke="none"/>\n' % (left + 55, 300.0, bw - 110, bl - 780))
    # 主控
    s += ('  <rect x="%.1f" y="%.1f" width="120" height="120" rx="10" fill="#2b2b33" '
          'stroke="#0a0a0f" stroke-width="5"/>\n' % (left + 90, top + 620))
    # USB-A 插头（下端伸出）
    s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#cfd3d8" '
          'stroke="#9aa1a7" stroke-width="8"/>\n'
          % (cx - 236, bottom - 30, 472, usb_h + 30))
    s += ('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e9e3d2" '
          'stroke="none"/>\n' % (cx - 150, bottom + 20, 300, usb_h - 40))
    # 丝印件名（竖排 ✓；落在黑 PCB 上 ⇒ 用亮色 ✓）
    s += ('  <text x="0" y="0" transform="translate(%.1f,%.1f) rotate(90)" '
          'font-family="OCRA" font-size="72" fill="#f0f4f7" text-anchor="middle" '
          'stroke="none">nanoDLA</text>\n' % (cx, 820.0))
    # 丝印通道名（**旋转 90°** ✓）
    for (cid, name), x in zip(ROW_LAND, xs()):
        s += ('  <text x="0" y="0" transform="translate(%.1f,-58) rotate(90)" '
              'font-family="OCRA" font-size="40" fill="#1c1c22" text-anchor="end" '
              'stroke="none">%s</text>\n' % (x, name))
    for (cid, name), x in zip(ROW_UP, xs()):
        s += ('  <text x="0" y="0" transform="translate(%.1f,158) rotate(90)" '
              'font-family="OCRA" font-size="40" fill="#1c1c22" text-anchor="start" '
              'stroke="none">%s</text>\n' % (x, name))
    # 排针：金环 ＋ 内圈暗孔（连接点 = 内圈圆心 ✓）
    for (cid, name), x in zip(ROW_LAND, xs()):
        s += ('  <circle cx="%.1f" cy="0" r="%.1f" fill="#f7bf13" stroke="none"/>\n' % (x, R_OUT))
        s += ('  <circle id="%spin" connectorname="%s" cx="%.1f" cy="0" r="%.1f" '
              'fill="#1a1a1a" stroke="none"/>\n' % (cid, name, x, R_HOLE))
    for (cid, name), x in zip(ROW_UP, xs()):
        s += ('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f7bf13" stroke="none"/>\n'
              % (x, PITCH, R_OUT))
        s += ('  <circle id="%spin" connectorname="%s" cx="%.1f" cy="%.1f" r="%.1f" '
              'fill="#1a1a1a" stroke="none"/>\n' % (cid, name, x, PITCH, R_HOLE))
    s += ' </g>\n</svg>\n'
    return s


def icon_svg():
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n')
    s += '  <g id="breadboard">\n'
    s += ('    <rect x="10.5" y="1.5" width="11" height="21" rx="1.6" fill="#dfe6ea" '
          'stroke="#b9c3c9" stroke-width="0.8"/>\n')
    s += '    <rect x="12" y="4" width="8" height="16" rx="0.6" fill="#141419"/>\n'
    s += '    <rect x="13" y="22.5" width="6" height="6.5" fill="#cfd3d8" stroke="#9aa1a7" stroke-width="0.6"/>\n'
    for i in range(5):
        s += ('    <circle cx="%.2f" cy="7.6" r="1.4" fill="#f7bf13" stroke="none"/>\n'
              % (11.8 + i * 2.1))
        s += ('    <circle cx="%.2f" cy="7.6" r="0.65" fill="#1a1a1a" stroke="none"/>\n'
              % (11.8 + i * 2.1))
    s += '  </g>\n</svg>\n'
    return s


def fzp_xml():
    conns = []
    for cid, name in ROW_LAND + ROW_UP:
        desc = "接地" if name == "GND" else "通道 %s" % name
        conns.append(
            '  <connector id="%s" name="%s" type="male">\n'
            '   <description>%s</description>\n'
            '   <views>\n'
            '    <breadboardView><p layer="breadboard" svgId="%spin"/></breadboardView>\n'
            '   </views>\n'
            '  </connector>\n' % (cid, name, desc, cid))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="0.9.9b" moduleId="%s">\n'
        ' <version>2</version>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>nanoDLA (8ch Logic Analyzer)</title>\n'
        ' <label>LA</label>\n'
        ' <date>2026-12-08</date>\n'
        ' <tags><tag>logic analyzer</tag><tag>instrument</tag><tag>nanoDLA</tag>'
        '<tag>24MHz</tag><tag>8ch</tag><tag>USB</tag></tags>\n'
        ' <properties>\n'
        '  <property name="family">Logic Analyzer</property>\n'
        '  <property name="package">USB dongle, 2x5 2.54mm through-hole header</property>\n'
        '  <property name="channels">8</property>\n'
        '  <property name="max sample rate">24 MHz</property>\n'
        '  <property name="threshold">fixed ~1.4V (FX2)</property>\n'
        '  <property name="part number">nanoDLA</property>\n'
        ' </properties>\n'
        ' <description>DreamSourceLab nanoDLA, 8-channel USB logic analyzer (24 MHz). '
        'Through-hole 2x5 header: the row that goes into the breadboard is '
        'CH0 CH2 CH4 CH6 GND; the second row (CH1 CH3 CH5 CH7 GND) lands in the '
        'centre channel, where the breadboard has no holes.</description>\n'
        ' <views>\n'
        '  <iconView>\n'
        '   <layers image="%s">\n'
        '    <layer layerId="icon"/>\n'
        '   </layers>\n'
        '  </iconView>\n'
        '  <breadboardView>\n'
        '   <layers image="%s">\n'
        '    <layer layerId="breadboard"/>\n'
        '   </layers>\n'
        '  </breadboardView>\n'
        ' </views>\n'
        ' <buses>\n'
        '  <bus id="GND">\n'
        '   <nodeMember connectorId="connector4"/>\n'
        '   <nodeMember connectorId="connector9"/>\n'
        '  </bus>\n'
        ' </buses>\n'
        ' <connectors>\n'
        '%s'
        ' </connectors>\n'
        '</module>\n'
    ) % (PART_ID, ICON_REF, BB_REF, "".join(conns))


def main():
    files = {BB_SVG: breadboard_svg(), ICON_SVG: icon_svg(), FZP: fzp_xml()}
    for name, content in files.items():
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("wrote", name)
    fzpz_dir = os.path.abspath(os.path.join(OUT_DIR, "..", "..", "fzpz"))
    os.makedirs(fzpz_dir, exist_ok=True)
    with zipfile.ZipFile(os.path.join(fzpz_dir, FZPZ), "w", zipfile.ZIP_DEFLATED) as z:
        for name in files:
            z.write(os.path.join(OUT_DIR, name), arcname=name)
    print("wrote", os.path.join(fzpz_dir, FZPZ))


if __name__ == "__main__":
    main()
