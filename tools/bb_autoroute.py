# -*- coding: utf-8 -*-
r"""面包板跳线的**自动选孔 ＋ 自动走线**（正交栅格 A\* ✓）

用户 2026-12-19：「为什么从 6B 开始，而不是从 6A 开始？为什么先要向左半个孔距，而不是直接
向下？你有路径优化模型能把这类幼稚问题解决吗？」—— 这个文件就是那个模型。

它替人回答两件事：

  1. **该插哪颗孔**：同一条 5 孔铜片（`A…E` / `F…J`）或同一条电源轨上的孔**电气等价** ✓
     ⇒ 起止孔都不写死，而是把「参考孔所在那条铜片上的**所有**空闲孔」一起当候选搜 ✓。
  2. **该怎么走**：在「孔列 / 列间缝 ✕ 孔行 / 行间缝」的栅格上做 A\*，代价 =
     长度 ＋ 每个 90° 拐弯 10 ＋ 跟已布线每条交叉 400（＋贴着元件/别根线 3），
     硬约束 = 不穿元件本体 ✗、不压已用孔（`bb_compare.OBSCURE_LIMIT`）✗、不与人重合 ✗。

孔/铜片的口径跟 `bb_probe` 同一套 ✓（板子部件自己的 `<buses>`），孔位坐标跟 `bb_compare` 同一套 ✓
（含板子平移 `board_off`）。

用法：

    py -X utf8 tools\bb_autoroute.py <in.fzz> --start=pin43J --end=pin6B [--top=5]

`--start` / `--end` 只是**参考孔**（指到那条铜片上就行）—— 等价孔由工具自己展开 ✓。
图上已经画着的那根「起点 → 终点」导线会被自动忽略（要算的是"换成哪根" ✓）；
`--net=<名>` 只是给报告加个标题，不影响结果。
"""
import argparse
import bisect
import heapq
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bb_compare as BC          # noqa: E402
import bb_probe as BP            # noqa: E402

TURN = 10.0                      # 一个 90° 拐弯 = 10 单位（≈2.8 mm 的"难看"折价 ✓）
CROSS = 40.0                     # 跟一根已布线交叉 = 40 单位
CROSS_PRIOR = 60.0               # ★ 2026-12-19：**顺序布线**时，后布的线去交叉"先布好的"（模型布的）= 60
                                 #   ⇒ 先布的说了算；后布的宁可绕远也别交叉 ✓（用户：「应该先布线
                                 #     11B-19H，然后 6A-43H 自然会换个走法」✓）
#   ★ 2026-12-19 调过：原来写 400 ⇒ 为了躲开**一个**交叉宁可多绕 100 单位（`la` 版 RELAY 那根
#     被推成「先往西过头、再往东回来」的 U 形 ✗ —— 正是用户嫌的那种走法 ✗）。
#     40 ≈ 4 个拐弯 ⇒「能躲就躲、躲的代价太大就不躲」✓
HUG = 0.35                       # 贴着元件本体 / 别的线（< HUG_D）一点点折价 —— ★ 2026-12-19 改成**按长度**
#   （原来是"每条栅格边 3" ✗ ⇒ ① 跟 `evaluate()` 的"每整段 3"对不上，`--check` 的「现在 − 最优」
#    被低估十几分 ✗（用户那条 DATA_B 差 8.8 分却一声不响）；② 栅格间距 4.5…27 不等 ⇒ 同样长度
#    罚得不一样 ✗。现在 `cost += HUG × 这一小段的长度`（≈ 9 单位 3.15，跟原来 3 差不多 ✓）
#    ⇒ `A*` 与 `evaluate()` 同一套算法 ✓、也跟栅格疏密无关 ✓
HUG_D = 5.0                      # ★ 2026-12-19 从 2 提到 **5**（= 1.4 mm）：
#   （★ 2026-12-19 晚用户手改 relay 时说「面包板 2.54mm、元件不多、不用密集排 ⇒ 线距大一点视觉舒服」，
#     试过把 HUG_D 再提到 9 / 13.5：**反而会去动别的板子上已经很好的线** ✗（`DATA_B` 的竖线被挪
#     4.5 单位、灯的 GND 竖线被挪 4.5 单位）⇒ **没改** ✓；那几根"按人眼走"的线见主仓
#     `tests\bb_autoroute_selftest.py` 里的 `EYE`（显式例外，不是静默放过 ✓））
#   2 单位太窄 ⇒ 两根线**并排 4.5 单位**（1.27 mm，实物就是挨着）在模型里"不算挤" ✗
#   ⇒ `la` 版 DATA_B 被建议挪到 `y=49.5`、正好并到 RELAY（row I）旁边 ⇒ 图上像一根粗线 ✗
#   ⇒ 提到 5：并排走就会被罚 ⇒ 宁可各走各的 ✓
HOLE_PEN = 0.05                  # 压到一颗**没用过**的孔 = 0.05 单位 —— 只用来**破平局** ✓
#   ★ 为什么要这么小：`TURN` 是 10 ⇒ 0.05×N 永远**够不着**一个拐弯的价 ✓
#     （0.05×30 颗 = 1.5 < 10）⇒「能直着走就别拐」这一条不会被它翻掉 ✓，
#     但两条一样长一样拐的走法里，它会挑**走缝**的那条（不压孔列）✓。
ROW_HOLES = {"Z": 9.0, "Y": 18.0, "J": 45.0, "I": 54.0, "H": 63.0, "G": 72.0, "F": 81.0,
             "E": 108.0, "D": 117.0, "C": 126.0, "B": 135.0, "A": 144.0,
             "X": 171.0, "W": 180.0}
# ★★ 2026-12-19 用户（手改的 `_la_byHand.fzz`）：「有时候人眼看，使用 **45° 斜线**更清晰明确，
#   短直线不容易看清」⇒ A* 的邻居里**也加上 45° 斜线**：方向状态 4 → 8，拐弯**按角度**折价
#   （45° = 半个拐弯 TURN/2 ✓）。斜线只有 `|dx| == |dy|` 才算（栅格间距 4.5/9/13.5 不等 ⇒
#   得逐对试，见 `_solve_ctx` 里的 `diag` 表 ✓）；斜线照样要过 `seg_hits_box` / `obscures` /
#   交叉 那几道检查（`bb_compare` 的几何函数本来就吃任意线段 ✓），所以
#   `bb_compare` 报的「斜线段」只是计数、**不是违规** ✓。
DIRV = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
DIRSIGN = {(1, 1): 4, (1, -1): 5, (-1, 1): 6, (-1, -1): 7}
TURNC = [[0.0] * 8 for _ in range(9)]      # 第 9 行（下标 8）= "还没走过" ⇒ 不收拐弯费 ✓
for _i in range(8):
    for _j in range(8):
        _a = math.atan2(DIRV[_i][1], DIRV[_i][0])
        _b = math.atan2(DIRV[_j][1], DIRV[_j][0])
        _d = abs(_a - _b)
        TURNC[_i][_j] = TURN * (min(_d, 2 * math.pi - _d) / (math.pi / 2))
DIAG = 1.7                       # ★ 斜线的"长度折价"：斜着走 1 单位算 **1.7** ✓
MAX_POP = 12000                  # A\* 每次最多弹这么多个状态 —— 超了就判"走不通" ✓
#   （加了 45° 斜线之后方向状态 4→8、邻居也多了 ⇒ 老图里那些**真的走不通**的线会把整个状态空间
#    摊开，`pixel-breadboard116.fzz` 从 ~1 分钟涨到 10 分钟以上 ✗ ⇒ 加这道闸 ✓）
#   为什么不是 1.0：那样**每个拐角都会被切掉**（模型会把长线的直角都换成 45° ✗ ——
#   用户说的是「**有时候**人眼看，使用 45° 斜线更清晰明确」，不是"全部斜线" ✓）。
#   1.7 的实测效果：`8J→7Z` 那种"小 L 弯"（27 竖直 ＋ 9x9 斜线）49.8 < 正交 L 的 51 ✓；
#   而"把长线的直角切掉"这种省不了拐弯的 ⇒ 打平 ⇒ **保持直角** ✓（五张图 `--check` 仍 0 超差 ✓）


def board_buses(fzz):
    """板子部件的孔集 ＋ 每条 bus（同一块铜片）= `([hole…], [{hole…}…])` ✓（与 bb_probe 同一口径）

    ⚠ 一次只算**一块**板：多块板（系统总图那种）孔名会重名、坐标还各自平移 ⇒ 直接拒绝 ✓
    """
    root = BP.read_fz(fzz)
    found = []
    for e in root.iter("instance"):
        mid = (e.get("moduleIdRef") or "")
        if mid.startswith("Wire") or "LogoText" in mid:
            continue
        if "breadboard" in mid.lower() and \
                BP.child(BP.child(e, "views"), "breadboardView") is not None:
            found.append(e)
    if not found:
        raise SystemExit("✗ 这张图里没有面包板实例 ✗")
    if len(found) > 1:
        raise ValueError("这张图里有 %d 块面包板 —— 本工具一次只算一块 ✗" % len(found))
    bpath = BP.resolve_fzp(found[0].get("path"))
    broot = ET.parse(bpath).getroot()
    holes = {c.get("id") for c in broot.iter("connector")
             if re.fullmatch(r"pin\w+", c.get("id") or "")}
    buses = []
    for bus in broot.iter("bus"):
        mem = set()
        for d in bus.iter():
            if d is bus:
                continue
            mem |= {v for k, v in d.attrib.items()
                    if k in ("id", "connectorId", "connector", "member") and v in holes}
        if mem:
            buses.append(mem)
    return holes, buses


def build_grid(off=(0.0, 0.0)):
    """候选 x / y 线：孔心 ＋ 相邻孔之间的缝（缝里没有孔 ✓）；`off` = 板子平移（同 `hole_xy` ✓）"""
    xs = sorted({9.0 * c for c in range(1, 64)} | {9.0 * c + 4.5 for c in range(1, 63)})
    ys = sorted({9.0, 18.0, 45.0, 54.0, 63.0, 72.0, 81.0, 108.0, 117.0, 126.0,
                 135.0, 144.0, 171.0, 180.0} |
                {13.5, 31.5, 49.5, 58.5, 67.5, 76.5, 94.5, 112.5, 121.5, 130.5,
                 139.5, 157.5, 175.5})
    return [x + off[0] for x in xs], [y + off[1] for y in ys]


def seg_crosses(a, b, c, d):
    return BC.seg_intersect(a, b, c, d) or BC.t_touch(a, b, c, d) or BC.seg_overlap(a, b, c, d)


def cross_here(a, b, p, q):
    r"""(a→b) 与 (p→q) 的交叉点是否**落在本条栅格边上**（走半开区间 `t < 1−ε` ✓）

    ★ 2026-12-19 修：A\* 的边是小段（相邻两条栅格线之间）⇒ 交叉点**正好落在栅格结点**时
      （例如 x=247.5 那条竖线过 `y=63` 的 row H 横线）上下两条边**各算一次** ✗ ⇒ 一个交叉
      罚 80 ⇒ 模型宁可选更长/更拐的走法 ✗（实测 `la` 版 RELAY 就是这么被算坏的 ✓）。
      修法：只有 `t ∈ [0, 1)` 的那条边算它 ✓（相邻那条的 t=1 ⇒ 不算）。
    """
    rx, ry = b[0] - a[0], b[1] - a[1]
    sx, sy = q[0] - p[0], q[1] - p[1]
    den = rx * sy - ry * sx
    if abs(den) < 1e-12:
        return False
    t = ((p[0] - a[0]) * sy - (p[1] - a[1]) * sx) / den
    u = ((p[0] - a[0]) * ry - (p[1] - a[1]) * rx) / den
    return (-1e-9 <= t < 1.0 - 1e-6) and (-1e-9 <= u <= 1.0 + 1e-9)


def _strip_of(buses, h):
    """这颗孔所在的那条铜片（= 等价孔集合 ✓）"""
    for b in buses:
        if h in b:
            return b
    return frozenset([h])


def _ctx(fzz):
    """把一张图读一遍（`solve` / `solve_seq` / `check` 共用这一份 ✓ —— 免得每根线都重读）"""
    links, plugged = BC.load(fzz)
    off = BC.board_off(fzz, quiet=True)
    holes, buses = board_buses(fzz)
    hp = {}
    for h in holes:
        p = BC.hole_xy(h, off)
        if p:
            hp[h] = p
    xs, ys = build_grid(off)
    return dict(links=links, plugged=plugged, boxes=BC.part_boxes(fzz),
                buses=buses, hp=hp, xs=xs, ys=ys)


def solve(fzz, start_ref, end_ref, top_k=5, max_pairs=40):
    """单根：给 (起, 止) 参考孔 ⇒ 返回最优的若干走法 ✓"""
    return _solve_ctx(_ctx(fzz), start_ref, end_ref, top_k, max_pairs)


def solve_seq(fzz, specs, top_k=1, max_pairs=40, ctx=None):
    r"""★★ 2026-12-19 **顺序布线**（用户：「应该先布线 11B-19H，然后 6A-43H 自然会换个走法」✓）

    一根一根来，**先布的说了算** ✓：第 k 根布线时，前 k−1 根的（模型算出来的）走法已经画在板上 ——
    ① 它们**占的孔**算"已占"（后来的线不许压 ✗）；② **交叉**它们的走法 ⇒ `CROSS_PRIOR`（400）重罚
    ⇒ 后来的线宁可绕远、也不会去踩先布好的那根 ✓（这正是"先布简单的、长的自然会让"✓）。

    ★ `specs` 里点名的那些导线 ⇒ **全部先当"不存在"** ✓（它们都会被重布 —— 不能让 SWIO_A 现在
      占着 row H 的那条老路子去吓唬先布的 DATA_B ✗，不然 DATA_B 又会自己让开 ✓ 就白改了这一版 ✓）。

    `specs` = [(起参考孔, 止参考孔, 名字)]，**按优先级从高到低** ✓。
    返回 [(name, sh, eh, pts, cost, ln, bends, 交叉数), …]（走路失败的那根 ⇒ pts=None）。
    """
    ctx = ctx or _ctx(fzz)
    links, buses = ctx["links"], ctx["buses"]
    free = set()
    for spec in specs:
        sa, sb = _strip_of(buses, spec[0]), _strip_of(buses, spec[1])
        for lk in links:
            hs = [x[0] for x in lk.holes]
            if len(hs) == 2 and ((hs[0] in sa and hs[1] in sb) or (hs[0] in sb and hs[1] in sa)):
                free.add(id(lk))
    out, extra, extra_occ = [], [], set()
    for spec in specs:
        name, (start_ref, end_ref) = (spec[2], spec[:2]) if len(spec) > 2 else ("", spec[:2])
        res, _ns, _ne = _solve_ctx(ctx, start_ref, end_ref, top_k, max_pairs,
                                   skip_ids=free, extra=extra, extra_occ=extra_occ)
        if not res:
            out.append((name, start_ref, end_ref, None, 0.0, 0.0, 0, 0))
            continue
        cost, ln, nb, nc, sh, eh, pts = res[0]
        out.append((name, sh, eh, pts, cost, ln, nb, nc))
        # 这一根"钉死"：它压到的孔 ＋ 起止孔 ⇒ 后来的线都不许用 ✗
        for h in (sh, eh):
            if h in ctx["hp"]:
                extra_occ.add(h)
        for a, b in zip(pts[:-1], pts[1:]):
            extra.append((a, b, CROSS_PRIOR))
            for h, p in ctx["hp"].items():
                if h not in extra_occ and BC.obscures(a, b, p) >= BC.OBSCURE_LIMIT:
                    extra_occ.add(h)
    return out


def _solve_ctx(ctx, start_ref, end_ref, top_k=5, max_pairs=40,
               skip_ids=(), extra=(), extra_occ=()):
    """`skip_ids` = 要从"别人"里剔掉的导线（自己那根）
       `extra` = [(a, b, 罚分)]：模型**已经布好**的线（后来的线交叉它要重罚 ✓）
       `extra_occ` = 额外的"已占孔"（那些线占掉的孔 ✓）"""
    links, plugged, boxes = ctx["links"], ctx["plugged"], ctx["boxes"]
    buses, hp, xs, ys = ctx["buses"], ctx["hp"], ctx["xs"], ctx["ys"]

    # 图上已有的那根（起 → 止）导线 ⇒ 忽略 ✓（要算的是"换成哪根"）
    #   ★ 按「铜片」认（不是按孔名认 ✗）—— 不然参考孔写 `19H` 而图上是 `19J` 就认不出来 ⇒ 那根线的
    #     两头孔会被当成"已占"，结果"走不通" ✗（`--seq` 实测踩过 ✓）
    sa, sb = _strip_of(buses, start_ref), _strip_of(buses, end_ref)

    def _is_ours(lk):
        hs = [x[0] for x in lk.holes]
        if len(hs) != 2:
            return False
        return (hs[0] in sa and hs[1] in sb) or (hs[0] in sb and hs[1] in sa)

    drop = set(skip_ids) | {id(lk) for lk in links if _is_ours(lk)}
    others, wire_ends = [], set()
    for lk in links:
        if lk.legend or id(lk) in drop:
            continue
        for a, b in lk.segs:
            others.append((lk.wids[0], a, b))
        wire_ends |= {x[0] for x in lk.holes}
    occupied = set(plugged) | wire_ends | set(extra_occ)

    starts = [h for h in sa if h in hp and h not in occupied]
    ends = [h for h in sb if h in hp and h not in occupied and h not in starts]
    if not starts or not ends:
        raise SystemExit("✗ 参考孔那条铜片上没有空闲孔（起 %d 个 / 止 %d 个）"
                         % (len(starts), len(ends)))

    xi = {x: i for i, x in enumerate(xs)}
    yi = {y: j for j, y in enumerate(ys)}

    # 孔按「列」「行」分桶（不然每条栅格边都要扫 830 颗孔 ⇒ 慢到没法用）
    by_col, by_row = {}, {}
    for h, p in hp.items():
        c = int(round(p[0] / 9.0))
        by_col.setdefault(c, []).append((h, p))
        for rn, ry in ROW_HOLES.items():
            if abs(p[1] - ry) < 1e-6:
                by_row.setdefault(rn, []).append((h, p))
                break
    # 斜线用：孔按 x 排序（二分扫条带 ✓）
    hp_by_x = sorted(hp.items(), key=lambda kv: kv[1][0])
    hp_xs = [p[0] for _h, p in hp_by_x]
    # ★ 45° 斜线邻居表（`|dx| == |dy|` 才算 45°；栅格间距不等 ⇒ 只能逐对试 ✓）
    diag = {}
    for i in range(len(xs)):
        for j in range(len(ys)):
            nb = []
            for (sx, sy), nd in DIRSIGN.items():
                k = 1
                while 0 <= i + sx * k < len(xs):
                    ddx = abs(xs[i + sx * k] - xs[i])
                    if ddx > 13.5:                       # 斜线最长一小格（9）+ 一点余量 ✓
                        break                            #   —— 30 时分支太多，慢 10 倍 ✗
                    jj = yi.get(round(ys[j] + sy * ddx, 6))
                    if jj is not None:
                        nb.append((i + sx * k, jj, nd))
                    k += 1
            if nb:
                diag[(i, j)] = nb

    def cover(a, b):
        """这段线压到了哪些孔（吃/不吃"已占孔"的判据分两档，见下面 ✓）"""
        out = []
        if abs(a[0] - b[0]) < 1e-9:                       # 竖线：只可能压同一列的孔
            c = int(round(a[0] / 9.0))
            if abs(9.0 * c - a[0]) <= 2.6:
                lo, hi = min(a[1], b[1]) - 2.6, max(a[1], b[1]) + 2.6
                out = [(h, p) for h, p in by_col.get(c, []) if lo <= p[1] <= hi]
        elif abs(a[1] - b[1]) < 1e-9:                     # 横线：只可能压同一行的孔
            lo, hi = min(a[0], b[0]) - 2.6, max(a[0], b[0]) + 2.6
            for rn, ry in ROW_HOLES.items():
                if abs(a[1] - ry) <= 2.6:
                    out += [(h, p) for h, p in by_row.get(rn, []) if lo <= p[0] <= hi]
        else:                                             # ★ 斜线：扫条带里的孔（少，用二分 ✓）
            lo_x, hi_x = min(a[0], b[0]) - 2.6, max(a[0], b[0]) + 2.6
            lo_y, hi_y = min(a[1], b[1]) - 2.6, max(a[1], b[1]) + 2.6
            k0 = bisect.bisect_left(hp_xs, lo_x)
            for k in range(k0, len(hp_xs)):
                if hp_xs[k] > hi_x:
                    break
                h, p = hp_by_x[k]
                if lo_y <= p[1] <= hi_y:
                    out.append((h, p))
        return out

    edge_cache = {}

    def edge(a, b, mine):
        """(硬阻塞?, 代价) —— 与 `mine`（自己的起止孔）有关的那部分单独算 ✓"""
        key = (a, b)
        e = edge_cache.get(key)
        if e is None:
            hard = any(BC.seg_hits_box(a, b, box) for _, box in boxes)
            elen = math.hypot(b[0] - a[0], b[1] - a[1])  # 这一小段多长（HUG 按长度罚 ✓；斜线也对 ✓）
            c = 0.0
            for _, p, q in others:
                if cross_here(a, b, p, q) or BC.seg_overlap(a, b, p, q):
                    c += CROSS
                elif BC.point_seg_dist(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), p, q) < HUG_D:
                    c += HUG * elen
            for p, q, w in extra:                         # 模型先布好的线：交叉 = 重罚 ✓
                if cross_here(a, b, p, q) or BC.seg_overlap(a, b, p, q):
                    c += w
                elif BC.point_seg_dist(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), p, q) < HUG_D:
                    c += HUG * elen
            for _, box in boxes:
                if box[0] - HUG_D < max(a[0], b[0]) and min(a[0], b[0]) < box[2] + HUG_D and \
                   box[1] - HUG_D < max(a[1], b[1]) and min(a[1], b[1]) < box[3] + HUG_D:
                    c += HUG * elen
            hits = []
            for h, p in cover(a, b):
                f = BC.obscures(a, b, p)
                if f >= BC.OBSCURE_LIMIT:
                    hits.append((h, f))
            e = (hard, c, hits)
            edge_cache[key] = e
        hard, c, hits = e
        if hard:
            return True, 0.0
        pen = 0.0
        for h, f in hits:
            if h in mine:
                continue
            if h in occupied:
                return True, 0.0                          # 压到已占的孔 ⇒ 硬禁 ✗
            pen += HOLE_PEN
        return False, c + pen

    def astar(sh, eh):
        s, e = hp[sh], hp[eh]
        mine = {sh, eh}
        si, sj, ei, ej = xi[s[0]], yi[s[1]], xi[e[0]], yi[e[1]]
        best = {(si, sj, 8): 0.0}
        prev = {}
        pq = [(max(abs(s[0] - e[0]), abs(s[1] - e[1])), 0.0, 0.0, si, sj, 8)]
        pops = 0
        while pq:
            pops += 1
            if pops > MAX_POP:
                return None, None       # ★ 炸了就放弃（老图里"根本走不通"的那些会把整个状态空间摊开 ✗）
            f, _nz, g, i, j, d = heapq.heappop(pq)
            if g > best.get((i, j, d), 1e18) + 1e-9:
                continue
            if (i, j) == (ei, ej):
                path, k = [(i, j)], (i, j, d)
                while k in prev:
                    k = prev[k]
                    path.append((k[0], k[1]))
                path.reverse()
                return path, g
            a = (xs[i], ys[j])
            cand = []
            if i + 1 < len(xs):
                cand.append((i + 1, j, 0))
            if i - 1 >= 0:
                cand.append((i - 1, j, 1))
            if j + 1 < len(ys):
                cand.append((i, j + 1, 2))
            if j - 1 >= 0:
                cand.append((i, j - 1, 3))
            cand += diag.get((i, j), ())                 # ★ 45° 斜线（用户要的 ✓）
            for ni, nj, nd in cand:
                b = (xs[ni], ys[nj])
                hard, extra = edge(a, b, mine)
                if hard:
                    continue
                step = math.hypot(xs[ni] - xs[i], ys[nj] - ys[j])
                if nd >= 4:
                    step *= DIAG                         # 斜线按折价算 ✓
                ng = g + step + extra + TURNC[d][nd]
                k = (ni, nj, nd)
                if ng < best.get(k, 1e18) - 1e-9:
                    best[k] = ng
                    prev[k] = (i, j, d)
                    # ★ `-ng` 作第二关键字：f 打平时**先走深的** ✓（原来比 g 小的先出 ⇒ 像 BFS
                    #   一样把整片都摊开 ⇒ 加了斜线之后慢 10 倍 ✗；这只改平局的先后、**不改最优解** ✓）
                    heapq.heappush(pq, (ng + max(abs(xs[ni] - e[0]), abs(ys[nj] - e[1])),
                                        -ng, ng, ni, nj, nd))
        return None, None

    def simplify(path):
        pts = [(xs[i], ys[j]) for i, j in path]
        out = [pts[0]]
        for k in range(1, len(pts) - 1):
            a, b, c = out[-1], pts[k], pts[k + 1]
            if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) < 1e-9:
                continue                                 # 共线（含斜线）⇒ 中间那段没拐弯 ✓
            out.append(b)
        out.append(pts[-1])
        return out

    res = []
    pairs = [(abs(hp[sh][0] - hp[eh][0]) + abs(hp[sh][1] - hp[eh][1]), sh, eh)
             for sh in starts for eh in ends]
    pairs.sort()
    for _, sh, eh in pairs[:max_pairs]:
        path, cost = astar(sh, eh)
        if not path:
            continue
        pts = simplify(path)
        segs = list(zip(pts[:-1], pts[1:]))
        ln = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in segs)
        ncross = sum(1 for a, b in segs for _, p, q in others if seg_crosses(a, b, p, q))
        ncross += sum(1 for a, b in segs for p, q, _w in extra if seg_crosses(a, b, p, q))
        res.append((round(cost, 1), ln, len(pts) - 2, ncross, sh, eh, pts))
    res.sort()
    return res[:top_k], len(starts), len(ends)


def _split(a, b, xs, ys):
    """把一段正交线按**栅格线**切开（切出来的一小段 = A\\* 里的"一条边" ✓）；斜线原样返回 ✓"""
    if abs(a[0] - b[0]) < 1e-9:
        cuts = [y for y in ys if min(a[1], b[1]) + 1e-9 < y < max(a[1], b[1]) - 1e-9]
        chain = sorted(set([a[1], b[1]] + cuts), reverse=a[1] > b[1])
        return [((a[0], chain[i]), (a[0], chain[i + 1])) for i in range(len(chain) - 1)]
    if abs(a[1] - b[1]) < 1e-9:
        cuts = [x for x in xs if min(a[0], b[0]) + 1e-9 < x < max(a[0], b[0]) - 1e-9]
        chain = sorted(set([a[0], b[0]] + cuts), reverse=a[0] > b[0])
        return [((chain[i], a[1]), (chain[i + 1], a[1])) for i in range(len(chain) - 1)]
    return [(a, b)]


def evaluate(fzz, pts, start_ref, end_ref):
    r"""给一条**折线**打分（口径与 `solve` 的代价**完全同一套** ✓）—— 用来公平对比"现在这根 vs 算出来的那根"

    ★ 2026-12-19 修：**先按栅格边切开再打分**（以前是"一整段只罚一次 HUG" ✗，而 A\* 是**每条边**罚一次
      ⇒ 贴边长线的"现在"被低估十几分 ⇒ `--check` 的「现在 − 最优」失真 ✗✗ —— 用户那条 `DATA_B`
      （贴着 `R10k` 走）差 8.8 分却一声不响 ✓ 就是这个原因）。
    ⇒ (代价, 长度, 拐弯, 交叉, 穿本体?, 压到的已占孔列表, 压到的空孔数)
    """
    ctx = _ctx(fzz)
    links = ctx["links"]
    drop = {id(lk) for lk in links
            if start_ref in [x[0] for x in lk.holes] and end_ref in [x[0] for x in lk.holes]}
    others, wire_ends = [], set()
    for lk in links:
        if lk.legend or id(lk) in drop:
            continue
        for a, b in lk.segs:
            others.append((lk.wids[0], a, b))
        wire_ends |= {x[0] for x in lk.holes}
    occupied = set(ctx["plugged"]) | wire_ends
    return _eval_path(ctx, pts, {start_ref, end_ref}, others, [], occupied)


def _eval_path(ctx, pts, mine, others, extra, occupied):
    """在**给定上下文**里给一条折线打分（= 跟 A\\* 完全同一套边代价 ✓）

    `others` = 固定不动的线（`[(wid, a, b)]`）、`extra` = 模型先布好的线（`[(a, b, 罚分)]`）、
    `occupied` = 已占孔集 ✓。
    ⇒ (代价, 长度, 拐弯, 交叉, 穿本体?, 压到的已占孔列表, 压到的空孔数)
    """
    boxes, hp, xs, ys = ctx["boxes"], ctx["hp"], ctx["xs"], ctx["ys"]
    segs = list(zip(pts[:-1], pts[1:]))
    ln = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs)
    ncross, hits, occl, freehits, cost = 0, False, [], 0, 0.0
    for seg_a, seg_b in segs:
        # ★ 交叉按**整段**算（✗ 不能按切开的每一小段算：切点正好落在交叉点上会被**算两次** ✗✗
        #   —— 实测 `la` 的 `CH0` 就是这样被多算 60 分、`--check` 冤枉了它 ✓）
        for _, p, q in others:
            if seg_crosses(seg_a, seg_b, p, q):
                ncross += 1
                cost += CROSS
        for p, q, w in extra:                             # 模型先布好的线（交叉 = 重罚 ✓）
            if seg_crosses(seg_a, seg_b, p, q):
                ncross += 1
                cost += w
        for a, b in _split(seg_a, seg_b, xs, ys):
            elen = math.hypot(b[0] - a[0], b[1] - a[1])
            diag_piece = abs(b[0] - a[0]) > 1e-9 and abs(b[1] - a[1]) > 1e-9
            cost += elen * (DIAG if diag_piece else 1.0)   # 斜线按折价算 ✓（跟 A* 一致）
            for _, box in boxes:
                if BC.seg_hits_box(a, b, box):
                    hits = True
                if box[0] - HUG_D < max(a[0], b[0]) and min(a[0], b[0]) < box[2] + HUG_D and \
                   box[1] - HUG_D < max(a[1], b[1]) and min(a[1], b[1]) < box[3] + HUG_D:
                    cost += HUG * elen
            for _, p, q in others:
                if BC.point_seg_dist(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), p, q) < HUG_D:
                    cost += HUG * elen
            for p, q, w in extra:
                if BC.point_seg_dist(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), p, q) < HUG_D:
                    cost += HUG * elen
            for h, p in hp.items():
                if h in mine:
                    continue
                if BC.obscures(a, b, p) >= BC.OBSCURE_LIMIT:
                    if h in occupied:
                        occl.append(h)
                    else:
                        freehits += 1
    for k in range(1, len(segs)):
        v1 = (segs[k - 1][1][0] - segs[k - 1][0][0], segs[k - 1][1][1] - segs[k - 1][0][1])
        v2 = (segs[k][1][0] - segs[k][0][0], segs[k][1][1] - segs[k][0][1])
        ang = abs(math.atan2(v1[0] * v2[1] - v1[1] * v2[0], v1[0] * v2[0] + v1[1] * v2[1]))
        cost += TURN * (min(ang, math.pi) / (math.pi / 2))   # 拐弯按角度算（45° = 半个 ✓）
    cost += HOLE_PEN * freehits
    return round(cost, 1), ln, len(segs) - 1, ncross, hits, sorted(set(occl)), freehits


def plan_board(fzz, max_pairs=60):
    r"""**整张图的顺序计划**：短的先布 → 长的后布（`check` 的"最优"就是它 ✓）

    ★★ 2026-12-19（用户：「应该先布线 11B-19H，然后 6A-43H 自然会换个走法」✓）：
      不是每根**各自独立**去算（那样长线永远占着最好的走廊、短线只能绕 ✗），而是**顺序**来：
      ① 按"两端曼哈顿距离"从短到长排队；② 逐根 A\*，把前面几根模型算出来的走法当障碍
      （交叉 = `CROSS_PRIOR` 400 ＋ 它们占的孔算已占 ✓）⇒ 先布的（通常最短、最没得选）说了算 ✓。
    返回 [(lk, hs, 现在这条的 pts, best 或 None, 现在这条在**同一套上下文**里的代价)]，
    `best = (代价, 长, 拐, 交叉, 起孔, 止孔, pts)` ✓。
    """
    ctx = _ctx(fzz)
    links, hp = ctx["links"], ctx["hp"]
    rails = (9.0, 18.0, 171.0, 180.0)                    # X/W 下轨、Y/Z 上轨
    wires = []
    for lk in links:
        if lk.legend:
            continue
        hs = [h[0] for h in lk.holes]
        if len(hs) != 2 or hs[0] not in hp or hs[1] not in hp:
            continue
        if all(hp[h][1] in rails for h in hs):
            continue      # ★ 电源轨上的竖跳线（X↔Z 之类）：**不参与重布**（当障碍、留在原地 ✓）
            #   —— 不然它会被"平局交换"到别的列（`60X→60Z` 被换成 `13X→13Z` ✗），那条竖线
            #      会压过别的线要走的 row B 走廊 ⇒ 后面的 DATA_B 被逼着绕到板子底下 ✗✗（实测踩过）
        pts = [lk.segs[0][0]] + [b for a, b in lk.segs]
        d = abs(hp[hs[0]][0] - hp[hs[1]][0]) + abs(hp[hs[0]][1] - hp[hs[1]][1])
        wires.append((d, lk, hs, pts))
    wires.sort(key=lambda w: w[0])                       # ★ 短的先布 ✓
    queue = {id(lk) for _d, lk, _hs, _pts in wires}
    # ★ 别人的"接线孔"（每根线现在用的那两头）**先全部预留着** ✓ —— 计划出来的线**不许从它们上面压过去**
    #   （骑在某一行孔上走 = 把那一整行孔都"压住"了 ✗ 例：`relay` 的 `DATA_C` 计划骑 row J 走过去，
    #     把 `40J`/`45J` 这几根电源跳线的孔全压住 ⇒ 后面的线全乱搬家 ✗✗ 实测踩过）
    ports = {h for _d, _lk, hs, _pts in wires for h in hs}
    # 不动的线（= 不参与重布的那些，例：电源轨竖跳线）—— 打分时它们照旧算"别人" ✓
    fixed_others, fixed_ends = [], set()
    for lk in links:
        if lk.legend or id(lk) in queue:
            continue
        for a, b in lk.segs:
            fixed_others.append((lk.wids[0], a, b))
        fixed_ends |= {x[0] for x in lk.holes}
    plan, cur_ctx, failed = {}, {}, []
    for _attempt in range(4):
        plan, cur_ctx, failed = {}, {}, []
        extra, extra_occ = [], set()
        for _d, lk, hs, _pts in wires:
            occ = set(ctx["plugged"]) | fixed_ends | extra_occ | (ports - set(hs))
            # "现在这样"在这个**同一套上下文**里值多少分 ✓（不是跟"图上所有别线都当真"的口径比 ✗）
            cur_ctx[id(lk)] = _eval_path(ctx, _pts, set(hs), fixed_others, extra, occ)[0]
            res, _ns, _ne = _solve_ctx(ctx, hs[0], hs[1], 1, max_pairs,
                                       skip_ids=queue, extra=extra, extra_occ=occ)
            if not res:
                failed.append((_d, lk, hs, _pts))
                continue
            best = res[0]
            plan[id(lk)] = best
            _cost, _ln, _nb, _nc, sh, eh, bpts = best
            extra_occ |= {h for h in (sh, eh) if h in hp}
            for a, b in zip(bpts[:-1], bpts[1:]):
                extra.append((a, b, CROSS_PRIOR))
                for h, p in hp.items():
                    if h not in extra_occ and BC.obscures(a, b, p) >= BC.OBSCURE_LIMIT:
                        extra_occ.add(h)
        if not failed:
            break
        # ★ 走不通的那几根 = **真的没得选**（它那条铜片的空孔被前面先布的压住了 ✗）⇒ 提到最前面再来一遍
        #   例：`relay` 的 `DATA_C`（起点 `26B` 是 col 26 那条唯一空孔）—— 排在 `LED_DIN`
        #   （row B 一路过去就把 `26B` 压住了）后面 ⇒ 计划"走不通" ✗ ⇒ 反过来：DATA_C 先布 ✓
        bad_ids = {id(w[1]) for w in failed}
        wires = failed + [w for w in wires if id(w[1]) not in bad_ids]
    return [(lk, hs, pts, plan.get(id(lk)), cur_ctx.get(id(lk), 0.0))
            for _d, lk, hs, pts in wires]


def check(fzz, tol=8.0, max_pairs=60):
    r"""**闸门模式**：按 `plan_board()` 的顺序计划重布一遍，再逐根跟图上现有的比 —— 超差就点名 ✗

    用户 2026-12-19：「这类问题反复出现，真的无解吗？」
    ⇒ 解 = 把"手写的那根是不是已经最优"变成**机器能查的一句话**：
      「现在这样」（`evaluate()`，跟 A\* 完全同一套代价 ✓）减「顺序计划」（`plan_board()`）> tol ⇒ 点名。
    返回 (被点名的列表, 扫过的根数)。
    """
    try:
        holes, _buses = board_buses(fzz)
    except ValueError as exc:
        print("⚠ %s ⇒ 跳过 ✓" % exc)
        return [], 0
    if len(holes) < 800:
        print("⚠ 这块板只有 %d 颗孔（不是 830 那块）⇒ 栅格/行距不适用，跳过 ✓" % len(holes))
        return [], 0
    rows = plan_board(fzz, max_pairs)
    bad = []
    for lk, hs, pts, best, cur in rows:
        if not best:
            continue
        if cur - best[0] > tol:
            bad.append((cur - best[0], ",".join(lk.wids), hs, cur, best))
    bad.sort(reverse=True)
    return bad, len(rows)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("fzz")
    ap.add_argument("--start", help="参考孔（指到那条铜片上就行）")
    ap.add_argument("--end")
    ap.add_argument("--net", default="", help="（可选，只为报告好看）")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--pairs", type=int, default=40,
                    help="最多试多少对 (起,止) 孔 —— 按曼哈顿距离取最近的 ✓")
    ap.add_argument("--check", action="store_true",
                    help="闸门模式：扫全图，「现在这根」比模型最优差 tol 以上就点名 ✗")
    ap.add_argument("--seq", default="",
                    help="顺序布线：`起-止[,起-止…]`（按优先级从高到低 ✓；可带名字 `名:起-止`）")
    ap.add_argument("--plan", action="store_true",
                    help="整张图的**顺序计划**（短的先布 ✓）—— 跟图上现有的逐根对照（不管超没超差）")
    ap.add_argument("--tol", type=float, default=8.0)
    a = ap.parse_args(argv)
    if a.plan:
        rows = plan_board(a.fzz, max(60, a.pairs))
        print("%s ｜ 顺序计划 %d 根（短的先布 ✓）" % (a.fzz, len(rows)))
        for k, (lk, hs, pts, best, cur) in enumerate(rows, 1):
            if not best:
                print("  %2d. %-22s ✗ 计划失败" % (k, ",".join(lk.wids)))
                continue
            cost, ln, nb, nc, sh, eh, bpts = best
            flag = "  ← 差 %.0f ✗" % (cur - cost) if cur - cost > a.tol else ""
            print("  %2d. %-22s 现在 %.0f  计划 %.0f%s" % (k, ",".join(lk.wids), cur, cost, flag))
            print("      现在: %s → %s" % (hs[0], hs[1]))
            print("      计划: %s → %s  长 %.0f 拐 %d 交叉 %d  bends = [%s]"
                  % (sh, eh, ln, nb, nc, ", ".join("(%.1f, %.1f)" % p for p in bpts[1:-1])))
        return 0
    if a.seq:
        specs = []
        for part in a.seq.split(","):
            part = part.strip()
            if not part:
                continue
            name, _, pair = part.rpartition(":")
            s, _, e = pair.partition("-")
            specs.append((s.strip(), e.strip(), name.strip()))
        res = solve_seq(a.fzz, specs, a.top, a.pairs)
        print("%s ｜ 顺序布线 %d 根（先布的说了算 ✓）" % (a.fzz, len(res)))
        for k, (name, sh, eh, pts, cost, ln, nb, nc) in enumerate(res, 1):
            if pts is None:
                print("  %2d. %-10s %s → %s  ✗ 走不通" % (k, name, sh, eh))
                continue
            print("  %2d. %-10s %-8s → %-8s 代价 %.1f 长 %.0f 拐 %d 交叉 %d"
                  % (k, name, sh, eh, cost, ln, nb, nc))
            print("      bends = [%s]" % ", ".join("(%.1f, %.1f)" % p for p in pts[1:-1]))
        return 0
    if a.check:
        bad, n = check(a.fzz, a.tol, max(60, a.pairs))
        print("%s ｜ 查了 %d 根（两头都是孔的）｜ 超差 (>%.0f) 的 **%d** 根"
              % (a.fzz, n, a.tol, len(bad)))
        for d, wids, hs, cur, best in bad:
            cost, rl, rb, rc, sh, eh, pts = best
            print("  ✗ %-24s %s  现在 %.0f  最优 %.0f（差 %.0f）"
                  % (wids, "/".join(hs), cur, cost, d))
            print("        最优: %s → %s  长 %.0f 拐 %d 交叉 %d  bends = [%s]"
                  % (sh, eh, rl, rb, rc, ", ".join("(%.1f, %.1f)" % p for p in pts[1:-1])))
        return 1 if bad else 0
    if not (a.start and a.end):
        ap.error("要 --start/--end（或加 --check 扫全图）")
    res, ns, ne = solve(a.fzz, a.start, a.end, a.top, a.pairs)
    if not res:
        print("✗ 没找到能走的路 —— 摆位可能真的堵死了（先 `bb_precheck` 看摆位）")
        return 1
    print("%s ｜ 参考 %s → %s ｜ 等价孔：起 %d 颗 / 止 %d 颗%s"
          % (a.fzz, a.start, a.end, ns, ne, (" ｜ 网 %s" % a.net) if a.net else ""))
    print("  名次   代价    长度   拐弯  交叉   起孔   → 止孔")
    for k, (cost, ln, nb, nc, sh, eh, pts) in enumerate(res, 1):
        print("  %3d  %7.1f %6.1f   %3d   %3d   %-7s → %-7s" % (k, cost, ln, nb, nc, sh, eh))
        print("       bends = [%s]"
              % ", ".join("(%.1f, %.1f)" % p for p in pts[1:-1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
