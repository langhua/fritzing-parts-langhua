# -*- coding: utf-8 -*-
"""万能板（洞洞板）元件模板 —— 七个规格共用一套几何规则。

实物规格（用户 2026-12-12 / 12-13 逐条定 ✓；2026-12-16 加 1.27 mm 孔距那一款 ✓）：
  外形        `size` = "<宽>x<高>" mm（如 "80x60"）；默认**深蓝色**（2.54 mm 那六款），
              1.27 mm 那款是**绿油喷锡**（用 `board_color` / `copper_color` 覆盖 ✓）
  孔阵        `cols` x `rows`，孔距 `pitch`（默认 2.54 mm = 100 单位），**整体居中**
              （用户定：四边留边、居中 ✓）；列 -> 底边数字 1..cols；行 -> 左侧字母 A..
              （**A 在左下** ✓）；`silk=False` ⇒ 不画丝印（1.27 mm 那款实物没有丝印 ✓）
  孔垫        圆环 外径 2.0 mm / 孔 1.0 mm（金色）；孔是**真通孔**
              （even-odd 挖空 ⇒ 拖到导线上能从孔里看见下面的线 ✓ —— 用户 2026-12-16 明确要求：
               孔必须**透明**，不许画成白色实心圆 ✗）
  短边焊盘    左右短边各 `pads` 个**圆角矩形**焊盘（金色、**无孔**）：
              沿边方向 ~2.0 mm、朝板内 ~3.0 mm、圆角 ~0.5 mm，间距 2.54 mm
              ★ 沿边方向必须 < 2.54 mm，否则相邻焊盘会连成一整条（第一版踩过 ✗）
              双层板：反面同位置也有一份，但**正反面不通**（用户万用表实测）
              ⇒ 面包板视图是俯视，反面不画、也不增加连接器 ✓（`pads=0` ⇒ 没有这排焊盘）
  安装孔      4 个角，⌀1.8 mm，**孔壁距板边 1.2 mm**（用户实测 ✓）；
              `drop_mount=True` ⇒ 被安装孔压到的那些孔**连连接器一起删掉**
              （1.27 mm 那款孔距小、安装孔大，四角本来就没孔 —— 照片上就是空的 ✓）
              `mount_block=N`（1.27 mm 那款用 N=4）：**每个角靠边最近的 N×N 孔格整个删掉**
              （用户 2026-12-16 对实物数出来：左上缺 `1AT 2AT 3AT 4AT` + `1AS 1AR 1AQ`
                ⇒ 加上原本就删的 9 格 = 4×4 = 16 格/角 ⇒ 2852 − 64 = 2788 个连接器 ✓）
  丝印        底边数字 / 左侧字母都**逆时针转 90°**，字心对齐列/行轴线、
              并居中于各自的边带；顶边写 "<高>*<宽>mm"（照实物，高在前 ✓）
  连接器      cols x rows + 2 x pads，全 female（是插座，不该被插），**只有面包板视图**

单位：内部 1 单位 = 1 mil（100 单位 = 2.54 mm）⇒ 2.54 那款孔距整数 100、1.27 那款 50 ✓
★ 各规格共用的物理量只在下面定义一次（都成了 `Board` 的默认参数，老六款不传就用默认 ⇒
  产物逐字节不变 ✓）。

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

# ★★ 2026-12-16：一条 `<path d="…">` 里塞太多孔 ⇒ **Fritzing 会中途不挖了** ✗
#   （实测：1.27 mm 那款 2816 个孔，一条 128 KB 的 `d` ⇒ 右边十几列变成**空心环**
#     ＝ 那些孔没被挖掉；排在最末尾的 4 个安装孔也一起没画出来 ✗ —— 用户截图报的
#     「板子四个角的安装孔，必须有」就是这个 ✓）。
#   ⇒ 孔多的时候把 `d` 拆成**互不重叠的横带**（见 `_board_paths`）：
#     每条带 = 自己那段 y 区间的板面 − 落在这段区间里的孔（各自 even-odd ✓）。
#     Fritzing 1.0.3 实开确认：3 条带 × ~1050 孔 ⇒ **全部孔都通**（橙底测试，透出背景 ✓）。
#   ⚠ 反例（别这么拆 ✗）：每条都写「整块板 + 一部分孔」—— 后一条的板面会把前一条挖的孔填回去。
#   老六款孔数 < 750（一条就够）⇒ 产物逐字节不变 ✓。
PATH_CHUNK = 1000                 # 一条 path 最多装多少个孔（含安装孔）

CAP_H = 30                   # font-size 42 的大写字高（≈0.72 em），丝印居中要用
FONT = 42

C_BOARD = "#16385c"
C_COPPER = "#c9a063"
C_SILK = "#aebccb"

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _letter(i):
    """行号 -> 字母：0..25 = A..Z，之后 AA, AB, …（1.27 mm 那款 46 行，A..Z 不够用 ✓）"""
    s, i = "", i + 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s

FZPZ_DIR = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fzpz"))


def _inch(mil):
    """mil（100 单位 = 2.54 mm）-> svg 长度（只用 in，不许 px ✓ AGENTS §5）"""
    return "%gin" % round(mil / 1000.0, 3)


def _mm(u):
    """内部单位 -> 整数 mm（用于标题/描述文字；四舍五入，3150 单位 = 80.01 mm -> 80）"""
    return int(u * 254 / 10000.0 + 0.5)


class Board(object):
    def __init__(self, size, cols, rows, pads, date, pitch=PITCH,
                 ring_r=RING_R, hole_r=HOLE_R, mount_r=MOUNT_R, mount_xy=MOUNT_XY,
                 font=FONT, cap_h=CAP_H, silk=True, drop_mount=False,
                 mount_block=0,
                 board_color=C_BOARD, copper_color=C_COPPER, silk_color=C_SILK,
                 suffix="", path_chunk=PATH_CHUNK):
        self.size = size                       # "80x60" = 宽 80 mm x 高 60 mm
        self.cols, self.rows, self.pads = cols, rows, pads
        self.date = date
        self.pitch = pitch
        self.ring_r, self.hole_r = ring_r, hole_r
        self.mount_r, self.mount_xy = mount_r, mount_xy
        self.font, self.cap_h = font, cap_h
        self.silk = silk
        self.drop_mount = drop_mount
        self.mount_block = mount_block
        self.c_board, self.c_copper, self.c_silk = board_color, copper_color, silk_color
        self.path_chunk = path_chunk
        w_mm, h_mm = [int(v) for v in size.split("x")]
        # 取整到 1 单位（0.0254 mm），比实际最多差 0.013 mm
        self.W = int(w_mm * 100 / 2.54 + 0.5)   # 80 mm -> 3150
        self.H = int(h_mm * 100 / 2.54 + 0.5)   # 60 mm -> 2362
        self.gx0 = (self.W - (cols - 1) * pitch) // 2     # 孔阵居中
        self.gy0 = (self.H - (rows - 1) * pitch) // 2
        self.pad_y0 = (self.H - (pads - 1) * PITCH) // 2  # 焊盘沿短边居中
        self.part_id = "Perfboard-%s-%dx%d%s" % (size, cols, rows, suffix)
        self.gone = self._holes_under_mount()

    # ── 基本几何 ────────────────────────────────────────────────────────
    def hole_xy(self, c, r):
        """列 c(0 起)、行 r(0 = A，最下面) 的孔心"""
        return (self.gx0 + c * self.pitch,
                self.gy0 + (self.rows - 1 - r) * self.pitch)

    def _mount_centers(self):
        return [(x, y) for x in (self.mount_xy, self.W - self.mount_xy)
                for y in (self.mount_xy, self.H - self.mount_xy)]

    def _holes_under_mount(self):
        """⇒ {(列, **屏幕行号**)}, 屏幕行号 0 = 最上面一行（与 `_board_path` 的循环一致）

        `mount_block=N`（1.27 mm 那款用 N=4）：**每个角靠边最近的 N×N 孔格整个删掉**
        —— 用户 2026-12-16 对着实物数出来的：左上角缺的是 `1AT 2AT 3AT 4AT` +
        `1AS 1AR 1AQ`（原本删的那 9 格留着，再补上这 7 个 ⇒ 正好 4×4 = 16 格/角）✓
        `mount_block=0` ⇒ 老规则：离安装孔心 < mount_r + ring_r 的孔删掉（老六款没开这个）"""
        if not self.drop_mount:
            return set()
        out = set()
        lim = (self.mount_r + self.ring_r) ** 2
        n = self.mount_block or 0
        for c in range(self.cols):
            for rs in range(self.rows):
                x = self.gx0 + c * self.pitch
                y = self.gy0 + rs * self.pitch
                for mx, my in self._mount_centers():
                    if n:
                        c0 = 0 if mx < self.W / 2.0 else self.cols - n
                        r0 = 0 if my < self.H / 2.0 else self.rows - n
                        if c0 <= c < c0 + n and r0 <= rs < r0 + n:
                            out.add((c, rs))
                            break
                    elif (x - mx) ** 2 + (y - my) ** 2 < lim:
                        out.add((c, rs))
                        break
        return out

    def connector_ids(self):
        ids = ["pin%d%s" % (c + 1, _letter(r))
               for c in range(self.cols) for r in range(self.rows)
               if (c, self.rows - 1 - r) not in self.gone]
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

    def _board_paths(self):
        """板子轮廓 + 全部真通孔（even-odd 挖空）⇒ **孔多时按“横带”拆成几条 path**

        ★ 孔要是**通的** —— 拖到导线上时能从孔里看见下面的线（用户 2026-12-16 明确要求 ✗白圆）。
        ⇒ 用 even-odd 的 path 挖洞（Qt/W3C 都只靠 path + fill-rule，最稳），
          铜环另画成描边圆（见 _pins()），孔心自然透空 ✓
        ★★ 孔太多时**必须拆**：一条超长 `d` 里 Fritzing 会中途不挖（空心环 ＋ 安装孔没了 ✗）
        ★ 拆的是**互不重叠的横带**（不是「整块板 + 一部分孔」✗ 那样后一条会把前一条的孔
          又填回去 ✓）—— 每条带只覆盖自己那条 y 区间，边界取在两行孔中间、再多伸一点
          （`margin`），于是**压在边界上的孔会被相邻两条带都挖一次** ✓"""
        holes = []
        for c in range(self.cols):
            for r in range(self.rows):       # 按屏幕顺序（上->下）挖，和旧版逐字节一致
                if (c, r) in self.gone:
                    continue
                holes.append((self.gx0 + c * self.pitch, self.gy0 + r * self.pitch,
                              self.hole_r))
        holes += [(x, y, self.mount_r) for x, y in self._mount_centers()]
        head = "M0 0H%dV%dH0Z" % (self.W, self.H)

        def arc(cx, cy, r):
            return "M%d %da%d %d 0 1 0 %d 0a%d %d 0 1 0 %d 0Z" % (
                cx - r, cy, r, r, 2 * r, r, r, -2 * r)

        if len(holes) <= self.path_chunk:
            return [head + "".join(arc(*h) for h in holes)]     # 老六款：一条，逐字节不变 ✓

        margin = max(self.hole_r, self.mount_r) + 2
        rows_y = [self.gy0 + r * self.pitch for r in range(self.rows)]
        bands, cur = [], []
        for y in rows_y:
            cur.append(y)
            if len(cur) * self.cols >= self.path_chunk:
                bands.append(cur)
                cur = []
        if cur:
            bands.append(cur)
        out = []
        for band in bands:
            ya = max(0, band[0] - self.pitch // 2 - margin)
            yb = min(self.H, band[-1] + self.pitch // 2 + margin)
            sel = [h for h in holes if (h[1] + h[2] > ya and h[1] - h[2] < yb)]
            out.append("M0 %dH%dV%dH0Z" % (ya, self.W, yb)
                       + "".join(arc(*h) for h in sel))
        return out

    def _body(self):
        paths = self._board_paths()
        s = ('    <path id="board" d="%s" fill="%s" fill-rule="evenodd" stroke="none"/>\n'
             % (paths[0], self.c_board))
        for d in paths[1:]:
            s += ('    <path d="%s" fill="%s" fill-rule="evenodd" stroke="none"/>\n'
                  % (d, self.c_board))
        return s

    def _pads(self):
        """左右短边各 `pads` 个圆角矩形焊盘：railL1../railR1..（编号从板顶往下）"""
        s = []
        for i in range(self.pads):
            y = self.pad_y0 + i * PITCH
            for x, tag in ((PAD_X_L, "railL"), (self.W - PAD_X_L, "railR")):
                s.append('    <g id="%s%d"><rect x="%d" y="%d" width="%d" height="%d" rx="%d" '
                         'fill="%s"/></g>\n'
                         % (tag, i + 1, x - PAD_W // 2, y - PAD_H // 2,
                            PAD_W, PAD_H, PAD_R, self.c_copper))
        return "".join(s)

    def _pins(self):
        """孔阵：pin<列号><行字母>，铜环画成**描边圆**（外 39 / 内 20），孔心不填色 ✓"""
        s = []
        r_mid = (self.ring_r + self.hole_r) // 2
        sw = self.ring_r - self.hole_r
        fill = "none"
        for c in range(self.cols):
            for r in range(self.rows):
                if (c, self.rows - 1 - r) in self.gone:
                    continue
                x, y = self.hole_xy(c, r)
                s.append('    <g id="pin%d%s">'
                         '<circle cx="%d" cy="%d" r="%d" fill="%s" stroke="%s" '
                         'stroke-width="%d"/></g>\n'
                         % (c + 1, _letter(r), x, y, r_mid, fill, self.c_copper, sw))
        return "".join(s)

    def _silk(self):
        if not self.silk:
            return ""
        s = ['    <g id="silkscreen" font-family="DroidSans" font-size="%d" '
             'fill="%s" text-anchor="middle">\n' % (self.font, self.c_silk)]
        # 底边数字：逆时针转 90°（和实物一致）；字心对齐列轴线、纵向居中于底带
        #   rotate(-90) 后字身朝基线左侧长 ⇒ 基线下移半个字高，字心才落在列线上
        num_y = (self.gy0 + (self.rows - 1) * self.pitch + self.ring_r + self.H) // 2
        for c in range(self.cols):
            x = self.gx0 + c * self.pitch + self.cap_h // 2
            s.append('      <text x="%d" y="%d" transform="rotate(-90 %d %d)">%d</text>\n'
                     % (x, num_y, x, num_y, c + 1))
        # 左侧字母（A 在左下）：同样逆时针 90°；字心对齐行轴线，横向居中于左带
        #   左带 = 焊盘右缘 → 首列铜环外缘（按板边算会压在焊盘上 ✗）
        let_x = (PAD_X_L + PAD_W // 2 + self.gx0 - self.ring_r) // 2 + self.cap_h // 2
        for r in range(self.rows):
            y = self.gy0 + (self.rows - 1 - r) * self.pitch
            s.append('      <text x="%d" y="%d" transform="rotate(-90 %d %d)">%s</text>\n'
                     % (let_x, y, let_x, y, _letter(r)))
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
        pitch_mm = self.pitch * 2.54 / 100.0
        mount_mm = self.mount_r * 2 * 2.54 / 100.0
        silk_txt = ((" (1-%d along the bottom edge, A-%s along the left edge)"
                     % (self.cols, _letter(self.rows - 1))) if self.silk
                    else " (no silkscreen printed on the board)")
        pads_txt = ((" plus %d rounded-rectangle pads on each short edge" % self.pads)
                    if self.pads else "")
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
             "%s mm grid%s%s; four %.1f mm mounting holes. The "
             "copper is not plated through, so the pads on the back face are separate "
             "nodes - bridge them with solder or wire.</description>"
             % (_mm(self.W), _mm(self.H), self.cols, self.rows,
                "%.2f" % pitch_mm, silk_txt, pads_txt, mount_mm),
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
              % (self.cols, self.rows, self.pads, len(self.connector_ids())))
        os.makedirs(FZPZ_DIR, exist_ok=True)
        dst = os.path.join(FZPZ_DIR, self.part_id + ".fzpz")
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
            for fn in sorted(files):
                z.write(os.path.join(part_dir, fn), fn)
        print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))


def build(part_dir, size, cols, rows, pads, date="2026-12-13", **kw):
    """生成一个规格到 `part_dir`，并打出 `fzpz/<part_id>.fzpz`"""
    Board(size, cols, rows, pads, date, **kw).write(part_dir)
