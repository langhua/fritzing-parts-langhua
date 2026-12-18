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
#   ★ 2026-12-19 调过：原来写 400 ⇒ 为了躲开**一个**交叉宁可多绕 100 单位（`la` 版 RELAY 那根
#     被推成「先往西过头、再往东回来」的 U 形 ✗ —— 正是用户嫌的那种走法 ✗）。
#     40 ≈ 4 个拐弯 ⇒「能躲就躲、躲的代价太大就不躲」✓
HUG = 3.0                        # 贴着元件本体 / 别的线（< HUG_D）一点点折价
HUG_D = 5.0                      # ★ 2026-12-19 从 2 提到 **5**（= 1.4 mm）：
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


def solve(fzz, start_ref, end_ref, top_k=5, max_pairs=40):
    links, plugged = BC.load(fzz)
    off = BC.board_off(fzz, quiet=True)
    boxes = BC.part_boxes(fzz)
    holes, buses = board_buses(fzz)

    def strip_of(h):
        for b in buses:
            if h in b:
                return b
        return frozenset([h])

    # 图上已有的那根（起 → 止）导线 ⇒ 忽略 ✓（要算的是"换成哪根"）
    drop = {id(lk) for lk in links
            if start_ref in [x[0] for x in lk.holes] and end_ref in [x[0] for x in lk.holes]}
    others, wire_ends = [], set()
    for lk in links:
        if lk.legend or id(lk) in drop:
            continue
        for a, b in lk.segs:
            others.append((lk.wids[0], a, b))
        wire_ends |= {x[0] for x in lk.holes}
    occupied = set(plugged) | wire_ends
    watch = sorted(occupied)

    hp = {}
    for h in holes:
        p = BC.hole_xy(h, off)
        if p:
            hp[h] = p

    starts = [h for h in strip_of(start_ref) if h in hp and h not in occupied]
    ends = [h for h in strip_of(end_ref) if h in hp and h not in occupied and h not in starts]
    if not starts or not ends:
        raise SystemExit("✗ 参考孔那条铜片上没有空闲孔（起 %d 个 / 止 %d 个）"
                         % (len(starts), len(ends)))

    xs, ys = build_grid(off)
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

    def cover(a, b):
        """这段线压到了哪些孔（吃/不吃"已占孔"的判据分两档，见下面 ✓）"""
        out = []
        if abs(a[0] - b[0]) < 1e-9:                       # 竖线：只可能压同一列的孔
            c = int(round(a[0] / 9.0))
            if abs(9.0 * c - a[0]) <= 2.6:
                lo, hi = min(a[1], b[1]) - 2.6, max(a[1], b[1]) + 2.6
                out = [(h, p) for h, p in by_col.get(c, []) if lo <= p[1] <= hi]
        else:                                             # 横线：只可能压同一行的孔
            lo, hi = min(a[0], b[0]) - 2.6, max(a[0], b[0]) + 2.6
            for rn, ry in ROW_HOLES.items():
                if abs(a[1] - ry) <= 2.6:
                    out += [(h, p) for h, p in by_row.get(rn, []) if lo <= p[0] <= hi]
        return out

    edge_cache = {}

    def edge(a, b, mine):
        """(硬阻塞?, 代价) —— 与 `mine`（自己的起止孔）有关的那部分单独算 ✓"""
        key = (a, b)
        e = edge_cache.get(key)
        if e is None:
            hard = any(BC.seg_hits_box(a, b, box) for _, box in boxes)
            c = 0.0
            for _, p, q in others:
                if cross_here(a, b, p, q) or BC.seg_overlap(a, b, p, q):
                    c += CROSS
                elif BC.point_seg_dist(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), p, q) < HUG_D:
                    c += HUG
            for _, box in boxes:
                if box[0] - HUG_D < max(a[0], b[0]) and min(a[0], b[0]) < box[2] + HUG_D and \
                   box[1] - HUG_D < max(a[1], b[1]) and min(a[1], b[1]) < box[3] + HUG_D:
                    c += HUG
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
        best = {(si, sj, 0): 0.0}
        prev = {}
        pq = [(abs(s[0] - e[0]) + abs(s[1] - e[1]), 0.0, si, sj, 0)]
        while pq:
            f, g, i, j, d = heapq.heappop(pq)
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
            for di, dj, nd in ((1, 0, 1), (-1, 0, 1), (0, 1, 2), (0, -1, 2)):
                ni, nj = i + di, j + dj
                if not (0 <= ni < len(xs) and 0 <= nj < len(ys)):
                    continue
                b = (xs[ni], ys[nj])
                hard, extra = edge(a, b, mine)
                if hard:
                    continue
                step = abs((xs[ni] - xs[i]) if di else (ys[nj] - ys[j]))
                ng = g + step + extra + (TURN if (d and d != nd) else 0.0)
                k = (ni, nj, nd)
                if ng < best.get(k, 1e18) - 1e-9:
                    best[k] = ng
                    prev[k] = (i, j, d)
                    heapq.heappush(pq, (ng + abs(xs[ni] - e[0]) + abs(ys[nj] - e[1]),
                                        ng, ni, nj, nd))
        return None, None

    def simplify(path):
        pts = [(xs[i], ys[j]) for i, j in path]
        out = [pts[0]]
        for k in range(1, len(pts) - 1):
            a, b, c = out[-1], pts[k], pts[k + 1]
            if (abs(a[0] - b[0]) < 1e-9 and abs(b[0] - c[0]) < 1e-9) or \
               (abs(a[1] - b[1]) < 1e-9 and abs(b[1] - c[1]) < 1e-9):
                continue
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
        res.append((round(cost, 1), ln, len(pts) - 2, ncross, sh, eh, pts))
    res.sort()
    return res[:top_k], len(starts), len(ends)


def evaluate(fzz, pts, start_ref, end_ref):
    """给一条**折线**打分（口径与 `solve` 的代价**完全同一套** ✓）—— 用来公平对比"现在这根 vs 算出来的那根"

    ⇒ (代价, 长度, 拐弯, 交叉, 穿本体?, 压到的已占孔列表, 压到的空孔数)
    """
    links, plugged = BC.load(fzz)
    off = BC.board_off(fzz, quiet=True)
    boxes = BC.part_boxes(fzz)
    holes, _buses = board_buses(fzz)
    drop = {id(lk) for lk in links
            if start_ref in [x[0] for x in lk.holes] and end_ref in [x[0] for x in lk.holes]}
    others, wire_ends = [], set()
    for lk in links:
        if lk.legend or id(lk) in drop:
            continue
        for a, b in lk.segs:
            others.append((lk.wids[0], a, b))
        wire_ends |= {x[0] for x in lk.holes}
    occupied = set(plugged) | wire_ends
    hp = {h: BC.hole_xy(h, off) for h in holes}
    hp = {h: p for h, p in hp.items() if p}
    mine = {start_ref, end_ref}
    segs = list(zip(pts[:-1], pts[1:]))
    ln = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs)
    ncross, hits, occl, freehits, hug = 0, False, [], 0, 0
    for a, b in segs:
        for _, box in boxes:
            if BC.seg_hits_box(a, b, box):
                hits = True
            if box[0] - HUG_D < max(a[0], b[0]) and min(a[0], b[0]) < box[2] + HUG_D and \
               box[1] - HUG_D < max(a[1], b[1]) and min(a[1], b[1]) < box[3] + HUG_D:
                hug += 1
        for _, p, q in others:
            if seg_crosses(a, b, p, q):
                ncross += 1
            elif BC.point_seg_dist(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), p, q) < HUG_D:
                hug += 1
        for h, p in hp.items():
            if h in mine:
                continue
            if BC.obscures(a, b, p) >= BC.OBSCURE_LIMIT:
                if h in occupied:
                    occl.append(h)
                else:
                    freehits += 1
    cost = ln + TURN * (len(segs) - 1) + CROSS * ncross + HUG * hug + HOLE_PEN * freehits
    return round(cost, 1), ln, len(segs) - 1, ncross, hits, sorted(set(occl)), freehits


def check(fzz, tol=8.0, max_pairs=60):
    """**闸门模式**：把图上每根「两头都是孔」的导线跟模型的最优解比 —— 超差就报出来 ✗

    用户 2026-12-19：「这类问题反复出现，真的无解吗？」
    ⇒ 解 = 把"手写的那根是不是已经最优"变成**机器能查的一句话**：
      每根线都拿 `evaluate()`（同一套代价）跟 `solve()` 的最优解比，`现在 − 最优 > tol` 就点名。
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
    links, _plugged = BC.load(fzz)
    bad, n = [], 0
    for lk in links:
        if lk.legend:
            continue
        hs = [h[0] for h in lk.holes]
        if len(hs) != 2:
            continue
        n += 1
        pts = [lk.segs[0][0]] + [b for a, b in lk.segs]
        cur = evaluate(fzz, pts, hs[0], hs[1])[0]
        res, _ns, _ne = solve(fzz, hs[0], hs[1], 1, max_pairs)
        if not res:
            continue
        best = res[0][0]
        if cur - best > tol:
            bad.append((cur - best, ",".join(lk.wids), hs, cur, res[0]))
    bad.sort(reverse=True)
    return bad, n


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
    ap.add_argument("--tol", type=float, default=8.0)
    a = ap.parse_args(argv)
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
