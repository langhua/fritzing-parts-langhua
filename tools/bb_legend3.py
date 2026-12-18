# -*- coding: utf-8 -*-
r"""面包板**图例** v3（按用户截图三条意见 ✓，2026-09-26）

① **旧图例一律删干净** ✓ —— 不光文字件（`BreadboardLogoText` ✓），
   连**装饰色条**也要删 ✓：判据 = 面包板导线**没有任何 `<connectors>`** ✓（纯装饰 ✓）
   ⇒ 上次遗留的两条孤立色条就是这么漏掉的 ✗（当时只删了文字件 ✓）
② 标题与第 1 行**间距加大** ✓（`TITLE_GAP` ✓，其余行仍用 `DY` ✓）
③ 文字与色条**居中对齐** ✓（文字 y 加 `TEXT_DY` 微调 ✓ —— 实测偏差靠这个数调 ✓）

尺寸（取自用户示范件实测 ✓）：正文宽 1.7586mm/字符 ✓ 高 2.28615mm ✓；
标题「图例：」全角 2.54mm/字符 = 7.62mm ✓ 高 3.302mm ✓。
文字件**无连接器** ✓、色条**无 connectors** ✓ ⇒ 都不影响网表 ✓。

★★ 2026-10-16 改 ✓：图例的**行**（名字 ＋ 颜色 ＋ 顺序 ✓）不再写死在本文件里 ✗
—— 改成读**项目数据**的 `COLOR` ✓（与其它库仓工具同一个约定 ✓）：
   `--nets=<项目数据.py>`（缺省 = 当前目录的 `pixel_nets.py` ✓）；
   **字典里键的先后 = 图例行序** ✓；✗ 没有颜色的网（如只在 PCB 上的 `SWIO` ✓）
   自然不出现在图例里 ✓。
   ★ 起因（实测 ✗）：本文件原来写死 9 行 ⇒ v0.1.2 多了 `DATA_IN_C`/`DATA_OUT_C` 两色后
   图例就**少两行** ✗（“两处定义”的老毛病 ✓ —— 同一个量必须只有一处 ✓）。

用法：py -3.13 bb_legend3.py <输入.fzz> <输出.fzz> [x0 y0 DY TITLE_GAP TEXT_DY] [带图例的稿.fzz]
      [--nets=<项目数据.py>]
"""
import copy
import sys
import zipfile
import xml.etree.ElementTree as ET

import projdata as PD                     # ★ 唯一实现 ✓（读项目数据模块 ✓）

# ★ 颜色：**只能用 Fritzing 官方配色表的值** ✓（`resources/ratsnestcolors.xml` 的
#   `breadboardView` 下 `<color wire="…">` ✓）；**取值只有一个出处** ✓ = 项目数据的
#   `COLOR` ✓（2026-10-16 改 ✗：以前写死在本文件里 ⇒ v0.1.2 一改图例就落后 ✗）
NET_COLORS = []                           # ★ 下面 `load_legend()` 里按项目数据填 ✓
W_CHAR, H_ROW, W_CJK, H_TITLE = 1.7586, 2.28615, 2.54, 3.302
STUB, GAP = 9.0, 3.0      # 色条长度：18 → **9**（用户 2026-09-26：减到原来一半 ✓）
MM = 3.5433          # 1mm = 3.5433 sketch 单位 ✓（`width` 属性是 mm ✓，图形坐标是单位 ✓）
# ★ 左对齐（2026-09-26 用户）：文字件是**以给定点为中点**排的 ✗ ⇒ 越长的字越往右伸 ✓
#   所以给几何 x 时要 = 左缘 + **半宽** ✓（宽度 mm → 单位 ✓）


def tag(e):
    return e.tag.split("}")[-1]


def child(e, n):
    for c in e:
        if tag(c) == n:
            return c
    return None


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


BOX_CHARS = 20        # ★ 所有文字件共用**同一个盒子宽度**（20 字符 ✓）
#   —— 这样“几何点到底是左缘还是中点”就**无关紧要**了 ✓：盒子一样大 ⇒ 左缘必然对齐 ✓
#   （2026-09-26：加“半宽补偿”没效果 ✗ ⇒ 锚点约定与我以为的不同 ✓；改用这一手 ✓）
FONT_ROW, FONT_TITLE = 10.0, 14.4      # 盒内字号 ✓（标题 14.4 = 2.54/1.7586×10 ✓ 与用户示范同大 ✓）


def shape_svg(text, color, w_mm, h_mm, font=10.0):
    # ★ viewBox 宽度必须与盒子**比例一致** ✓（盒子 mm 宽 : 高 要等于 viewBox 宽 : 13 ✓）
    #   否则 svg 会“按最小比例缩放并居中” ⇒ 字号/基线跑偏 ✗（2026-09-26 标题就是这样错的 ✓）
    n = max(1, len(text))
    return ('<svg xmlns="http://www.w3.org/2000/svg" height="%.6fin" viewBox="0 0 %d 13" width="%.6fin">\n'
            ' <g id="breadboard">\n  <text fill="%s" font-family="Droid Sans" font-size="%.1f" id="label" '
            'stroke-width="0" text-anchor="start" x="1" xml:space="preserve" y="9">%s</text>\n </g>\n</svg>\n'
            % (h_mm / 25.4, 10 * n, w_mm / 25.4, color, font, esc(text)))


def make_text(tmpl, mi, text, color, x, y, w_mm, h_mm, font=10.0):
    e = copy.deepcopy(tmpl)
    e.set("modelIndex", str(mi))
    t = child(e, "title")
    if t is not None:
        t.text = "TXT%d" % mi
    for p, v in (("logo", text), ("color", color), ("width", "%.6f" % w_mm),
                 ("height", "%.6f" % h_mm), ("shape", shape_svg(text, color, w_mm, h_mm, font))):
        pr = next((q for q in e.iter() if tag(q) == "property" and q.get("name") == p), None)
        if pr is None:
            pr = ET.Element("property", {"name": p})
            e.insert(0, pr)
        pr.set("value", v)
    g = child(child(child(e, "views"), "breadboardView"), "geometry")
    g.attrib["x"], g.attrib["y"] = "%.4f" % x, "%.4f" % y
    return e


def make_stub(tmpl, mi, color, x, y):
    e = copy.deepcopy(tmpl)
    e.set("modelIndex", str(mi))
    t = child(e, "title")
    if t is not None:
        t.text = "Wire%d" % mi
    vw = child(e, "views")
    for sub in list(vw):
        if tag(sub) != "breadboardView":
            vw.remove(sub)
    sub = child(vw, "breadboardView")
    sub.set("layer", "breadboardWire")
    bx = child(sub, "connectors")
    if bx is not None:
        vw.remove(sub) if False else sub.remove(bx)     # 装饰件：连接器整块删掉 ✓
    g = child(sub, "geometry")
    g.attrib.update({"x": "%.4f" % x, "y": "%.4f" % y, "x1": "0", "y1": "0",
                     "x2": "%.4f" % STUB, "y2": "0", "wireFlags": "64"})
    we = child(sub, "wireExtras")
    if we is None:
        we = ET.SubElement(sub, "wireExtras")
    we.attrib.update({"mils": "22.2222", "color": color, "opacity": "1", "banded": "0"})
    return e


def is_deco_stub(e):
    """纯装饰色条：有面包板视图的导线，且**所有视图里都没有 connectors** ✓

    ★ 2026-12-18 修 ✗：以前只看**面包板视图**有没有 `<connectors>` 就删 ⇒ 像
      `pixel-breadboard116.fzz` 那种"connectors 只写在 schematicView 里"的导线
      （实测 200 根 ✓ 图上面包板那段是画出来给人看的 ✓）会被当装饰色条删掉 ✗✗
      （合成系统总图时实测丢了 818 段 ✓）。改成**所有视图都没有**才算装饰 ✓。
    """
    if not (e.get("moduleIdRef") or "").startswith("Wire"):
        return False
    v = child(e, "views")
    sub = child(v, "breadboardView") if v is not None else None
    if sub is None:
        return False
    for vw in v:
        cs = child(vw, "connectors")
        if cs is not None and len(list(cs)):
            return False
    return True


def load_legend(path=None):
    r"""图例行 = 项目数据的 `COLOR` ✓（名字 / 颜色 / **行序** 都只此一处 ✓）"""
    global NET_COLORS
    mod = PD.load(path, need=("COLOR",))
    NET_COLORS = list(mod.COLOR.items())
    print("图例 %d 行 ✓（取自项目数据的 `COLOR` ✓，行序 = 字典里的先后 ✓）：%s"
          % (len(NET_COLORS), " ".join("%s=%s" % kv for kv in NET_COLORS)))


def main(argv):
    nets_file, argv = PD.strip_argv(argv)
    load_legend(nets_file)
    fzz, out = argv[0], argv[1]
    x0 = float(argv[2]) if len(argv) > 2 else 590.0
    y0 = float(argv[3]) if len(argv) > 3 else 12.0
    dy = float(argv[4]) if len(argv) > 4 else 12.0
    tgap = float(argv[5]) if len(argv) > 5 else 22.0        # ★ 标题→第 1 行：比行距大 ✓
    tdy = float(argv[6]) if len(argv) > 6 else -3.0         # ★ 文字微调（正=下移）✓
    # ★ 图例件模板来源（2026-09-26 ✓）：干净稿（如 pixel-schematic.fzz ✗）里**没有**
    #   `BreadboardLogoText` ⇒ 可以指定一个**已经带图例**的稿当模板 ✓（只借类型/属性骨架 ✓）
    tmpl_src = argv[7] if len(argv) > 7 else None
    z = zipfile.ZipFile(fzz)
    name = [n for n in z.namelist() if n.endswith(".fz")][0]
    sroot = ET.fromstring(z.read(name))
    host = child(sroot, "instances") or sroot
    tmpl_txt = tmpl_stub = None
    killed = 0
    for e in list(sroot.iter("instance")):
        mid = e.get("moduleIdRef") or ""
        if mid.endswith("BreadboardLogoTextModuleID"):
            if tmpl_txt is None:
                tmpl_txt = e
            host.remove(e)
            killed += 1
            continue
        if is_deco_stub(e):                     # ★ 旧装饰色条也删 ✓（幂等 ✓）
            host.remove(e)
            killed += 1
            continue
        if tmpl_stub is None and mid.startswith("Wire") and child(child(e, "views"), "breadboardView"):
            tmpl_stub = e
    if tmpl_txt is None and tmpl_src:
        zt = zipfile.ZipFile(tmpl_src)
        nt = [n for n in zt.namelist() if n.endswith(".fz")][0]
        rt = ET.fromstring(zt.read(nt))
        tmpl_txt = next((e for e in rt.iter("instance")
                         if (e.get("moduleIdRef") or "").endswith("BreadboardLogoTextModuleID")),
                        None)
        print("图例件模板取自: %s" % tmpl_src)
    if tmpl_txt is None or tmpl_stub is None:
        raise SystemExit("✗ 缺 BreadboardLogoText / 面包板导线模板 ✗（可用第 8 个参数指定带图例的稿 ✓）")
    next_mi = max(int(i.get("modelIndex")) for i in sroot.iter("instance")) + 1
    print("清理旧图例: %d 件（文字件 + 装饰色条 ✓）" % killed)
    xt = x0 + STUB + GAP                                  # 所有行的**左缘** ✓
    # 标题：按它自己的字宽/字高给盒子 ✓（比例一致 ⇒ 字号才准 ✓），字号仍由盒子大小决定 ✓
    host.append(make_text(tmpl_txt, next_mi, "图例：", "#333333",
                          xt, y0, W_CJK * 3, H_TITLE, FONT_ROW))
    next_mi += 1
    for i, (net, color) in enumerate(NET_COLORS, start=1):
        y = y0 + tgap + (i - 1) * dy
        host.append(make_stub(tmpl_stub, next_mi, color, x0, y))
        next_mi += 1
        host.append(make_text(tmpl_txt, next_mi, net, color,
                              xt, y + tdy, W_CHAR * len(net), H_ROW, FONT_ROW))  # ★ 同一左缘 ✓
        next_mi += 1
    body = b'<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(sroot, encoding="utf-8")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as o:
        for n in z.namelist():
            o.writestr(n, body if n == name else z.read(n))
    print("图例 v3: 起点 (%.1f,%.1f)；标题→首行 %.1f，行距 %.1f，文字微调 %.1f；色条 %.1f + 间隙 %.1f"
          % (x0, y0, tgap, dy, tdy, STUB, GAP))
    print("写入: %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
