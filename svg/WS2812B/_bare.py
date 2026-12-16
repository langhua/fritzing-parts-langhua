# -*- coding: utf-8 -*-
"""WS2812B **裸片**（2020 / 5050 配 2.54 mm 洞洞板；1010 配 1.27 mm 洞洞板）—— 没有绿色转接板 ✓

★ 为什么要有它（2026-12-16 用户提 ✓）：
  现实里 WS2812B-2020 / -1010 **只卖裸片**（"转接板"不是能买到的东西 ✗）——
  用户把 2020 直接焊在洞洞板的孔上、再拖三根导线来测（`bench-instruments.md` 有实物照片 ✓）。
  库里的 `WS2812B-2020` / `WS2812B-1010` 画的是**绿色转接板**（4 只脚落在 2.54 mm 网格上），
  画出来好插、但和手里那颗不是一回事 ⇒ 另做「裸片版」；**转接板版保留** ✓。
  ★ 5050 同理（用户 2026-12-16 问「5050 也能这么用吗」✓）：它的焊盘 **1.5×1.0 mm、中心距
    4.90×3.20 mm** ⇒ 摆在 2×2 孔格（5.08×2.54）正中间时，焊盘离孔心只有 **0.09 / 0.33 mm**
    （比 2020 的 0.80 mm 还近 ✓）⇒ 一样能直接焊 ✓；只是本体 5×5 会把那 4 颗孔**盖住**
    （实物如此：从铜面那侧焊）✓。

★ 画法（**1 单位 = 1 mil**，与洞洞板件 `svg/_perfboards/perfboard.py` 同一套 ✓
  ⇒ 100 单位 = 2.54 mm = 一个孔距 ✓）：
  · 4 个连接点（`connectorNpin`）摆在 **2.54 × 2.54 mm 的四个角**上 —— 那正是洞洞板的**孔心**
    ⇒ 把它拖到洞洞板上就是「4 只脚各落一个孔」✓（和转接板版一样好摆 ✓）；
    ★ 2026-12-16 加 `pin_pitch_mm` 参数：给 1.27 mm 孔距那款洞洞板出一版 **1.27 × 1.27 mm**
      四角版（用户定：**1010 只做 1.27 mm 那版** —— 它焊盘 0.45 mm、中心距 0.85 mm，
      落 1.27 孔阵时焊盘离孔心只有 (1.27−0.85)/2 = 0.21 mm/轴，比 2.54 孔阵好焊得多 ✓；
      2.54 mm 那版用户 2026-12-16 说不要了 ✗）。
      锡点/锡桥宽度跟着孔距缩（`blob_r`/`bridge_w`），否则 4 颗锡点会糊成一团 ✗；
  · 芯片本体按**实物尺寸**画在正中间（2020 = 2.0×2.0 mm；1010 = 1.0×1.0 mm），
    4 个焊盘按数据手册位置（2020：0.7 mm 焊盘、1.83 × 1.1 mm 间距；
    1010：0.45 mm 焊盘、0.85 × 0.85 mm 间距）；
  · 焊盘 → 孔心之间画**锡桥**（细线 ＋ 孔心那颗锡点）= 用户说的
    「四个脚接触到洞洞板的焊盘就算焊接上了」✓
    （实物算过：芯片夹在 4 孔正中间时，2020 的焊盘离孔心 0.80 mm、1010 是 1.19 mm，
      而孔环外径 0.99 mm ⇒ 焊盘压在铜环上，上锡就通 ✓）

★ 引脚（与转接板版 **同号** ✓ ⇒ 网表/ EXPECT 不用改）：
  · 2020：`connector0`=DO（右上）／`1`=GND（左上）／`2`=DI（左下）／`3`=VDD（右下）
  · 1010：`connector0`=DO（左上）／`3`=VDD（右上）／`1`=GND（左下）／`2`=DI（右下）
  （都照现有那两件的 pcb 焊盘布局 ✓）
★ 原理图 / PCB 两个视图：直接照抄转接板版那两张 svg（是同一颗芯片 ✓）。
"""
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))            # svg/WS2812B
FZPZ_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "fzpz"))

MIL_PER_MM = 1000.0 / 25.4
PITCH = 100.0                    # 2.54 mm（洞洞板孔距）＝ 100 单位（1 单位 = 1 mil）

C_SOLDER = "#b9bdc1"             # 锡
C_PAD = "#f7bf13"                # 焊盘（与库里 pcb 视图同一色 ✓）
C_PAD_EDGE = "#8f6f0a"
C_BODY = "#f2f2f2"               # 芯片本体（白）
C_BODY_EDGE = "#b9b9b9"
C_LENS = "#e4edf6"               # 圆形透镜
C_LENS_EDGE = "#aab6c2"
C_MARK = "#7a7a7a"


def _f(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


class Bare(object):
    """一颗裸片：`pins` = {connector 号: (名字, sx, sy)}，sx/sy ∈ {-1,+1}（y 向下）"""

    def __init__(self, model, src_id, body_mm, pad_mm, pitch_mm, pins,
                 date="2026-12-16", canvas=160.0, pin_pitch_mm=2.54,
                 variant="", name_tail="", title_tail=""):
        self.model = model
        self.src_id = src_id
        self.part_id = "WS2812B_%s_bare%s_1" % (model, variant)
        self.fzpz_name = "WS2812B-%s-bare%s.fzpz" % (model, name_tail)
        self.body_mm = body_mm
        self.pad_mm = pad_mm if isinstance(pad_mm, tuple) else (pad_mm, pad_mm)
        self.pitch_mm = pitch_mm          # (x, y) 焊盘中心距
        self.pins = pins
        self.date = date
        self.pin_pitch_mm = pin_pitch_mm  # 4 个连接点之间的间距（= 洞洞板孔距）
        self.title_tail = title_tail
        self.S = canvas                   # 画布边长（单位 = mil）；= 4.06 mm 够 2020/1010
        self.c = self.S / 2.0
        self.half = round(pin_pitch_mm * MIL_PER_MM / 2.0, 6)   # 2.54 mm -> 50 单位
        # 孔里那颗锡点 / 焊盘到孔心的锡桥：1.27 mm 孔距时必须跟着缩，否则相邻两颗会糊在一起
        self.blob_r = min(26.0, self.half * 0.56)
        self.bridge_w = min(16.0, self.half * 0.32)
        self.out_dir = os.path.join(HERE, "%s_bare%s" % (model, variant))

    # ── 几何 ────────────────────────────────────────────────────────────
    def corner(self, sx, sy):
        """洞洞板孔心（= 连接点）"""
        return (self.c + sx * self.half, self.c + sy * self.half)

    def pad_center(self, sx, sy):
        return (self.c + sx * self.pitch_mm[0] / 2.0 * MIL_PER_MM,
                self.c + sy * self.pitch_mm[1] / 2.0 * MIL_PER_MM)

    def pad_side(self):
        return self.pad_mm[0] * MIL_PER_MM

    def pad_w(self):
        return self.pad_mm[0] * MIL_PER_MM

    def pad_h(self):
        return self.pad_mm[1] * MIL_PER_MM

    def body_side(self):
        return self.body_mm * MIL_PER_MM

    # ── svg ─────────────────────────────────────────────────────────────
    def _head(self, w, h, vb, unit_in=True):
        if unit_in:
            return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                    '<svg xmlns="http://www.w3.org/2000/svg" width="%.4fin" '
                    'height="%.4fin" viewBox="%s">\n' % (w / 1000.0, h / 1000.0, vb))
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" '
                'viewBox="%s">\n' % (w, h, vb))

    def breadboard_svg(self):
        pad_w, pad_h = self.pad_w(), self.pad_h()
        body = self.body_side()
        s = self._head(self.S, self.S, "0 0 %s %s" % (_f(self.S), _f(self.S)))
        s += ' <g id="breadboard">\n'
        # 锡桥：焊盘中心 → 孔心（先用线画、再盖锡点/本体/焊盘 ✓）
        for idx in sorted(self.pins):
            _n, sx, sy = self.pins[idx]
            px, py = self.pad_center(sx, sy)
            cx, cy = self.corner(sx, sy)
            s += ('  <line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" '
                  'stroke-linecap="round"/>\n'
                  % (_f(px), _f(py), _f(cx), _f(cy), C_SOLDER, _f(self.bridge_w)))
        # 孔里那颗锡点 = 连接器（Fritzing 取元素中心当接线点 ✓）
        for idx in sorted(self.pins):
            name, sx, sy = self.pins[idx]
            cx, cy = self.corner(sx, sy)
            s += ('  <circle id="connector%dpin" connectorname="%s" cx="%s" cy="%s" r="%s" '
                  'fill="%s" stroke="none"/>\n'
                  % (idx, name, _f(cx), _f(cy), _f(self.blob_r), C_SOLDER))
        # 芯片本体
        s += ('  <rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" '
              'stroke-width="2"/>\n'
              % (_f(self.c - body / 2.0), _f(self.c - body / 2.0), _f(body), _f(body),
                 _f(body * 0.08), C_BODY, C_BODY_EDGE))
        # 圆形透镜
        s += ('  <circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="2"/>\n'
              % (_f(self.c), _f(self.c), _f(body * 0.30), C_LENS, C_LENS_EDGE))
        s += ('  <circle cx="%s" cy="%s" r="%s" fill="#ffffff" fill-opacity="0.55" '
              'stroke="none"/>\n' % (_f(self.c - body * 0.10), _f(self.c - body * 0.10),
                                     _f(body * 0.10)))
        # 4 个焊盘
        for idx in sorted(self.pins):
            _n, sx, sy = self.pins[idx]
            px, py = self.pad_center(sx, sy)
            s += ('  <rect x="%s" y="%s" width="%s" height="%s" rx="2" fill="%s" stroke="%s" '
                  'stroke-width="1.5"/>\n'
                  % (_f(px - pad_w / 2.0), _f(py - pad_h / 2.0), _f(pad_w), _f(pad_h),
                     C_PAD, C_PAD_EDGE))
        # 引脚名 / 极性标记都**不画**：芯片只有 2 mm，字挤不下（引脚名看原理图 ✓）
        s += ' </g>\n</svg>\n'
        return s

    def icon_svg(self):
        """32×32 icon：同一张图缩小（按整件外廓缩到 28 单位 ✓ 5050 那种大件也放得下）"""
        c = 16.0
        px_ext = 2.0 * (self.pitch_mm[0] / 2.0 * MIL_PER_MM + self.pad_w() / 2.0)
        py_ext = 2.0 * (self.pitch_mm[1] / 2.0 * MIL_PER_MM + self.pad_h() / 2.0)
        extent = max(self.body_side(), px_ext, py_ext,
                     2.0 * (self.half + self.blob_r))
        k = 28.0 / extent
        body = self.body_side() * k
        pad_w, pad_h = self.pad_w() * k, self.pad_h() * k
        blob_r = self.blob_r * k
        leg_w = max(2.0, self.bridge_w * k)
        s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" '
             'viewBox="0 0 32 32">\n <g id="icon">\n')

        def pt(p):
            return (c + (p[0] - self.c) * k, c + (p[1] - self.c) * k)
        for idx in sorted(self.pins):
            _n, sx, sy = self.pins[idx]
            px, py = pt(self.pad_center(sx, sy))
            hx, hy = pt(self.corner(sx, sy))
            s += ('  <line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" '
                  'stroke-linecap="round"/>\n'
                  % (_f(px), _f(py), _f(hx), _f(hy), C_SOLDER, _f(leg_w)))
        for idx in sorted(self.pins):
            _n, sx, sy = self.pins[idx]
            hx, hy = pt(self.corner(sx, sy))
            s += '  <circle cx="%s" cy="%s" r="%s" fill="%s"/>\n' % (
                _f(hx), _f(hy), _f(blob_r), C_SOLDER)
        s += ('  <rect x="%s" y="%s" width="%s" height="%s" rx="1" fill="%s" stroke="%s" '
              'stroke-width="0.4"/>\n'
              % (_f(c - body / 2), _f(c - body / 2), _f(body), _f(body), C_BODY,
                 C_BODY_EDGE))
        s += ('  <circle cx="16" cy="16" r="%s" fill="%s" stroke="%s" stroke-width="0.4"/>\n'
              % (_f(body * 0.30), C_LENS, C_LENS_EDGE))
        for idx in sorted(self.pins):
            _n, sx, sy = self.pins[idx]
            px, py = pt(self.pad_center(sx, sy))
            s += ('  <rect x="%s" y="%s" width="%s" height="%s" rx="0.4" fill="%s" '
                  'stroke="%s" stroke-width="0.3"/>\n'
                  % (_f(px - pad_w / 2), _f(py - pad_h / 2), _f(pad_w), _f(pad_h), C_PAD,
                     C_PAD_EDGE))
        s += ' </g>\n</svg>\n'
        return s

    def _src_svg(self, view):
        """照抄转接板版那一张（同一颗芯片 ✓）"""
        p = os.path.join(HERE, self.model, "svg.%s.%s_%s.svg" % (view, self.src_id, view))
        with open(p, encoding="utf-8") as f:
            return f.read()

    # ── fzp ─────────────────────────────────────────────────────────────
    def fzp_xml(self):
        conns = []
        for idx in sorted(self.pins):
            name = self.pins[idx][0]
            desc = {
                "DO": "Pin 1 - data output (DOUT)",
                "DI": "Pin 4 - data input (DIN)",
                "GND": "Pin 3 - ground (VSS)",
                "VDD": "Pin 2 - power supply",
            }[name]
            conns.append(
                '  <connector id="connector%d" name="%s" type="male">\n'
                '   <description>%s</description>\n'
                '   <views>\n'
                '    <breadboardView><p layer="breadboard" svgId="connector%dpin"/>'
                '</breadboardView>\n'
                '    <schematicView><p layer="schematic" svgId="connector%dpin" '
                'terminalId="connector%dterminal"/></schematicView>\n'
                '    <pcbView><p layer="copper1" svgId="connector%dpin"/></pcbView>\n'
                '   </views>\n'
                '  </connector>\n' % (idx, name, desc, idx, idx, idx, idx))
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<module fritzingVersion="1.0.3" moduleId="%s">\n'
            ' <version>1</version>\n'
            ' <author>Shi Jinghai</author>\n'
            ' <title>WS2812B-%s bare%s (solder straight on perfboard)</title>\n'
            ' <label>LED</label>\n'
            ' <date>%s</date>\n'
            ' <tags><tag>LED</tag><tag>RGB</tag><tag>addressable</tag><tag>WS2812B</tag>'
            '<tag>bare</tag><tag>perfboard</tag></tags>\n'
            ' <properties>\n'
            '  <property name="family">LED</property>\n'
            '  <property name="package">WS2812B-%s (%.1fx%.1fmm, bare die)</property>\n'
            '  <property name="part number">WS2812B-%s</property>\n'
            ' </properties>\n'
            ' <description>WS2812B-%s bare die, drawn the way it is really used on a '
            'perfboard: the chip (%.1f x %.1f mm) sits between FOUR perfboard holes '
            '%.2f mm apart and its four pads are soldered to those holes. The four '
            'connectors are at the hole centres, so the part snaps onto the %.2f mm '
            'perfboard grid exactly like the adapter-board version does. Pads: '
            '%.2f x %.2f mm, pad pitch %.2f x %.2f mm. Layout: %s.</description>\n'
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
            ' <connectors>\n%s </connectors>\n'
            '</module>\n'
            % (self.part_id, self.model, self.title_tail, self.date, self.model,
               self.body_mm,
               self.body_mm, self.model, self.model, self.body_mm, self.body_mm,
               self.pin_pitch_mm, self.pin_pitch_mm,
               self.pad_mm[0], self.pad_mm[1], self.pitch_mm[0], self.pitch_mm[1],
               self.layout_text(),
               self.part_id, self.part_id, self.part_id, self.part_id, "".join(conns)))

    def layout_text(self):
        """「DO 右上 / GND 左上 …」—— 照 pins 生成 ✓"""
        pos = {(-1, -1): "top-left", (1, -1): "top-right",
               (-1, 1): "bottom-left", (1, 1): "bottom-right"}
        return ", ".join("%s %s" % (self.pins[i][0], pos[(self.pins[i][1], self.pins[i][2])])
                         for i in sorted(self.pins))

    # ── 写盘 ─────────────────────────────────────────────────────────────
    def write(self):
        files = {
            "svg.breadboard.%s_breadboard.svg" % self.part_id: self.breadboard_svg(),
            "svg.icon.%s_icon.svg" % self.part_id: self.icon_svg(),
            "svg.schematic.%s_schematic.svg" % self.part_id: self._src_svg("schematic"),
            "svg.pcb.%s_pcb.svg" % self.part_id: self._src_svg("pcb"),
            "part.%s.fzp" % self.part_id: self.fzp_xml(),
        }
        if not os.path.isdir(self.out_dir):
            os.makedirs(self.out_dir)
        for name, content in sorted(files.items()):
            with open(os.path.join(self.out_dir, name), "w", encoding="utf-8",
                      newline="\n") as f:
                f.write(content)
            print("wrote %-52s %7d bytes" % (name, len(content.encode("utf-8"))))
        os.makedirs(FZPZ_DIR, exist_ok=True)
        dst = os.path.join(FZPZ_DIR, self.fzpz_name)
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
            for name in sorted(files):
                z.write(os.path.join(self.out_dir, name), name)
        print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))
