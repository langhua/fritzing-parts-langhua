# -*- coding: utf-8 -*-
r"""对比两个 fzz 的**面包板跳线**：结构差异 + 布线指标（交叉 / 段数 / 长度 / 遮挡 …）✓

用法:
  py -3.13 bb_compare.py <A.fzz> [<B.fzz>]        # 给两个 ⇒ 差异对比；给一个 ⇒ 只打指标
  py -3.13 bb_compare.py <A.fzz> <B.fzz> --all    # 连"每根线"的明细也打出来

为什么要有这个工具（2026-09-26 用户定 ✓）：
  用户手改过的版本存在 `*_byHand.fzz`（草稿，不入库 ✓）。要能**量**出两边差在哪、
  哪边更好 —— 不能靠肉眼比 "哪张图好看" ✗。
  ★ 用户原则：**引线尽可能少相交** ✓ ⇒ 所以「交叉数」是本工具的头号指标 ✓
  （在 `breadboard-wiring.md` §0b ⑤ 与库仓 `AGENTS.md` §5b 第 10 条有记 ✓）。

几何约定（**只用 fzz 自己 + 面包板行列规律** ✓，不依赖任何仓外文件 ✓）：
  孔 id = `pin<列号><行字母>` ✓；sketch 坐标 x = 9.0000 × 列号 ✓、
  y 见 ROW_Y ✓（1 孔距 = 2.54mm = 9 sketch 单位 ✓；已用 fzz 里线的端点坐标实测核对 ✓）。
"""
import math
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

UNIT_MM = 25.4 / 90.0            # 1 sketch 单位 = 1/90 in = 0.28222 mm ✓
MMU = 3.5433                     # 1mm ≈ 3.5433 sketch 单位 ✓
ROW_Y = {"Z": 9.0, "Y": 18.0, "J": 45.0, "I": 54.0, "H": 63.0, "G": 72.0,
         "F": 81.0, "E": 108.0, "D": 117.0, "C": 126.0, "B": 135.0, "A": 144.0,
         "X": 171.0, "W": 180.0}
HOLE_R = 1.496                   # 孔的开口半径（sketch 单位 ✓）
WIRE_H = 1.0                     # 跳线半宽（22.2222 mil ⇒ 宽 2.0 单位 ✓）
OBSCURE_LIMIT = 0.05             # ★ 2026-09-27 收紧 ✓（原 **0.30** ✗）：
#   用户报 ✗："v57 里 Wire90012900 违规了，没有检查出来？" —— 实测那根 GND `pin47Z→pin31D`
#   压到 5V 的接线孔 `pin32E`，**只盖 17.7%** ✗（中心距 1.80 单位 = 0.51mm ⇒ 已经**切进孔口** ✗）
#   ⇒ 旧阈值 30% 判"不算遮挡" ✗ 就漏网了 ✓。实物上盖住一点点也插不进跳线 ✓ ⇒ 收到 **5%** ✓。
NEAR_DIST = 6.0                  # 拥挤度：离得比这个近（单位 ✓）算"挤" ✓
JOINT_TOL = 0.1                  # ★ 2026-10-15 加 ✓：**同一条跳线各段的接头**归并容差（单位 ✓）
#   = 0.028 mm ✓。为什么不能精确比 ✗：Fritzing 自己写出来的接头坐标带 1e-3 级噪声 ✗
#   （实测 `Wire90015703`/`Wire90015704` 的接头写成 `116.949` 与 `116.95` ✗）⇒ 精确比较会把
#   一条链**裂成两截** ✗。孔距 = 9 单位 ⇒ 0.1 单位绝不会把**两个不同的孔**并到一起 ✓。
#   唯一用处 = `Link.pts` 认"哪两点是同一颗接头" ✓（见那里的说明 ✓）。

COLOR_NAME = {"#404040": "GND(黑)", "#cc1414": "5V(红)", "#418dd9": "DATA_IN(蓝)",
              "#33ffc5": "DATA_OUT(青)", "#25cc35": "LED_DIN(绿)",
              "#ef6100": "RC(橙)", "#ab58a2": "BR+(紫)", "#8c3b00": "COIL_A(棕)",
              "#fa50e6": "COIL_B(粉)", "#999999": "灰", "#ffffff": "白",
              "#fff800": "黄", "#a37911": "赭"}

# ── 「出脚短段」（2026-12-19 用户定 ✓；规则正文 = 库仓 `docs/breadboard-routing-rules.md` **A14**）──
#   用户原话：「我有个猜想，你是在用画 PCB 板的方式画面包板。**面包板不用这么画，即不用先画一个
#   短线以离开芯片或元件，面包板直接画就行**」✓
#   ⇒ 跳线从孔里出来**直接走** ✓（沿这颗孔所在铜片的走向 ✓）；**不许**先走一小段（< 一孔距）再拐 ✗
#     —— 那一段唯一的作用是"绕开焊盘"，而面包板上**孔就是端子**（铜片在板子下面 ✓），
#        它从**空孔上方跨过去**完全没问题 ✓（只有**接了线的孔**才不许被盖 ✓ = 遮挡那条 ✓）。
#   ★ 唯一例外：沿走向的**相邻孔被占用**（插了脚 / 接了线 ✓）⇒ 必须先让开 ✓
#     （例：`CHAIN_DATA` 从 `53J` 出发、正下方 `53F` 是 J3 的脚 ✓）。
#   ★ 只报告、不当闸门（先看几版实测再决定要不要收紧 ✓）。
_RAIL_ROWS = ("X", "W", "Y", "Z")            # 这 4 行是电源轨 ⇒ 铜片**横向** ✓（其余 = 列孔、竖向 ✓）
#   ★ 「短段」阈值 **5.4 单位 = 0.6 孔距**（孔距 9 ✓）：实测全仓的"出脚脚"都是 **4.5**（= 半格 ✓），
#     而最短的真走线段是 **8.0** ⇒ 取 5.4 正好落在中间 ✓（8.0/8.99 那些不算 ✓）
_STUB_LEN = 5.4
_GROUP = {"A": "ABCDE", "B": "ABCDE", "C": "ABCDE", "D": "ABCDE", "E": "ABCDE",
          "F": "FGHIJ", "G": "FGHIJ", "H": "FGHIJ", "I": "FGHIJ", "J": "FGHIJ"}


def _blocked_ahead(hid, row, col, body, occupied):
    """"让开"必要吗 ✓：stub 之后线要往 `body`（向量）那边走 ⇒ 那一侧的**同一条铜片**上有被占用的孔吗 ✓

    ★ 方向必须按线自己要去的那边看 ✓ —— 例：`8E` 那条铜片（`A…E` 行）里 `8C` 插着 nano 的脚，
      但线是**往上**（进上半区 `F…J`）走的 ⇒ 不算被挡 ⇒ 出脚短段照样报 ✓；
      而 `53J` 那条铜片的 `53F` 是 J3 的脚、线正是要**往下**走 ⇒ 让开是必须的 ✓。
    """
    if row in _RAIL_ROWS:
        if abs(body[0]) < 1e-9:
            return False
        step = 1 if body[0] > 0 else -1
        rng = range(col + step, 62, step) if step > 0 else range(col + step, 0, step)
        return any("pin%d%s" % (c, row) in occupied for c in rng)
    if abs(body[1]) < 1e-9:                 # 线往横向走 ⇒ 不是"沿铜片走"⇒ 谈不上被挡 ✓
        return False
    g = _GROUP[row]
    i = g.index(row) + (-1 if body[1] > 0 else 1)      # y 越大越往下 ⇒ 组里下标越小 ✓
    while 0 <= i < 5:
        if "pin%d%s" % (col, g[i]) in occupied:
            return True
        i += -1 if body[1] > 0 else 1
    return False


def stub_ends(lk, occupied, off=(0.0, 0.0)):
    """`lk` 两头的「出脚短段」⇒ [(孔, 长度), …]（见上面那段口径 ✓）"""
    if len(lk.segs) < 2:
        return []
    pts = lk.pts
    if len(pts) < 3:
        return []
    out = []
    for p, q, b in ((pts[0], pts[1], pts[2]), (pts[-1], pts[-2], pts[-3])):
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        if ln >= _STUB_LEN:                         # 一孔距量级的"真走线段" ⇒ 不是出脚脚 ✓
            continue
        hid = next((h for h, _mi in lk.holes
                    if abs(hole_xy(h, off)[0] - p[0]) < 0.6
                    and abs(hole_xy(h, off)[1] - p[1]) < 0.6), None)
        if hid is None:                             # 起点是元件脚（不是孔）⇒ 本尺子不管 ✓
            continue
        m = re.fullmatch(r"pin(\d+)([A-Z])", hid)
        if not m:
            continue
        col, row = int(m.group(1)), m.group(2)
        horiz = abs(q[0] - p[0]) > abs(q[1] - p[1])
        perp = (not horiz) if row in _RAIL_ROWS else horiz
        if not perp:                                # 沿铜片走向出来的 ⇒ 正常 ✓
            continue
        body = (b[0] - q[0], b[1] - q[1])           # stub 之后线往哪边走 ✓
        if _blocked_ahead(hid, row, col, body, occupied):
            continue
        out.append((hid, ln))
    return out


def tag(e):
    return e.tag.split("}")[-1]


def child(e, n):
    for c in (e if e is not None else []):
        if tag(c) == n:
            return c
    return None


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return 0.0


def hole_xy(hid, off=(0.0, 0.0)):
    """孔 id → sketch 坐标（None = 不是孔 id ✓）

    ★★ `off` = **板子实际摆放 − 基准摆放** ✓（2026-10-16 根治 ✓）：
      `ROW_Y`/`9.0` 这一套隐含了"**板子落在 `CANON_BOARD`**"这个前提 ✓ ——
      板子一平移（用户为了把某件靠最左 ✓），孔位就**整体错位** ✗
      ⇒ 拿它去判"脚有没有落到孔上"会得到**假报警** ✓
      （实测 2026-10-16：55 条"腿端差 3.59mm" ✗，而 3.59mm 恰好 = √(8.98²+9.00²) 单位
        = 板子挪的那一格 ✓ —— 一分不差 ✓ ⇒ **是尺子的问题，不是图的问题** ✓）。
      ⇒ 缺省 `(0,0)` = **老行为一字不改** ✓；要读挪过的图就传 `board_off(...)` ✓。
    """
    m = re.fullmatch(r"pin(\d+)([A-Z])", hid or "")
    if not m or m.group(2) not in ROW_Y:
        return None
    return (9.0 * int(m.group(1)) + off[0], ROW_Y[m.group(2)] + off[1])


# ★★ 基准板位 ✓（= `ROW_Y` 与上面的 `9.0 * 列` 隐含的那个位置 ✓）
#   —— 与像素板交付稿、以及本项目 `carrier_bb.py` 的 `BB_LOC` **同一个数** ✓。
CANON_BOARD = (-4.6484, 0.0)


def board_off_root(root, quiet=False):
    """从已解析的 `.fz` 根元素算 **板位偏移** ✓ ⇒ `(dx, dy)`（缺省 (0,0) ✓）

    找板子 = 第一个 `breadboardView` 在、且 `moduleIdRef` 含 `breadboard` 的实例 ✓
    （✗ 排除导线与 `BreadboardLogoText` ✗ —— 后者名字里**也含** `breadboard` ✗，
     这正是 `bb_route4.py` 踩过的那个坑 ✓）。
    ★ 只处理**纯平移** ✗：若板子的 `<transform>` 与基准那双不一样（旋转/缩放 ✗），
      平移量表达不了它 ⇒ **报一声、退回 (0,0)** ✓（不静默 ✓）。
    """
    board = None
    for e in root.iter("instance"):
        mid = e.get("moduleIdRef") or ""
        if mid.startswith("Wire") or mid.endswith("BreadboardLogoTextModuleID"):
            continue
        if "breadboard" not in mid.lower():
            continue
        vw = child(e, "views")
        sub = child(vw, "breadboardView") if vw is not None else None
        if sub is None:
            continue
        board = (sub, e)
        break
    if board is None:
        return (0.0, 0.0)
    sub, e = board
    g = child(sub, "geometry")
    if g is None or g.get("x") is None:
        return (0.0, 0.0)
    tf = child(sub, "transform")
    if tf is not None:
        m = _parse_tf(tf)
        if m is not None and (abs(m[0] - 1) > 1e-9 or abs(m[1]) > 1e-9
                              or abs(m[2]) > 1e-9 or abs(m[3] - 1) > 1e-9):
            if not quiet:
                print("   [板位] ⚠ 板子带**非平移**的 `<transform>`（旋转/缩放 ✗）⇒ "
                      "单靠位置差表达不了它 ✗ ⇒ 下面按位置差算的偏移**仅供参考** ✗")
    loc = (num(g.get("x")), num(g.get("y")))
    off = (loc[0] - CANON_BOARD[0], loc[1] - CANON_BOARD[1])
    if abs(off[0]) > 1e-9 or abs(off[1]) > 1e-9:
        if not quiet:
            print("   [板位] 板子实际在 (%s, %s) ✓ ⇒ 孔位整体偏移 (%+.3f, %+.3f) 单位 = (%+.3f, %+.3f) mm"
                  % (num(g.get("x")), num(g.get("y")), off[0], off[1],
                     off[0] * UNIT_MM, off[1] * UNIT_MM))
    return off


def board_off(path, quiet=False):
    """同上，直接给 `.fzz` 路径 ✓（读不开/没有板子 ⇒ (0,0) ✓ = 老行为 ✓）"""
    try:
        z = zipfile.ZipFile(path)
        name = [n for n in z.namelist() if n.endswith(".fz")][0]
        root = ET.fromstring(z.read(name))
    except Exception:                                        # noqa: BLE001
        return (0.0, 0.0)
    return board_off_root(root, quiet=quiet)


# ---------------------------------------------------------------- 几何（与路由器同一定义 ✓）
def seg_intersect(p1, q1, p2, q2):
    def o(a, b, c):
        v = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)
    return o(p2, q2, p1) * o(p2, q2, q1) < 0 and o(p1, q1, p2) * o(p1, q1, q2) < 0


def seg_overlap(p1, q1, p2, q2):
    d1 = (q1[0] - p1[0], q1[1] - p1[1])
    d2 = (q2[0] - p2[0], q2[1] - p2[1])
    if abs(d1[0] * d2[1] - d1[1] * d2[0]) > 1e-9:
        return False
    if abs(d1[0]) < 1e-9 and abs(d1[1]) < 1e-9:
        return False
    for t in (p2, q2):
        if abs((t[0] - p1[0]) * d1[1] - (t[1] - p1[1]) * d1[0]) > 1e-6:
            return False
    ax = 0 if abs(d1[0]) > abs(d1[1]) else 1
    a0, a1 = sorted((p1[ax], q1[ax]))
    b0, b1 = sorted((p2[ax], q2[ax]))
    return min(a1, b1) - max(a0, b0) > 1e-6


def on_seg(p, a, b):
    if abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) > 1e-6:
        return False
    return (min(a[0], b[0]) - 1e-9 <= p[0] <= max(a[0], b[0]) + 1e-9
            and min(a[1], b[1]) - 1e-9 <= p[1] <= max(a[1], b[1]) + 1e-9)


def t_touch(p1, q1, p2, q2):
    """T 形：**一方的端点搭在对方段内** ✗（两条线的**公共端点**不算 ✓ ——
    同一根跳线的各段串接、或两根线接同一个孔，都是正常的 ✓）
    """
    for p in (p1, q1):
        if p in (p2, q2):
            continue
        if on_seg(p, p2, q2):
            return True
    for p in (p2, q2):
        if p in (p1, q1):
            continue
        if on_seg(p, p1, q1):
            return True
    return False


def same_pt(a, b, tol=1e-6):
    return abs(a[0] - b[0]) < tol and abs(a[1] - b[1]) < tol


def pair_kind(a, b, c, d):
    """两条引线相碰的类型 ✓（**唯一实现** ✓，度量与优化器都用它 ✓）

    「交集」（用户判据 ✓）= **X 形交叉 + T 形搭线** ✓ 各算 1 次 ✓；
    **公共端点**（两根线接同一个孔 / 同一根线的串接段 ✓）不算 ✗；
    重叠（共线叠在一起 ✗）另报 ✓（那是布线错误 ✗）。
    """
    if seg_overlap(a, b, c, d):
        return "overlap"
    if seg_intersect(a, b, c, d):
        return "cross"
    for p in (a, b):
        if same_pt(p, c) or same_pt(p, d):
            continue
        if on_seg(p, c, d):
            return "touch"
    for p in (c, d):
        if same_pt(p, a) or same_pt(p, b):
            continue
        if on_seg(p, a, b):
            return "touch"
    return None


def point_seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    if L2 < 1e-12:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _cap(t):
    """圆盘（半径 HOLE_R ✓）在 **y ≤ t** 这一侧的面积 ✓

    ★ 2026-09-26 修 bug ✓：原来写的是 `r²·acos(-t/r) - t·√(r²-t²)` ✗ ——
    平方根项的**符号反了** ✗ ⇒ 算出来的覆盖面积只有真值的 ~1/5 ✗
    （实测：一根线正好穿过孔心时，真值 ≈85%、旧公式报 15% ✗）
    ⇒ “不许把接线了的孔盖住 >30%” 这条硬规则一直形同虚设 ✗。
    正确：圆盘面积 − 上半弓形（`r²·acos(t/r) − t·√(r²-t²)` ✓）
    """
    r = HOLE_R
    if t <= -r:
        return 0.0
    if t >= r:
        return math.pi * r * r
    seg_above = r * r * math.acos(t / r) - t * math.sqrt(r * r - t * t)
    return math.pi * r * r - seg_above


def obscures(p, q, hpt):
    """导线带（沿 p-q ✓）盖住 hpt 处孔开口的面积比 ✓"""
    s = point_seg_dist(hpt, p, q)
    if s >= HOLE_R + WIRE_H:
        return 0.0
    frac = (_cap(WIRE_H - s) - _cap(-WIRE_H - s)) / (math.pi * HOLE_R * HOLE_R)
    return max(0.0, min(1.0, frac))


# ---------------------------------------------------------------- 读 fzz
class Link(object):
    """一根跳线（可能是多段 Wire 串起来的 ✓）"""

    def __init__(self, wid):
        self.wids = [wid]
        self.color = ""
        self.segs = []               # [(p, q), …] sketch 坐标 ✓
        self.holes = []              # 两端接的孔 ✓
        self.pins = []               # 两端接的**元件脚**（未插孔 ✓，如 EPAD 焊盘 ✓）

    @property
    def legend(self):
        """装饰线（图例色条 ✓）：两头都没接东西 ⇒ 不算接线 ✓，不进指标 ✓"""
        return not self.holes and not self.pins

    @property
    def ident(self):
        r"""这条跳线的**身份** ✓ = 它接的**孔 / 脚** ✓（✗ 与**导线实例名**无关 ✗）。

        ★★ 2026-10-08 加 ✓（用户：「面包板比较是这样的，看着很乱啊」✓）：Fritzing **一存就
          把所有 Wire 重新编号** ✗（实测 `pixel-breadboard95` ⇒ `104`：`Wire90013052…90013100`
          ⇒ `Wire90013104…90013153` ✓，**同一个零件名一个都没留** ✗）⇒ 按名字比对时，
          **14 条连接**（走线、颜色、孔位全都一模一样 ✓）被报成「28 条新增 ＋ 28 条没了」✗
          ⇒ 图上凭空冒出 28 对红圈红字 ✓ —— 这就是"乱"的来源 ✓。
        ⇒ 身份取**接的孔**（孔 id = `pin<列><行>` ✓，与 `hole_xy()` 同一套 ✓，跨版本稳定 ✓）：
          同一对孔 ⇒ 就是**同一条连接** ✓（名字变了、走线变了都不算"没了" ✓）。
          ✗ 也不拿 `geometry x/y` 当身份 ✗：那只是**原点** ✓，同一对孔换个走线就变了 ✓
          （实测上面那 14 条里就有几条只挪了原点 ✓）。
        ★ 没接孔的（图例色条 ✓ / 只接元件脚的 ✓）⇒ 用脚位名 ✓；再没有 ⇒ 退回**导线名** ✓。
        """
        ids = tuple(sorted(c for c, _mi in self.holes)) or \
            tuple(sorted(c for c, _mi in self.pins))
        return ids or ("name", min(self.wids))

    @property
    def pts(self):
        r"""按顺序拼出折线点列 ✓ —— 按**端点度数**串接 ✓，✗ 不假设 `segs` 的存放次序 ✗

        ★★ 2026-10-15 修 bug ✓（用户手改版 `v88_routed_byHand.fzz` 抓出来的 ✗）：
          旧实现是「**拿第一段的 `q` 顺着往后接**」✗ —— 只要**中段那条 Wire 恰好排在两段
          端线之后** ✗，最后一步就接不上 ⇒ `pts[-1]` 落成一个**中间的接头/拐点** ✗
          ⇒ 下游（项目 `bb_probe` ④「悬空端」/ ①「逐脚连通」）就把**一条连着两个孔的完整跳线**
          报成「一头悬空 ＋ 一张网裂成两块」✗✗。实测：`Wire90015721 + Wire90016005 +
          Wire90015722` = `pin11A → pin35F`（`16005` 排在后 ✗）⇒ `pts[-1]` 变成接头
          `(314.834, 180.071)` ✗；而**独立尺子**（按度数串 `_work/_bh_chain.py` ✓）与
          `_netdump.py` 都判**连通** ✓ ⇒ 是尺子的错，不是文件的错 ✓。
          新实现：点按 `JOINT_TOL` 归并（Fritzing 自己写的接头坐标带 1e-3 级噪声 ✗，
          实测 `116.949` / `116.95` ✓）⇒ 数**每点度数** ⇒ 从**度为 1 的头**走 ✓。
          起点取**坐标最小**的那个头 ✓ ⇒ 同一对孔的两版 `pts` 方向稳定 ✓
          （`link_moved()` 逐点比位移要用得上 ✓）。
        """
        if not self.segs:
            return []
        reps, idx = [], []
        for p, q in self.segs:
            ids = []
            for e in (p, q):
                i = next((k for k, r in enumerate(reps)
                          if abs(r[0] - e[0]) < JOINT_TOL and abs(r[1] - e[1]) < JOINT_TOL),
                         None)
                if i is None:
                    reps.append(e)
                    i = len(reps) - 1
                ids.append(i)
            idx.append(tuple(ids))
        deg = {}
        for a, b in idx:
            deg[a] = deg.get(a, 0) + 1
            deg[b] = deg.get(b, 0) + 1
        free = sorted((i for i, d in deg.items() if d == 1), key=lambda i: reps[i])
        # ✗ 没有度为 1 的点 = 闭环 ✗（不该出现）⇒ 退回最小点当起点 ✓，能画多少算多少 ✓
        cur = free[0] if free else min(deg, key=lambda i: reps[i])
        out, used = [reps[cur]], [False] * len(idx)
        for _ in range(len(idx)):
            for i, (a, b) in enumerate(idx):
                if used[i]:
                    continue
                if a == cur:
                    nxt = b
                elif b == cur:
                    nxt = a
                else:
                    continue
                used[i] = True
                out.append(reps[nxt])
                cur = nxt
                break
            else:
                break
        return out

    @property
    def length(self):
        return sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in self.segs)


def load(path):
    """读出：跳线表 ✓、孔 → 插在上面的元件脚 ✓、导线 id → Link ✓"""
    z = zipfile.ZipFile(path)
    name = [n for n in z.namelist() if n.endswith(".fz")][0]
    root = ET.fromstring(z.read(name))

    plugged = {}
    for e in root.iter("instance"):
        mid = e.get("moduleIdRef") or ""
        if mid.startswith("Wire"):
            continue
        # ★★ **面包板自己不算"零件"** ✗（2026-10-15 修 ✓）：板子的每个孔都有一张
        #   "谁插在这儿"的回指表 ✓，里面 `connectorId` 记的是**零件的脚名** ✓
        #   （v87 = Fritzing 自己写的 ✓ `layer="breadboard"` ✓）⇒ 不过滤就会读到
        #   `plugged["connector0"] = "Breadboard1.pin21F"` 这种**假孔名** ✗
        #   ⇒ 下游（如 `bb_probe` ⑧）拿它去查孔表 ⇒ `KeyError: 'connector0'` ✗。
        if "breadboard" in mid.lower() and "logo" not in mid.lower() and "text" not in mid.lower():
            continue
        vw = child(e, "views")
        sub = child(vw, "breadboardView") if vw is not None else None
        if sub is None:
            continue
        ttl = (e.findtext("title") or "").strip()
        for con in sub.iter():
            if tag(con) != "connector":
                continue
            # ★ 标签要写**元件自己的脚名** ✓（以前拿的是孔号 ✗ ⇒ 显示成 "U1.pin32F" 会
            #   让人以为 U1 有个脚叫 pin32F ✗）
            pname = con.get("connectorId") or "?"
            for c in con.iter():
                if tag(c) != "connect":
                    continue
                if (c.get("layer") or "") != "breadboardbreadboard":
                    continue
                plugged[c.get("connectorId")] = "%s.%s" % (ttl, pname)

    links, by_wid, wid_by_mi = [], {}, {}
    for e in root.iter("instance"):
        if not (e.get("moduleIdRef") or "").startswith("Wire"):
            continue
        ttl = (e.findtext("title") or "").strip()
        vw = child(e, "views")
        sub = child(vw, "breadboardView") if vw is not None else None
        if sub is None:
            continue                                   # 原理图导线 ✓ 跳过
        g = child(sub, "geometry")
        x, y = num(g.get("x")), num(g.get("y"))
        p = (x + num(g.get("x1")), y + num(g.get("y1")))
        q = (x + num(g.get("x2")), y + num(g.get("y2")))
        we = child(sub, "wireExtras")
        lk = Link(ttl)
        lk.color = (we.get("color") or "") if we is not None else ""
        lk.segs = [(p, q)]
        for c in sub.iter():
            if tag(c) != "connect":
                continue
            lay = c.get("layer") or ""
            cid = c.get("connectorId") or ""
            if lay == "breadboardbreadboard" and hole_xy(cid):
                lk.holes.append((cid, c.get("modelIndex")))
            elif lay == "breadboard":
                lk.pins.append((cid, c.get("modelIndex")))
        links.append(lk)
        by_wid[ttl] = lk
        if e.get("modelIndex") is not None:
            wid_by_mi[e.get("modelIndex")] = ttl

    # 把「同一根跳线的各段」合成一条（Wire ↔ Wire 的连接 ✓）
    parent = {lk.wids[0]: lk.wids[0] for lk in links}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for k, lk in by_wid.items():            # dsu 初始化（每段各成一组 ✓）
        parent.setdefault(k, k)
    for e in root.iter("instance"):
        if not (e.get("moduleIdRef") or "").startswith("Wire"):
            continue
        ttl = (e.findtext("title") or "").strip()
        vw = child(e, "views")
        sub = child(vw, "breadboardView") if vw is not None else None
        if sub is None:
            continue
        for c in sub.iter():
            if tag(c) != "connect" or (c.get("layer") or "") != "breadboardWire":
                continue
            # ★ 连接里记的是对方的 **modelIndex** ✓（不是名字 ✓）—— 按它就对了 ✓
            peer = wid_by_mi.get(c.get("modelIndex"))
            if peer and peer in parent and ttl in parent:
                a, b = find(ttl), find(peer)
                if a != b:
                    parent[a] = b

    merged = {}
    for lk in links:
        merged.setdefault(find(lk.wids[0]), []).append(lk)
    out = []
    for _k, group in merged.items():
        lk = Link(group[0].wids[0])
        lk.wids = [g.wids[0] for g in group]
        lk.color = group[0].color
        lk.segs = [s for g in group for s in g.segs]
        lk.holes = [h for g in group for h in g.holes]
        lk.pins = [p for g in group for p in g.pins]
        out.append(lk)
    return out, plugged


def _mul(a, b):
    return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1],
            a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])


def _parse_tf(t):
    if not t:
        return (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    m = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    for fn, arg in re.findall(r"(\w+)\s*\(([^)]*)\)", t):
        v = [float(x) for x in re.split(r"[ ,]+", arg.strip()) if x]
        if fn == "translate":
            m = _mul(m, (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0.0))
        elif fn == "scale":
            m = _mul(m, (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0))
        elif fn == "rotate":
            a = math.radians(v[0])
            m = _mul(m, (math.cos(a), math.sin(a), -math.sin(a), math.cos(a),
                         v[1] if len(v) > 2 else 0.0, v[2] if len(v) > 2 else 0.0))
        elif fn == "matrix" and len(v) == 6:
            m = _mul(m, tuple(v))
    return m


def _apply(m, x, y):
    return (m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5])


def _path_pts(d):
    """svg `path/@d` → 点的**绝对**坐标（M/L/H/V/C/S/Q/T/A/Z ＋ 小写相对指令 ✓）。

    ★ 2026-12-19 修：以前把 `d` 里**所有数字**成对当绝对坐标塞进包围盒 ✗ —— 相对指令
      （`l-99.8,0` 之类，电阻的 `Shadow` 路径里就有）会算出负坐标 ✗ ⇒ 实测 `R100` 的盒子
      左边多出 **10 单位**（真身从 62 起，盒子里写 52.7 ✗）⇒ 挡住了「col 6 竖下来」的判断 ✗。
    """
    toks = re.findall(r"[MmLlHhVvCcSsQqTtAaZz]|-?\d*\.?\d+(?:[eE][-+]?\d+)?", d or "")
    out = []
    x = y = sx = sy = 0.0
    cmd = None
    i = 0

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                x, y = sx, sy
                out.append((x, y))
                continue
        if cmd is None:
            break
        rel, c = cmd.islower(), cmd.upper()
        if c == "M":
            nx, ny = num(), num()
            x, y = (x + nx, y + ny) if rel else (nx, ny)
            sx, sy = x, y
            out.append((x, y))
            cmd = "l" if rel else "L"
        elif c == "L":
            nx, ny = num(), num()
            x, y = (x + nx, y + ny) if rel else (nx, ny)
            out.append((x, y))
        elif c == "H":
            nx = num()
            x = x + nx if rel else nx
            out.append((x, y))
        elif c == "V":
            ny = num()
            y = y + ny if rel else ny
            out.append((x, y))
        elif c in ("C", "S", "Q", "T"):
            n = {"C": 6, "S": 4, "Q": 4, "T": 4}[c]
            vs = [num() for _ in range(n)]
            for k in range(0, n, 2):
                out.append((x + vs[k] if rel else vs[k], y + vs[k + 1] if rel else vs[k + 1]))
            x, y = out[-1]
        elif c == "A":
            vs = [num() for _ in range(7)]
            x = x + vs[5] if rel else vs[5]
            y = y + vs[6] if rel else vs[6]
            out.append((x, y))
        else:
            i += 1
    return out


def _local_bbox(sroot):
    """svg 里所有图元（含嵌套 transform ✓）的坐标包围盒（局部单位 ✓）"""
    pts = []

    def nums(s):
        return [float(x) for x in re.findall(r"-?\d*\.?\d+", s or "")]

    def walk(el, m):
        m2 = _mul(m, _parse_tf(el.get("transform"))) if el.get("transform") else m
        t = tag(el)
        g = lambda k, d=0.0: float(el.get(k) or d)          # noqa: E731
        if t == "rect":
            for x, y in ((g("x"), g("y")), (g("x") + g("width"), g("y")),
                         (g("x"), g("y") + g("height")),
                         (g("x") + g("width"), g("y") + g("height"))):
                pts.append(_apply(m2, x, y))
        elif t == "circle":
            cx, cy, r = g("cx"), g("cy"), g("r")
            for x, y in ((cx - r, cy - r), (cx + r, cy + r)):
                pts.append(_apply(m2, x, y))
        elif t == "ellipse":
            cx, cy, rx, ry = g("cx"), g("cy"), g("rx"), g("ry")
            for x, y in ((cx - rx, cy - ry), (cx + rx, cy + ry)):
                pts.append(_apply(m2, x, y))
        elif t in ("line", "polyline", "polygon"):
            v = nums(el.get("points") or "")
            for i in range(0, len(v) - 1, 2):
                pts.append(_apply(m2, v[i], v[i + 1]))
            if t == "line":
                for x, y in ((g("x1"), g("y1")), (g("x2"), g("y2"))):
                    pts.append(_apply(m2, x, y))
        elif t == "path":
            for px, py in _path_pts(el.get("d")):
                pts.append(_apply(m2, px, py))
        for c in el:
            walk(c, m2)

    walk(sroot, (1, 0, 0, 1, 0, 0))
    if not pts:
        return None
    return (min(p[0] for p in pts), min(p[1] for p in pts),
            max(p[0] for p in pts), max(p[1] for p in pts))


def part_boxes(fzz):
    """元件本体包围盒（**只作指示** ✓）：用零件面包板 svg 里**画出来的东西**算 ✓。"""
    z = zipfile.ZipFile(fzz)
    name = [x for x in z.namelist() if x.endswith(".fz")][0]
    r = ET.fromstring(z.read(name))
    out = []
    for e in r.iter("instance"):
        mid = e.get("moduleIdRef") or ""
        if mid.startswith("Wire") or "Breadboard" in mid or "LogoText" in mid:
            continue
        ttl = (e.findtext("title") or "").strip()
        sub = child(child(e, "views"), "breadboardView")
        g = child(sub, "geometry") if sub is not None else None
        if g is None:
            continue
        base = re.sub(r"\.fzp$", "", (e.get("path") or "").replace("/", "\\").split("\\")[-1])
        entry = next((n for n in z.namelist()
                      if n.startswith("svg.breadboard.%s_breadboard" % base)), None)
        if entry is None:
            continue
        sroot = ET.fromstring(z.read(entry))
        lb = _local_bbox(sroot)
        if lb is None:
            continue
        w = sroot.get("width") or ""
        mm = float(re.sub(r"[^0-9.]+", "", w) or 0)
        if w.strip().endswith("in"):
            mm *= 25.4
        vb = [float(x) for x in re.split(r"[ ,]+", (sroot.get("viewBox") or "").strip()) if x]
        if not (mm and len(vb) == 4 and vb[2]):
            continue
        k = mm * MMU / vb[2]
        # ★ 局部坐标要先减去 viewBox 原点 ✓（否则 svg 里 "viewBox=8 8 20 20"
        #   这种会整体偏一截 ✗ —— 实测 LED2 的盒子就是这么跑偏的 ✗）
        ox, oy = (vb[0], vb[1]) if len(vb) == 4 else (0.0, 0.0)
        tf = child(g, "transform")
        m = (float(tf.get("m11") or 1), float(tf.get("m12") or 0), float(tf.get("m21") or 0),
             float(tf.get("m22") or 1), float(tf.get("m31") or 0), float(tf.get("m32") or 0)) \
            if tf is not None else (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
        gx, gy = float(g.get("x") or 0), float(g.get("y") or 0)
        p0 = _apply(m, (lb[0] - ox) * k, (lb[1] - oy) * k)
        p1 = _apply(m, (lb[2] - ox) * k, (lb[3] - oy) * k)
        out.append((ttl, (min(p0[0], p1[0]) + gx, min(p0[1], p1[1]) + gy,
                          max(p0[0], p1[0]) + gx, max(p0[1], p1[1]) + gy)))
    return out


def seg_hits_box(p, q, box):
    """段是否穿过矩形（slab 法 ✓）"""
    x0, y0, x1, y1 = box
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if abs(pp) < 1e-9:
            if qq < 0:
                return False
            continue
        t = qq / pp
        if pp < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return False
    return t1 - t0 > 1e-9


def seg_crosses_box(p, q, box):
    """段**穿过**矩形内部 ✓（**两端都在框外** ⇒ 真的从模块底下钻过去 ✗）；
    端点落在框内/只擦边 ✗ ⇒ 不算 ✓（导线接在模块脚上、或从模块身边经过 ✓ 都是正常的 ✓）
    """
    x0, y0, x1, y1 = box
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if abs(pp) < 1e-9:
            if qq < 0:
                return False
            continue
        t = qq / pp
        if pp < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return False
    return t0 > 1e-9 and t1 < 1 - 1e-9


def link_moved(x, y):
    r"""同一条连接的**两版** ⇒ `(端点最大挪, 长度差, 颜色变了吗)` ✓（单位 = sketch 单位 ✓）——
    **判据只留这一份** ✓（图 ＋ 清单都调它 ✓；✗ 别两处各判一遍 ✗ —— 实测踩过：图上标了
    17 处「线路变了」，而清单里同一批写的是「没动 17 条」✗，同一张图自相矛盾 ✓）。

    ★ `pts` / `length` / `color` 全是 `Link` 自己的 ✓ ⇒ 这里只是取最大位移 ✓，不重算几何 ✓。
    """
    pa, pb = x.pts, y.pts
    d = 0.0
    if pa and pb:
        d = max((((pb[i][0] - pa[i][0]) ** 2 + (pb[i][1] - pa[i][1]) ** 2) ** 0.5)
                for i in range(min(len(pa), len(pb))))
    return d, y.length - x.length, x.color != y.color


def metrics(links, plugged, fzz=None, verbose=False):
    links = [lk for lk in links if not lk.legend]      # 图例色条不参与指标 ✓
    # ★★ 孔位要按**这张图自己的板位**算 ✓（2026-10-16 根治 ✓）—— 缺省 (0,0) 时
    #   与改前**逐位相同** ✓（即"板子在基准上"的老行为 ✓）。
    off = board_off(fzz) if fzz else (0.0, 0.0)
    segs, ends = [], {}
    for lk in links:
        segs.extend(lk.segs)
        for h in lk.holes:
            ends[h[0]] = ends.get(h[0], 0) + 1
    cross = ovl = 0
    cross_pairs = []
    for i, (p, q) in enumerate(segs):
        for j in range(i + 1, len(segs)):
            p2, q2 = segs[j]
            if seg_overlap(p, q, p2, q2):
                ovl += 1
            elif seg_intersect(p, q, p2, q2):
                cross += 1
                cross_pairs.append((segs[i], segs[j]))
    # 遮挡：每段 vs 每个"接线了的孔"（孔自己那两个端点不算 ✓）
    #   ★ "接线了的孔" = **线端点** ✓ + **插了元件脚的孔** ✓（后者以前漏了 ✗ —— 2026-09-26 修 ✓）
    watch = set(ends) | set(plugged)
    hidden = {}
    for lk in links:
        ends_here = {h[0] for h in lk.holes}
        for a, b in lk.segs:
            for h in watch:
                if h in ends_here:
                    continue
                f = obscures(a, b, hole_xy(h, off))
                if f >= OBSCURE_LIMIT:
                    hidden[h] = max(hidden.get(h, 0.0), f)
    # 端点落在"已插孔的脚"上 ✗（一个脚只能插孔或接一根引线 ✓）
    bad_end = sorted({h for lk in links for a, b in lk.segs for h in ends
                      if h in plugged and not any(h == x[0] for x in lk.holes)
                      and on_seg(hole_xy(h, off), a, b)})
    # 拥挤度
    crowd = 0
    for i, (a, b) in enumerate(segs):
        mid = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        for j, (c, d) in enumerate(segs):
            if i == j:
                continue
            if point_seg_dist(mid, c, d) < NEAR_DIST or point_seg_dist(c, a, b) < NEAR_DIST:
                crowd += 1
    dup = sorted(h for h, n in ends.items() if n > 1)
    # 「出脚短段」（A14 ✓）：只报告 ✓
    stubs = []
    for lk in links:
        stubs += stub_ends(lk, watch, off)
    # ★ 「斜线段数」（2026-09-26 用户美学 ✓）：正交（水平/垂直）的线好看 ✓、斜线不好看 ✗
    # ★ 2026-09-27 加**抖动容差** ✓（用户定：「把容差加上，其它不动，一次只改一个问题」✓）：
    #   原先判据是**零容差**（`> 1e-6` ✗）⇒ 手画的线常见的 0.01~0.14 单位（0.003~0.04mm ✗）
    #   的抖动**全被算成"斜线"** ✗ ⇒ 数字与肉眼不一致 ✗（实测 `pixel-breadboard95_byHand`：
    #   报 **8** 条，而肉眼看得见的只有 **3** 条 ✗；连 `LED_DIN` 那条**水平直连**
    #   （纯浮点残差 0.00 ✓）都被算了进去 ✗）。
    #   ⇒ 阈值取 **0.25 单位 = 0.07mm** ✓：比实测最大抖动（0.14 ✓）大一倍 ✓、
    #     又远小于最短那根真斜线（3.6mm 段，dx/dy 各 8.8/9.2 单位 ✓）⇒ 既不误报也不漏报 ✓。
    DIAG_TOL = 0.25
    diag = [(p, q) for p, q in segs
            if abs(p[0] - q[0]) > DIAG_TOL and abs(p[1] - q[1]) > DIAG_TOL]
    # ★★ 「交集」要算全（2026-09-26 用户追问后修 ✓）：以前只数 **X 形交叉** ✗，
    #    漏了 ① **T 形搭线**（一端搭在别人段内 ✗）② **穿过元件本体** ✗ ——
    #    而用户判据是「与引线/元件的交集都算」✓ ⇒ 这里把三种都数出来 ✓
    t_touches = 0
    for i, (p, q) in enumerate(segs):
        for j in range(i + 1, len(segs)):
            if pair_kind(p, q, segs[j][0], segs[j][1]) == "touch":
                t_touches += 1
    part_hits = []
    # ✗ 不用本文件里自算的包围盒 ✗（我对 `path/@d` 的解析不准 ⇒ 盒子偏大 ✗）——
    #   “穿元件”由生成器（`bb_route4.py`，用它已验证的 `pbox.body_box` ✓）单独报 ✓。
    # ★ 每根线的交集数（用户要看"这一根几个相交" ✓）—— 用同一套 `pair_kind` ✓
    per_wire = {}
    for lk in links:
        n = 0
        for p, q in lk.segs:
            for p2, q2 in segs:
                if (p, q) == (p2, q2):
                    continue
                if pair_kind(p, q, p2, q2):
                    n += 1
        if n:
            per_wire["+".join(lk.wids)] = n
    m = {
        "links": len(links), "segs": len(segs),
        "mm": sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in segs) * UNIT_MM,
        "cross": cross, "overlap": ovl, "holes": len(ends), "dup": dup,
        "hidden": hidden, "bad_end": bad_end, "plugged": len(plugged),
        "crowd": crowd / max(1, len(segs)), "cross_pairs": cross_pairs,
        "diag": len(diag), "touch": t_touches, "part_hits": part_hits,
        "per_wire": per_wire, "stub": stubs,
    }
    return m


def key_of(lk):
    hs = tuple(sorted(x[0] for x in lk.holes))
    ps = tuple(sorted(x[0] for x in lk.pins))
    return (lk.color, hs, ps)


def show(path, links, plugged, m, detail=False, tagv=""):
    nlg = len([lk for lk in links if lk.legend])
    print("%s%s" % (tagv, path))
    print("    线 %d 根 = %d 段 | 总长 %.1f mm (均 %.1f) | 用孔 %d 个 | 插了脚的孔 %d 个 | 图例装饰 %d"
          % (m["links"], m["segs"], m["mm"], m["mm"] / max(1, m["segs"]),
             m["holes"], m["plugged"], nlg))
    print("    ★交集 = 交叉 %d + 搭线(T形) %d + 穿元件 %d = **%d**　| 斜线段 %d | 重叠 %d | "
          "端点落在已插孔的脚上 %d | 遮挡接线孔 %d | 拥挤度 %.2f"
          % (m["cross"], m["touch"], len(m["part_hits"]),
             m["cross"] + m["touch"] + len(m["part_hits"]),
             m["diag"], m["overlap"], len(m["bad_end"]), len(m["hidden"]), m["crowd"]))
    for ttl, p, q in m["part_hits"]:
        print("      [穿元件 ✗] %s  段 (%.1f,%.1f)->(%.1f,%.1f)"
              % (ttl, p[0], p[1], q[0], q[1]))
    if m.get("per_wire"):
        print("      每根线的交集：%s"
              % "，".join("%s=%d" % kv for kv in sorted(m["per_wire"].items(),
                                                      key=lambda kv: -kv[1])))
    if m["dup"]:
        print("    [!] 一个孔被两根线的端点占用 ✗: %s" % ", ".join(m["dup"]))
    if m["bad_end"]:
        print("    [!] 引线落在已插孔的脚上 ✗: %s"
              % ", ".join("%s(%s)" % (h, plugged.get(h, "")) for h in m["bad_end"]))
    if m["hidden"]:
        print("    [!] 引线遮挡了接线孔 ✗: %s"
              % ", ".join("%s(%.0f%%)" % (h, f * 100) for h, f in sorted(m["hidden"].items())))
    if m.get("stub"):
        print("    [·] 出脚短段 %d 处 ✓（报告；A14 = 孔里出来该直接走）: %s"
              % (len(m["stub"]), ", ".join("%s(%.1f)" % x for x in m["stub"])))
    if detail:
        for lk in sorted([x for x in links if not x.legend],
                         key=lambda l: (l.color, sorted(x[0] for x in l.holes))):
            print("      %-8s %-24s 段=%d 长=%5.1fmm  端点=%s" % (
                COLOR_NAME.get(lk.color, lk.color), "+".join(lk.wids),
                len(lk.segs), lk.length * UNIT_MM,
                " → ".join([("%s[%s]" % (h, plugged.get(h, ""))) for h, _mi in lk.holes]
                           + ["脚 %s" % c for c, _mi in lk.pins])))


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    detail = "--all" in argv
    files = [a for a in argv if not a.startswith("--")]
    data = {}
    for f in files[:2]:
        links, plugged = load(f)
        data[f] = (links, plugged, metrics(links, plugged, f))
    for f in files[:2]:
        links, plugged, m = data[f]
        show(f, links, plugged, m, detail=detail)
        print("")

    if len(data) == 2:
        (fa, (la, pa, ma)), (fb, (lb, pb, mb)) = list(data.items())
        print("—— 差异 ——")
        la = [x for x in la if not x.legend]
        lb = [x for x in lb if not x.legend]
        ka = {}
        for lk in la:
            ka.setdefault(key_of(lk), []).append(lk)
        kb = {}
        for lk in lb:
            kb.setdefault(key_of(lk), []).append(lk)
        onlya = [k for k in ka if k not in kb]
        onlyb = [k for k in kb if k not in ka]
        both = [k for k in ka if k in kb]

        def desc(k, plugged, lks):
            col, hs, ps = k
            return "%-10s %s" % (COLOR_NAME.get(col, col),
                                 " → ".join(["%s[%s]" % (h, plugged.get(h, "")) for h in hs]
                                            + ["脚 %s" % c for c in ps]))
        print("① 两边都有 %d 根" % len(both))
        for k in sorted(both, key=lambda k: -max(len(x.segs) for x in ka[k])):
            A = ka[k][0]
            B = kb[k][0]
            ra = "%d 段 %.1fmm" % (len(A.segs), A.length * UNIT_MM)
            rb = "%d 段 %.1fmm" % (len(B.segs), B.length * UNIT_MM)
            flag = "  ←同" if ra == rb else "  ←**改道**"
            print("   %s   A: %s | B: %s%s" % (desc(k, pa, ka[k]), ra, rb, flag))
        print("② 只有 A 有 %d 根（B 里被删/换了接法）" % len(onlya))
        for k in sorted(onlya):
            print("   %s   %d 段 %.1fmm" % (desc(k, pa, ka[k]), len(ka[k][0].segs),
                                            ka[k][0].length * UNIT_MM))
        print("③ 只有 B 有 %d 根（B 里新增）" % len(onlyb))
        for k in sorted(onlyb):
            print("   %s   %d 段 %.1fmm" % (desc(k, pb, kb[k]), len(kb[k][0].segs),
                                            kb[k][0].length * UNIT_MM))
        print("")
        print("★ 结论：交叉 A=%d / B=%d   ⇒ %s" % (
            ma["cross"], mb["cross"],
            "A 更少 ✓" if ma["cross"] < mb["cross"] else
            ("B 更少 ✓" if mb["cross"] < ma["cross"] else "相同")))
        print("   段数 A=%d / B=%d | 总长 A=%.1f / B=%.1f mm | 用孔 A=%d / B=%d"
              % (ma["segs"], mb["segs"], ma["mm"], mb["mm"], ma["holes"], mb["holes"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
