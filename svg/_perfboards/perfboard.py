# -*- coding: utf-8 -*-
"""万能板（洞洞板）元件模板 —— 六个规格共用一套几何规则。

实物规格（用户 2026-12-12 / 12-13 逐条定 ✓）：
  外形        深蓝色双层板，`size` = "<宽>x<高>" mm（如 "80x60"）
  孔阵        `cols` x `rows`，孔距 2.54 mm，**整体居中**（用户定：四边留边、居中 ✓）
              列 -> 底边数字 1..cols；行 -> 左侧字母 A..（**A 在左下** ✓）
  孔垫        圆环 外径 2.0 mm / 孔 1.0 mm（金色）；孔是**真通孔**
              （even-odd 挖空 ⇒ 拖到导线上能从孔里看见下面的线 ✓）
  短边焊盘    左右短边各 `pads` 个**圆角矩形**焊盘（金色、**无孔**）：
              沿边方向 ~2.0 mm、朝板内 ~3.0 mm、圆角 ~0.5 mm，间距 2.54 mm
              ★ 沿边方向必须 < 2.54 mm，否则相邻焊盘会连成一整条（第一版踩过 ✗）
              双层板：反面同位置也有一份，但**正反面不通**（用户万用表实测）
              ⇒ 面包板视图是俯视，反面不画、也不增加连接器 ✓
  安装孔      4 个角，⌀1.8 mm，**孔壁距板边 1.2 mm**（用户实测 ✓）
  丝印        底边数字 / 左侧字母都**逆时针转 90°**，字心对齐列/行轴线、
              并居中于各自的边带；顶边写 "<高>*<宽>mm"（照实物，高在前 ✓）
  连接器      cols x rows + 2 x pads，全 female（是插座，不该被插），**只有面包板视图**

单位：内部 100 单位 = 2.54 mm（1 单位 = 1 mil），所以孔距是整数 100。
★ 各规格共用的物理量（环径、焊盘尺寸、安装孔、字高…）只在下面定义一次。

用法（每个部件目录里的 `gen_part.py` 只调一行）：
    perfboard.build(HERE, "70x30", 23, 10, 8)
"""
import os
import zipfile

PITCH = 100                  # 2.54 mm
RING_R = 39                  # 铜环外半径 (0.99 mm)
HOLE_R = 20                  # 孔半径 (0.51 mm)

PAD_W, PAD_H = 118, 78       # 圆角矩形：朝板内 3.0 mm（水平）、沿短边方向 2.0 mm（竖直）
PAD_R = 20                   # 圆角半径 0.51 mm（照片上是圆角矩形，不是胶囊）
PAD_X_L = 70                 # 焊盘中心到板左边 1.78 mm

MOUNT_R = 35                 # 安装孔半径 (0.89 mm -> 直径 1.78 mm)
MOUNT_EDGE = 47              # 孔壁到板边 1.19 mm（用户实测 1.2 mm）
MOUNT_XY = MOUNT_R + MOUNT_EDGE   # 孔心到板边 82 单位 = 2.08 mm

CAP_H = 30                   # font-size 42 的大写字高（≈0.72 em），丝印居中要用
FONT = 42

C_BOARD = "#16385c"
C_COPPER = "#c9a063"
C_SILK = "#aebccb"

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

FZPZ_DIR = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fzpz"))


def _inch(mil):
    """mil（100 单位 = 2.54 mm）-> svg 长度（只用 in，不许 px ✓ AGENTS §5）"""
    return "%gin" % round(mil / 1000.0, 3)


def _mm(u):
    """内部单位 -> 整数 mm（用于标题/描述文字；四舍五入，3150 单位 = 80.01 mm -> 80）"""
    return int(u * 254 / 10000.0 + 0.5)


class Board(object):
    def __init__(self, size, cols, rows, pads, date):
        self.size = size                       # "80x60" = 宽 80 mm x 高 60 mm
        self.cols, self.rows, self.pads = cols, rows, pads
        self.date = date
        w_mm, h_mm = [int(v) for v in size.split("x")]
        # 取整到 1 单位（0.0254 mm），比实际最多差 0.013 mm
        self.W = int(w_mm * 100 / 2.54 + 0.5)   # 80 mm -> 3150
        self.H = int(h_mm * 100 / 2.54 + 0.5)   # 60 mm -> 2362
        self.gx0 = (self.W - (cols - 1) * PITCH) // 2     # 孔阵居中
        self.gy0 = (self.H - (rows - 1) * PITCH) // 2
        self.pad_y0 = (self.H - (pads - 1) * PITCH) // 2  # 焊盘沿短边居中
        self.part_id = "Perfboard-%s-%dx%d" % (size, cols, rows)

    # ── 基本几何 ────────────────────────────────────────────────────────
    def hole_xy(self, c, r):
        """列 c(0 起)、行 r(0 = A，最下面) 的孔心"""
        return self.gx0 + c * PITCH, self.gy0 + (self.rows - 1 - r) * PITCH

    def connector_ids(self):
        ids = ["pin%d%s" % (c + 1, LETTERS[r])
               for c in range(self.cols) for r in range(self.rows)]
        for i in range(self.pads):
            ids.append("railL%d" % (i + 1))
            ids.append("railR%d" % (i + 1))
        return ids

    # ── svg 片段 ────────────────────────────────────────────────────────
    def _header(self, gid):
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" version="1.1"\n'
            '   width="%s" height="%s"\n'
            '   viewBox="0 0 %d %d">\n'
            '  <g id="%s">\n'
            % (_inch(self.W), _inch(self.H), self.W, self.H, gid))

    def _board_path(self):
        """板子轮廓 + 全部真通孔（even-odd 挖空）
        ★ 孔要是**通的** —— 拖到导线上时能从孔里看见下面的线。
        ⇒ 用 even-odd 的 path 挖洞（Qt/W3C 都只靠 path + fill-rule，最稳），
          铜环另画成描边圆（见 _pins()），孔心自然透空 ✓"""
        d = "M0 0H%dV%dH0Z" % (self.W, self.H)
        holes = []
        for c in range(self.cols):
            for r in range(self.rows):       # 按屏幕顺序（上->下）挖，和旧版逐字节一致
                holes.append((self.gx0 + c * PITCH, self.gy0 + r * PITCH, HOLE_R))
        holes += [(x, y, MOUNT_R) for x in (MOUNT_XY, self.W - MOUNT_XY)
                  for y in (MOUNT_XY, self.H - MOUNT_XY)]
        for cx, cy, r in holes:
            d += "M%d %da%d %d 0 1 0 %d 0a%d %d 0 1 0 %d 0Z" % (
                cx - r, cy, r, r, 2 * r, r, r, -2 * r)
        return d

    def _body(self):
        return ('    <path id="board" d="%s" fill="%s" fill-rule="evenodd" '
                'stroke="none"/>\n' % (self._board_path(), C_BOARD))

    def _pads(self):
        """左右短边各 `pads` 个圆角矩形焊盘：railL1../railR1..（编号从板顶往下）"""
        s = []
        for i in range(self.pads):
            y = self.pad_y0 + i * PITCH
            for x, tag in ((PAD_X_L, "railL"), (self.W - PAD_X_L, "railR")):
                s.append('    <g id="%s%d"><rect x="%d" y="%d" width="%d" height="%d" rx="%d" '
                         'fill="%s"/></g>\n'
                         % (tag, i + 1, x - PAD_W // 2, y - PAD_H // 2,
                            PAD_W, PAD_H, PAD_R, C_COPPER))
        return "".join(s)

    def _pins(self):
        """孔阵：pin<列号><行字母>，铜环画成**描边圆**（外 39 / 内 20），孔心不填色 ✓"""
        s = []
        r_mid = (RING_R + HOLE_R) // 2          # 29
        sw = RING_R - HOLE_R                    # 19
        for c in range(self.cols):
            for r in range(self.rows):
                x, y = self.hole_xy(c, r)
                s.append('    <g id="pin%d%s">'
                         '<circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" '
                         'stroke-width="%d"/></g>\n'
                         % (c + 1, LETTERS[r], x, y, r_mid, C_COPPER, sw))
        return "".join(s)

    def _silk(self):
        s = ['    <g id="silkscreen" font-family="DroidSans" font-size="%d" '
             'fill="%s" text-anchor="middle">\n' % (FONT, C_SILK)]
        # 底边数字：逆时针转 90°（和实物一致）；字心对齐列轴线、纵向居中于底带
        #   rotate(-90) 后字身朝基线左侧长 ⇒ 基线下移半个字高，字心才落在列线上
        num_y = (self.gy0 + (self.rows - 1) * PITCH + RING_R + self.H) // 2
        for c in range(self.cols):
            x = self.gx0 + c * PITCH + CAP_H // 2
            s.append('      <text x="%d" y="%d" transform="rotate(-90 %d %d)">%d</text>\n'
                     % (x, num_y, x, num_y, c + 1))
        # 左侧字母（A 在左下）：同样逆时针 90°；字心对齐行轴线，横向居中于左带
        #   左带 = 焊盘右缘 → 首列铜环外缘（按板边算会压在焊盘上 ✗）
        let_x = (PAD_X_L + PAD_W // 2 + self.gx0 - RING_R) // 2 + CAP_H // 2
        for r in range(self.rows):
            y = self.gy0 + (self.rows - 1 - r) * PITCH
            s.append('      <text x="%d" y="%d" transform="rotate(-90 %d %d)">%s</text>\n'
                     % (let_x, y, let_x, y, LETTERS[r]))
        s.append('      <text x="%d" y="72">%d*%dmm</text>\n'
                 % (self.W // 2, _mm(self.H), _mm(self.W)))
        s.append('    </g>\n')
        return "".join(s)

    def _svg(self, gid):
        return (self._header(gid) + self._body() + self._pads() + self._pins()
                + self._silk() + "  </g>\n</svg>\n")

    def breadboard_svg(self):
        return self._svg("breadboardbreadboard")

    def icon_svg(self):
        # icon 用同一个外观，只是图层 id 换成 icon（fzp_check 第 ⑨ 条硬要求）
        return self._svg("icon")

    def fzp_xml(self):
        L = ["<?xml version='1.0' encoding='UTF-8' standalone='no'?>",
             '<module moduleId="%s-ModuleID" fritzingVersion="1.0.3">' % self.part_id,
             "  <version>1</version>",
             "  <author>Shi Jinghai</author>",
             "  <title>Perfboard %dx%d mm (%dx%d)</title>"
             % (_mm(self.W), _mm(self.H), self.cols, self.rows),
             "  <date>%s</date>" % self.date,
             "  <label>Perfboard</label>",
             "  <tags><tag>perfboard</tag><tag>protoboard</tag><tag>%s</tag></tags>"
             % self.size,
             "  <properties>",
             "    <property name=\"family\">Breadboard</property>",
             "    <property name=\"size\">%smm</property>" % self.size,
             "  </properties>",
             "  <taxonomy>prototyping.breadboard.breadboard.breadboard0</taxonomy>",
             "  <description>Perfboard %dx%d mm, double sided: %d columns x %d rows on a "
             "2.54 mm grid (1-%d along the bottom edge, A-%s along the left edge) plus %d "
             "rounded-rectangle pads on each short edge; four 1.8 mm mounting holes. The "
             "copper is not plated through, so the pads on the back face are separate "
             "nodes - bridge them with solder or wire.</description>"
             % (_mm(self.W), _mm(self.H), self.cols, self.rows,
                self.cols, LETTERS[self.rows - 1], self.pads),
             "  <views>",
             '    <iconView><layers image="icon/%s_icon.svg">'
             '<layer layerId="icon"/></layers></iconView>' % self.part_id]
        for v in ("breadboardView", "schematicView", "pcbView"):
            L.append('    <%s><layers image="breadboard/%s_breadboard.svg">'
                     '<layer layerId="breadboardbreadboard"/></layers></%s>'
                     % (v, self.part_id, v))
        L.append("  </views>")
        L.append('  <connectors ignoreTerminalPoints="true">')
        for pid in self.connector_ids():
            L.append('    <connector id="%s" name="%s" type="female">' % (pid, pid[3:]))
            L.append("      <description>perfboard hole</description>")
            L.append("      <views>")
            L.append('        <breadboardView><p layer="breadboardbreadboard" svgId="%s"/>'
                     "</breadboardView>" % pid)
            L.append("      </views>")
            L.append("    </connector>")
        L.append("  </connectors>")
        L.append("</module>")
        return "\n".join(L) + "\n"

    def write(self, part_dir):
        files = {
            "svg.icon.%s_icon.svg" % self.part_id: self.icon_svg(),
            "svg.breadboard.%s_breadboard.svg" % self.part_id: self.breadboard_svg(),
            "part.%s.fzp" % self.part_id: self.fzp_xml(),
        }
        if not os.path.isdir(part_dir):
            os.makedirs(part_dir)
        for fn, text in files.items():
            with open(os.path.join(part_dir, fn), "w", encoding="utf-8",
                      newline="\n") as f:
                f.write(text)
            print("wrote %-50s %8d bytes" % (fn, len(text.encode("utf-8"))))
        print("connectors = %d x %d + %d x 2 = %d"
              % (self.cols, self.rows, self.pads,
                 self.cols * self.rows + 2 * self.pads))
        os.makedirs(FZPZ_DIR, exist_ok=True)
        dst = os.path.join(FZPZ_DIR, self.part_id + ".fzpz")
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
            for fn in sorted(files):
                z.write(os.path.join(part_dir, fn), fn)
        print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))


def build(part_dir, size, cols, rows, pads, date="2026-12-13"):
    """生成一个规格到 `part_dir`，并打出 `fzpz/<part_id>.fzpz`"""
    Board(size, cols, rows, pads, date).write(part_dir)
