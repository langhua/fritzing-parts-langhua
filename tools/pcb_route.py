# -*- coding: utf-8 -*-
r"""PCB **网格布线器**（两层 + 过孔 ✓）2026-09-30 立

★★ 为什么用**网格**而不是"几何直搜" ✓：
  · 几何搜索要自己保证"不自交、不重叠、间距够" ✗（每条新线都要和已有线两两判 ✗，容易错 ✗）；
  · 网格里**障碍就是被占的格子** ✓ ⇒ 间距/重叠**由构造保证** ✓（一格不能被走两遍 ✓），
    同层"交叉"根本不可能发生 ✓ —— 只剩"不同层交叉" ✓ 那是**允许的** ✓（不花代价 ✓）。
  ⇒ 代价 = **长度 + K_VIA×过孔数** ✓（§6.1：「走线尽量短」✓）。

前提（都由调用方给 ✓）：
  · `model` = `pcb_check.collect()` 的结果 ✓（含每个焊盘的**绝对框**＋它**在板上的层** ✓；
    背面件的层已经在 `pcb_pads` 里**对调**过了 ✓）
  · 障碍（**都要栅格化 ✓**）：① 焊盘铜（含净空 ✓）② 件自己的**铜箔图形**（例：线圈绕组
    722 条 ✓ —— 不挡它，线会压在绕组上 ✗）③ 板边留边 ✓ ④ 已布好的线 ✓
  · 通孔盘（`thr` ✓）两层都算铜 ✓

用法（**只算不写** ✓）：
  py -3.13 tools\pcb_route.py <sketch.fzz> --nets=<项目数据.py> [--cell 0.25] [--mil 12] [--dry]

★ 线宽 `--mil` **只能取那六档** ✓（8/12/16/24/32/48 ✓，见下方 `MIL_TIERS` ✓）。
"""
import math
import os
import re
import sys
import heapq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import part_box as PB                                             # noqa: E402
import pcb_check as PC                                            # noqa: E402
import pcb_pads as PP                                             # noqa: E402
import projdata                                                   # noqa: E402

SK = PB.MM
MM = lambda u: u / SK                                             # noqa: E402
U = lambda m: m * SK                                             # noqa: E402

CELL_MM = 0.15
# ★★ 线宽**只能用 Fritzing 给的那几档** ✓（用户 2026-09-30 定 ✓）
#   —— 就是 Fritzing「指示栏 → 属性 → 宽度」下拉里那六档 ✓：
#      超细 8 ／ 特细 12 ／ 薄 16 ／ **标准 24** ／ 厚 32 ／ 特厚 48（mil ✓）
#   ✗ 自创值（我先前写的 `9.8425` = 0.25 mm ✗）**不算一档** ✗ ⇒
#     和「颜色只能用官方配色表」同理 ✓：面板认不出来 ✗（下拉会回退到第一项 ✗）。
#   ⇒ 写进 `<wireExtras mils="…">` 的必须是**这几档的原值** ✓（`gen_routes.py` 照抄 ✓）。
MIL_MM = 0.0254
MIL_TIERS = {8: "超细", 12: "特细", 16: "薄", 24: "标准", 32: "厚", 48: "特厚"}
#   ★★ 2026-10-01 用户问「线宽改 6 mil 会有帮助吗」⇒ **实测：没有，已撤回** ✗：
#     · 临时把 6 加进档位跑 ✓ ⇒ 与 8 mil **逐项相同** ✗
#       （连通 8/9、过孔 8、线长 197.4 mm、悬空 0 ✓）⇒ 一点没变 ✓；
#     · 再加细栅格（`--cell=0.1`）让它真正生效 ✗ ⇒ 还是 8/9 ✗，反而多出
#       1 处悬空端点 ✗（`GND 线#76 端0` 落在 `D3.connector0` 差 0.000 mm ✓）、
#       并且换成 `GND` 不通 ✗（更差 ✓）。
#     ⇒ 与「净距 0.15→0.127」同因 ✓：禁落半径被栅格**量化** ✓；而且卡住的是
#       **走廊/窗口** ✗，不是线宽 ✓（另有 2026-09-30 那次「8～32 mil 全一样」佐证 ✓）。
#     ⚠️ 而且 **6 mil 不是本下拉里的档位** ✗ ⇒ 写进 `wireExtras` 面板认不出 ✓
#        （同 §5b 第 11 条的问题 ✓），再加上"缩宽段仍是 8 mil" ⇒ 又变**忽宽忽窄** ✗
#        （用户刚否掉的那点 ✓）⇒ 本来也不能交付 ✓。
TRACE_MIL = 24                 # 默认**标准 24 mil** ✓（= 0.6096 mm ✓；就是 Fritzing 下拉里默认点中的那档 ✓）
TRACE_MM = TRACE_MIL * MIL_MM  # 线宽 ✓（跟着上面那一档走 ✓）
CLEAR_MM = 0.15            # 布线**搜索**时留的余量 ✓（**故意**比判据的 0.1016 大 ✗✓）
#   ★★ 2026-11-09 分开两个口径 ✓（实测逼出来的 ✓）：
#     · **判据** `pcb_check.CLEAR_MM` = **0.1016 mm = 4 mil** ✓（用户定：「容差要以 PCB 工厂
#       能支持的工艺水平为准，工厂的最小线宽和线距是 4 mil」✓）⇒ 合格品不许被判严 ✗；
#     · **搜索** 仍留 **0.15** ✓ —— 让布线器**多留一点**，布出来的线距 ≥0.15 必然 ≥ 工厂下限 ✓。
#   ★ 为什么搜索也必须回到 0.15 ✗（实测 ✓）：把本值也收到 0.1016 后，
#     同一份摆位只有 **7/12**（原 9/12 ✗），还多出 2 处 0.0581 贴盘 + 1 处过孔重叠 −0.100 ✗
#     —— 布线器更敢钻窄缝 ⇒ 反而把别的网堵死 ✓。
#   ⇒ **两处不必同值**：判据取工厂下限 ✓、搜索留余量 ✓。
#   ★★ 2026-10-01 试过再收到工艺下限 **0.127**（用户选 C ✓）⇒ **实测无效，已回退** ✗：
#     · 栅格 `CELL_MM = 0.15` 会把禁落半径量化到整格 ✗ ⇒ 0.15 → 0.127 那 0.023 mm
#       **落在同一格里** ✓ ⇒ 跑出来与 0.15 **逐项相同** ✗（连通 8/9、过孔 8、走线 115 ✓）；
#     · 为让它生效把栅格细化到 `--cell=0.1` ✗ ⇒ 反而出 **1 处悬空端点** ✗
#       （`GND 线#40 端0 落在 D3.connector0 差 0.000 mm` ✓）⇒ **违反"悬空端点必须 0"** ✗ ⇒ 不可取 ✓。
#   ⇒ 结论：本板卡住的地方**不是净距** ✗，是**走廊/摆位** ✓（见对话里的实测链 ✓）。
#   ★ 2026-10-01 更早由 0.20 收到 0.15 ✗（起因：加"过孔不许压盘"后布不通 ✓）：
#     0.20 是**保守**值 ✗；嘉立创 1 oz 铜的**最小线间距**是 **0.127 mm**（5 mil ✓，工艺能力表 ✓）
#     ⇒ 0.15 合法且留了余量 ✓。
#     ★ 实测（`hardware/pixel/_work/diag_keepout_sweep.py` ✓）：`DATA_IN` 在**空板**上，
#       用 0.20 净空 + 0.45 过孔禁落区**根本无解** ✗ —— 而 A* 是**完备**的 ✓
#       ⇒ 不是"搜不出来" ✗，是**真没有合法走法** ✗。
#     ⇒ 把净空收到工艺允许的值是**必须**的 ✓（否则只剩"过孔压在别人盘上"那种违法走法 ✗）。
# ★ 过孔**盘半径** ✓（用户 2026-09-30 定：过孔尺寸取 `hole size="0.3mm,0.15mm"` ✓
#   —— 注意 Fritzing 的格式是「**钻孔 , 环宽**」✓（`mazerouter.cpp:2430` ✓），不是盘径 ✗
#   ⇒ 盘径 = 0.3 + 2×0.15 = **0.6 mm** ✓ ⇒ 半径 0.30 ✓。
# ★ 过孔**盘半径** ✓（2026-09-30 立 ✓；2026-10-01 复核 ✗）：
#   过孔写作 `hole size="0.3mm,0.15mm"` ✓ —— Fritzing 的格式是「**钻孔 , 环宽**」✓
#   （`mazerouter.cpp:2430` ✓），不是盘径 ✗ ⇒ 盘径 = 0.3 + 2×0.15 = **0.6 mm** ✓ ⇒ 半径 **0.30** ✓。
#   用途：① 算"过孔不许碰元件"的外扩量 ✓；② 算"过孔不许压盘"的禁落区 ✓（`VIA_PAD_KEEPOUT_MM` ✓）。
#   ★ 改了过孔尺寸就**必须同步改这里** ✓（盘半径写错 ⇒ 又会压盘 ✗）。
#   ★ 试过缩到 0.2/0.15 与 0.2/0.1 想省禁落区 ✗ ⇒ **实测没变好** ✗（8/9 → 7/9 ✓）⇒ 已回退 ✓。
VIA_CLEAR_MM = 0.30
# ★★ 过孔**不许压盘**的禁落量 ✓（2026-10-01 修 ✗ —— 用户点名的"通孔严重错误" ✓）：
#   孔心到**任何焊盘框**的距离必须 ≥ `VIA_CLEAR_MM`（= 铜盘半径 0.30 ✓）+ `CLEAR_MM`（净空 0.20 ✓）
#   —— ✗ 旧版只禁"**孔心落在盘框内**" ✗ ⇒ 孔心落在盘外一点点就"合法" ✗，
#     而它的**铜盘**（Ø0.60 ✓）恰好压进盘里 ✗✗：实测 v47 有 **7/18** 个孔压盘 ✗，
#     其中 `Via18`（RC 网）把 **DATA_IN** 的盘压了 **0.20 mm** ⇒ **两张网并在一起（短路）** ✗✗
#     —— 用户拿图一眼就看出来了 ✗，而我当时还写了句"只禁盘内 ⇒ 不会出现环套环"的错结论 ✗。
#   ★ 代价要认 ✓：禁落区变大 ⇒ 过孔会变多 ✓（实测外扩 0.2 mm 时 18→28 颗 ✗），
#     但**短路不能接受** ✗ ⇒ 多几颗孔是必须付的 ✓。
#   ★★ 净空取 **0.15 mm**（不是走线用的 0.20 ✓）：工艺上 1 oz 铜**最小线间距**只要
#      **0.127 mm**（5 mil ✓，嘉立创工艺能力表 ✓）⇒ 0.15 mm 是**合法且安全**的 ✓；
#      而 0.20 mm 在这个 0.4 mm 间距的 QFN 旁边会把可落孔区吃光 ✗
#      ⇒ 实测：0.20 时只能连通 **4/9** ✗（布不出来 ✓），必须先保铜面再谈美观 ✓。
#   ★★ 净空值必须是**规则值 `VIA_SAFE_MM` = 0.25** ✗（2026-10-01 第二次修 ✗）：
#     ✗ 之前写 0.15（按“1 oz 铜最小间距 0.127 ✓”订的工艺下限 ✓）⇒ 布出来的孔
#       **净距只有 0.15 mm** ✗ ⇒ 违反用户规则 ✗，而且闸门 `via_pad_conflicts` 只报 1 处、
#       独立校验器 `pcb_check` 报 3 处 ✗（实测 ✓）—— 差的就是这 0.10 mm ✓。
#     ★ 教训 ✓：**布线时的搜索余量**不能比**规则值**松 ✗ —— 闸门只能“事后否决”✗，
#       不能“绕开”✗ ⇒ 搜索必须按规则值躲 ✓。
#     ★ 定义在 `VIA_SAFE_MM` **之后** ✓（要用到它 ✗ —— 先前排前面会 NameError ✗）。
# ★★ 过孔**安全距离**规则值 ✓（2026-10-01 用户定 ✓）：「通孔不能在元件内，并与有安全距离」✓
#   = 过孔**铜盘边** → 焊盘框边的**最小净距** ✓（**同网的盘也一样** ✗ ⇒ 不许 via-in-pad ✗）。
#   ★ 和 `pcb_check.VIA_SAFE_MM` **同值、各自实现** ✓（故意的 ✓ —— 布线与校验不许共用一份 ✗，
#     否则一边错两边一起错 ✗）；改这里就**必须同步**改那边 ✓，两处都写了这条注释 ✓。
#   ★ 值 0.25 mm 的理由（我定的 ✓，可调 ✓）：1 oz 铜**最小线间距 0.127 mm**（嘉立创工艺表 ✓）
#     ⇒ 0.25 是留了一档余量的安全值 ✓。
#   ★★ 用法警告 ✗：它是「**盘边**→盘边」✓ ⇒ 当作「**孔心**→盘边」用的时候
#     **必须加铜盘半径** ✓（`VIA_CLEAR_MM` = 0.30 ✓）—— 少加就会让孔压到盘上 ✗。
VIA_SAFE_MM = 0.25
VIA_PAD_CLEAR_MM = VIA_SAFE_MM                    # = 0.25 ✓（盘边→盘边的规则值 ✓）
VIA_PAD_KEEPOUT_MM = VIA_CLEAR_MM + VIA_PAD_CLEAR_MM   # = 0.55 ✓（**孔心**→盘边 ✓）
# ★★ 细间距区**缩宽（neck-down）** ✓（2026-10-01 用户选 ① ✓）：
#   进**细间距元件**（`fine` = 同件最近盘中心距 ≤ 0.65 mm ✓，如 QFN 0.4 ✓）
#   **前 `NECK_ZONE_MM`（1.5 mm ✓）** 内，**所有网**的线宽收到 **`NECK_MIL` = 10 mil** ✓。
#   ★ 值怎么来的（算的 ✓，不是拍的 ✗）：`VSS` 中心离 `PA2` 盘边 0.300 ✓、净距规则 0.15
#     ⇒ 半宽上限 0.150 ⇒ **线宽上限 0.300 mm** ⇒ **12 mil（0.3048）差 0.0048 mm 过不去** ✗
#     ⇒ 取 10 mil（0.254 ✓ 半宽 0.127 ✓ 净距 0.173 ✓ ≥ 0.15 ✓）。
#   ★ 理由（工艺 ✓）：0.4 mm 间距的 QFN 不能整根跑 24 mil ✓；缩最后一段是业界常规做法 ✓
#     （载流靠整段铜面 ✓，0.5 mm 的 10 mil 短头子对载流几乎无影响 ✓）。
NECK_MIL = 8
NECK_W_MM = NECK_MIL * 25.4 / 1000.0              # = 0.254 mm ✓（半宽 0.127 ✓）
NECK_ZONE_MM = 1.5
# ★★ 安装孔的**禁落区** ✓（2026-10-01 用户定 ✓：「安装孔附近是不能布线的，更不能穿体」✓）：
#   核心孔件 `HoleModuleID` 的 `hole size="2.2mm,0.0mm"` ⇒ **没有铜** ✗
#   ⇒ 以前 `obstacles()` 里它一个障碍都不产生 ✗ ⇒ 实测 `v50H.fzz` 有 **4 根走线穿过孔** ✗
#     （距内壁 −1.100 / −0.900 / −0.800 / −0.300 mm ✓，其中 −1.100 = 正穿孔心 ✓）。
#   ★ 挡法 = **方框**（`孔外接框 + HOLE_CLEAR_MM` ✓）—— 比方孔多挡四个角 ✓（更严 ✓，代价小 ✓）；
#     校验器 `pcb_check` 第 ⑨ 条用**圆**的精确判据 ✓（两边各自实现 ✓，互不背书 ✓）。
#   ★ 与 `pcb_check.HOLE_CLEAR_MM` **同值** ✓（改一处必须同步 ✓）。
#   ★★ 2026-12-28（用户定 ✓）：「走线/过孔与安装孔要留安全距离」—— 0.25 → **1.0 mm**
#     ⚠ 但**只对真安装孔**（Ø ≥ `HOLE_BIG_MM`）✓ —— 实测把 SW1 的 **Ø0.9 定位柱**也按 1.0 mm 挡，
#     会把 TSSOP 那排底边脚（`U1.connector13/14/15` @ x 28.8…30.1）的出线口袋**封死**
#     （`--why` 实测：起点可达区只剩 **63 格**，边界是 `安装孔(Ø0.9)` ＋ 两侧焊盘）✗。
#     小孔（定位柱）仍在**开关本体那一坨里**，按旧值 0.25 mm ✓。
HOLE_CLEAR_MM = 1.0
HOLE_CLEAR_SMALL_MM = 0.25
HOLE_BIG_MM = 1.5


def hole_clear_mm(dia):
    """孔的净距规则：真安装孔（Ø ≥ 1.5 mm）用 `HOLE_CLEAR_MM`，小孔（定位柱）用旧值"""
    return HOLE_CLEAR_MM if dia >= HOLE_BIG_MM else HOLE_CLEAR_SMALL_MM
# ★★ 过孔**递增代价** ✓（2026-09-30 用户定："改代价结构" ✓）——
#   同一张网里**每多用一颗过孔**，下一颗就更贵 `VIA_ESCALATE` 倍 ✓：
#     第 1 颗 = 1.0× ✓、第 2 颗 = 1.6× ✓、第 3 颗 = 2.2× ✓ …
#   背景（实测 ✓）：过孔在旧口径下"躲一个交叉就钻一颗" ✗ ⇒ 9 张网用了 18 颗 ✓
#   （理论下限 5 颗 ✓）；而把 via_cost 平着调高（20/60 ✓）只降到 16 颗 ✗、到顶 ✓。
#   递增才是对症的 ✓：它惩罚的是"一条网上反复钻来钻去" ✓。
VIA_ESCALATE = 0.6         # 过孔加价翻档 ✓
# ★★ 线↔线**中心距下限**（mm ✓）—— **默认 0 = 关** ✗（不动既有行为 ✓，要用就显式开 ✓）。
#   为什么需要 ✗（2026-10-02 实测 ✓，像素板 v64 ✓）：
#     净空只有 `CLEAR_MM` = 0.15 ✓，而**禁落半径会被栅格量化到整格** ✗
#     ⇒ 8 mil（0.2032 ✓）的线 + 0.15 净空**需要**中心距 ≥ 0.4032 ✓
#       实际只拿到 2 格 = **0.30 mm** ✗ ⇒ 真实净距 **0.0968 mm** ✗
#       ——**低于嘉立创最小线间距 0.127 mm**（5 mil ✓）✗ ⇒ 33 处违规 ✓。
#   ⇒ 给"线↔线"（含与过孔 ✓）加一条中心距下限 ✓：0.45 ⇒ 取整 3 格 ✓ ⇒ 净距 **0.2468 mm** ✓ ✓
#   ★✗ **别用"加大栅格"来修** ✗（实测 ✓：`--cell=0.225` ⇒ 只连通 **4/9** ✗、
#     `--cell=0.25` ⇒ 7/9 ✗，失败原因全是「**起点格空**」✗）——
#     **脚口出不出得去**取决于**线↔焊盘**的禁落 ✓（0.4 mm 脚距的 QFN ✓），
#     那是另一条路 ✓，**不许**跟着一起变粗 ✗。本开关**只管线↔线** ✓。
#   ★ 库级默认关 ✓ —— 其它项目/其它板不受影响 ✓（§0「不扩大工作范围」✓）。
PITCH_MIN_MM = 0.0
# ★★ 拐弯代价 ✓ / 主层优惠 ✓（2026-09-30 用户定 ✓，原话："现在的 PCB 文件我看不懂、也改不了" ✓
#   = 线路**碎**、折点多 ✓）——
#   `TURN_COST`：每拐一次弯加多少分 ✓（直行一格 = 1.0 ✓）⇒ 路径更直 ✓、折点更少 ✓
#     ⇒ **走线对象变少** ✓（`split_touchings` 按折点切段 ✓）⇒ Fritzing 里更好读、好改 ✓；
#   `LAYER_PEN`：走在**非主层**上每格加多少分 ✓ ⇒ 每张网尽量待在自己的主层 ✓、
#     只在必要时跨层 ✓ ⇒ 过孔自然减少 ✓（本板理论下限 5 ✓、原来 18 ✗）。
TURN_COST = 0.5
LAYER_PEN = 0.35
# ★★ 「留路」✓（2026-09-30 ✓，仓规 §5b 第 ⑩ 条的同一条病 ✓）：
#   先布的**电源/地**不许把中间（φ8 那片拥挤区 ✓）占满 ✗ ⇒
#   中间走廊留给后面的信号线 ✓。实测证据 ✓：电源 16 mil + 信号 12 mil 时
#   9 网只通 8 ✗，唯一没通的是 `LED_DIN` ✗（被先布的电源堵死 ✓ ——
#   而 12 mil 全一样宽时反而 9/9 ✓ ⇒ 卡住的是"路" ✓，不是"宽" ✓）。
#   `MID_KEEP_MM` = 被保护的中间半径 ✓；`MID_KEEP_W` = 罚多少格 ✓
#   （A* 走一格算 1.0 ✓，罚 8 格 ≈ 1.2 mm ✓ ≈ 绕 12 mm 才开始划算 ✓）。
MID_KEEP_MM = 4.0
MID_KEEP_W = 8.0
EDGE_MM = 0.30             # 线离板边 ✓
K_VIA = 10.0               # 一个过孔按"多少格长度"算 ✓（系数可调 ✓）
LAYERS = ("copper0", "copper1")


class Grid(object):
    """两层栅格 ✓：`1` = 可以走 ✓ / `0` = 被占 ✗"""

    # ★★ 2026-10-03 加 ✓：**障碍出处**记录 ✓（只为诊断 ✓，**默认关** ✗）。
    #   为什么加 ✗：布不通时旧诊断只能说"可达 39 格 ⇒ 障碍模型堵死了"✗ ✓ ——
    #     这句话**等于没说** ✗（还是得回去猜"谁堵的" ✗）。
    #     ⇒ 现在把每个被挡格子的**出处**记下来 ✓ ⇒ 直接报「`U1.connector2` 的出口被
    #       `盘:U1.connector1` 挡住 ✓」这类结论 ✓。
    #   ★ 默认关 ✗ —— 开它要多写一个 dict（每格一次 ✓）⇒ 正常布线**不该付这个钱** ✗；
    #     只有 `--why`（`gen_routes` 里打开 ✓）才记 ✓ ⇒ **不影响布线结果** ✗（只影响速度 ✓）。
    OWN = False

    def __init__(self, rect, cell_mm=CELL_MM):
        self.cell = U(cell_mm)
        self.x0, self.y0 = rect[0], rect[1]
        self.nx = int((rect[2] - rect[0]) / self.cell) + 1
        self.ny = int((rect[3] - rect[1]) / self.cell) + 1
        self.g = {lay: bytearray(b"\x01" * (self.nx * self.ny)) for lay in LAYERS}
        self.own = {}                     # (lay, ix, iy) -> 出处标签 ✓（`OWN` 关时恒空 ✓）

    def xy(self, ix, iy):
        return (self.x0 + ix * self.cell, self.y0 + iy * self.cell)

    def rc(self, x, y):
        return (int(round((x - self.x0) / self.cell)), int(round((y - self.y0) / self.cell)))

    def inside(self, ix, iy):
        return 0 <= ix < self.nx and 0 <= iy < self.ny

    def free(self, lay, ix, iy):
        return self.inside(ix, iy) and self.g[lay][iy * self.nx + ix]

    def own_at(self, lay, ix, iy):
        """该格**被谁挡** ✓（可走/没记 ⇒ None ✓）"""
        return self.own.get((lay, ix, iy))

    def free_box(self, lay, box, grow, free=True, owner=None):
        """把矩形（`box` + `grow`）标成可走/不可走 ✓（`free=False` ⇒ 挡 ✓）

        ★ `owner` = 这块障碍的**出处** ✓（如 `"盘:U1.connector1"` ✓）—— 只在
          `Grid.OWN` 打开时记录 ✓（诊断用 ✓，见本类头注 ✓）。
        """
        i0, j0 = self.rc(box[0] - grow, box[1] - grow)
        i1, j1 = self.rc(box[2] + grow, box[3] + grow)
        v = 1 if free else 0
        rec = self.own if Grid.OWN else None
        for j in range(max(0, j0), min(self.ny - 1, j1) + 1):
            row = j * self.nx
            for i in range(max(0, i0), min(self.nx - 1, i1) + 1):
                self.g[lay][row + i] = v
                if rec is not None:
                    if v:
                        rec.pop((lay, i, j), None)      # 挖回可走 ⇒ 出处也撤掉 ✓
                    else:
                        rec[(lay, i, j)] = owner or "?"

    def block_box(self, lay, box, grow, owner=None):
        self.free_box(lay, box, grow, free=False, owner=owner)

    def clone(self):
        """拷一份 ✓（每张网一层子拷贝 ✓ —— 比每次重建障碍快得多 ✓）"""
        o = Grid.__new__(Grid)
        o.cell, o.x0, o.y0, o.nx, o.ny = self.cell, self.x0, self.y0, self.nx, self.ny
        o.g = {k: bytearray(v) for k, v in self.g.items()}
        o.own = dict(self.own)
        return o

    def block_frame(self, margin, owner=None):
        """只挡**四周一圈** ✓（离板边 < margin ✓）—— ✗ 不能拿一个矩形当障碍：
        那是**整块板** ✓ ⇒ 可走 0 格 ✗（2026-09-30 实测：0.0% ✓ 当场看出来 ✓）。"""
        m = int(margin / self.cell) + 1
        rec = self.own if Grid.OWN else None
        lbl = owner or "板边"
        for lay in LAYERS:
            for j in range(self.ny):
                for i in range(self.nx):
                    if min(i, j, self.nx - 1 - i, self.ny - 1 - j) < m:
                        self.g[lay][j * self.nx + i] = 0
                        if rec is not None:
                            rec[(lay, i, j)] = lbl

    def block_seg(self, lay, a, b, grow, steps=24, owner=None):
        """把一条**线段**（按小矩形拆 ✓）标成不可走 ✓ —— 件自己的铜箔是细长图形 ✓"""
        for k in range(steps):
            t0, t1 = k / float(steps), (k + 1) / float(steps)
            x = a[0] + (b[0] - a[0]) * t0
            y = a[1] + (b[1] - a[1]) * t0
            x2 = a[0] + (b[0] - a[0]) * t1
            y2 = a[1] + (b[1] - a[1]) * t1
            self.block_box(lay, (min(x, x2), min(y, y2), max(x, x2), max(y, y2)), grow,
                           owner=owner)

    def block_corners(self, r_units, owner="板外(圆角)"):
        """把**圆角矩形之外的四个角**挡上 ✓（2026-11-09 加 ✗）

        ✗ 为什么必须有 ✗（**量出来的** ✓）：`block_frame()` 只按**矩形**挡一圈 ✓ ⇒
          圆角板（`R=3.0 mm` ✓）被切掉的四个角**在栅格眼里还是可走的** ✗ ⇒
          布线器会把铜画到**板外** ✗ ⇒ 而判据 ② 也只认矩形 ⇒ **两边一起瞎** ✗（§13 最怕的情形 ✓）。
        ★ 口径 ✓：格子中心落在“切掉的那块”里 ⇒ 挡 ✓ —— 切掉区 =
          ±`r` 的两个角方格里、距弧心 `> r` 的部分 ✓（与板件外形 svg 的圆弧一致 ✓）。
        """
        r = float(r_units)
        if r <= 1e-9:
            return 0
        h, rec = 0, (self.own if Grid.OWN else None)
        w = (self.nx - 1) * self.cell
        hh = (self.ny - 1) * self.cell
        for lay in LAYERS:
            for j in range(self.ny):
                y = j * self.cell
                dy = min(y, hh - y)              # 到上/下边
                for i in range(self.nx):
                    x = i * self.cell
                    dx = min(x, w - x)
                    if dx >= r or dy >= r:
                        continue                 # 不在角方格内 ✓
                    if (r - dx) ** 2 + (r - dy) ** 2 > r * r:
                        self.g[lay][j * self.nx + i] = 0
                        h += 1
                        if rec is not None:
                            rec[(lay, i, j)] = owner
        return h


def obstacles(model, part_copper=True, owners=None):
    """把障碍整理成**带归属的表** ✓ ⇒ `([(lay, box, grow, tag)], 统计)`

    ★★ `tag` = 这块障碍"属于哪张网的焊盘" ✓（件铜箔/板边 = `None` ✓）。
      为什么要归属 ✗：**同一张网的线不该被自己焊盘的净空挡住** ✓（不然线根本进不了盘 ✗
      —— 第一版就是这么失败的 ✗：GND 9 个脚一出发就出不去 ✗）。
      ⇒ 布某张网时，把 `tag == 本网` 的障碍**减掉**、别人网的照旧挡着 ✓。

    ★★ `owners`（**可选出参** ✓，2026-10-03 加 ✓）：传一个 dict ✓ ⇒ 把每块障碍的
      **出处**（哪只件 / 哪个孔）写进去 ✓ ⇒ 诊断工具（`_work/probe_start.py` ✓）能报
      “某只脚是被**谁的**铜盖住的” ✓。
      ★ **不影响行为** ✗ —— 不传就什么都不变 ✓（tag 语义、数量、顺序全部照旧 ✓）。
    """
    items = []
    print_lab = []            # ★ 与 `items` **逐条对齐** 的出处标签 ✓（2026-10-03 ✓，诊断用 ✓）
    grow = U(TRACE_MM / 2 + CLEAR_MM)
    n_hole = 0
    # ① 板边留边 ✓ ⇒ 由 `make_grid` 调 `block_frame` ✓（✗ 不能写成一块矩形障碍：
    #   那是**整块板** ✓ ⇒ 一格都走不了 ✗ —— 2026-09-30 实测踩到过 ✓）
    # ② 焊盘铜 ✓（带网名 ✓；通孔盘两层都算 ✓）
    net_of = {}
    n_pad = 0
    for q in model["pads"]:
        lays = LAYERS if q["thr"] else (q["layer"],)
        nm = None
        for net, mem in (model.get("net_pads") or {}).items():
            if (q["title"], q["cid"]) in mem:
                nm = net
                break
        net_of[(q["title"], q["cid"])] = nm
        # ★★ 细间距盘：障碍净空也按**缩宽后**算 ✓（2026-10-01 用户定 ① 之后补 ✗）：
        #   ✗ 若按**信号粗档**（0.302 ✓）挡 ⇒ 隔壁盘的禁落区把 `VSS` 前面那道
        #     “只能过细线”的缝**吃掉了** ✗ ⇒ A* 直接报布不通 ✓（实测：改前 2/9 ✓ ⇒ 一改就 **0/9** ✗）。
        #   ✓ 按 `NECK_MIL`（10 mil ⇒ 净空 0.277 ✓）算 ⇒ 缝还在 ✓
        #     而进去的那一段由写回器**真的变成 10 mil** ✓（`gen_routes.split_neck` ✓）
        #     ⇒ 模型与实际铜面一致 ✓。
        # ★★ 2026-10-05 **试过按实际线宽取小，实测零效果 ⇒ 已回退** ✗（照实记 ✓）：
        #   动机 ✓：本板全程 8 mil（`--mil=8` ✓），而 `split_neck` **只缩不涨** ✓
        #     ⇒ 实际铜面是 8 mil ✗，模型却按 10 mil 封 ✗ ⇒ 每边多封 0.0254 mm ✓。
        #   实测 ✗：改成 `min(NECK_W_MM, TRACE_MM)` ⇒ 四个次序的**连通数（4/7/4/6）与线长各不相同**
        #     全部**一模一样** ✗ ⇒ 那 0.0254 mm **没跨过 0.15 mm 的格边界** ✓ ⇒ **零收益** ✗。
        #   ⇒ 回退（✗ 不留无实测收益的改动 ✓；与“6 mil / 净空 0.127”两次同样处理 ✓）。
        gp = U(NECK_W_MM / 2 + CLEAR_MM) if q.get("tight") else grow
        for lay in lays:
            if lay in LAYERS:
                items.append((lay, q["box"], gp, nm))
                print_lab.append("盘:%s.%s%s" % (q["title"], q["cid"],
                                                 ("(网=%s)" % nm) if nm else "(无网)"))
                n_pad += 1
                if owners is not None:
                    owners.setdefault("pad", []).append(
                        (lay, q["box"], gp, q["title"], q["cid"], nm, q.get("thr")))
    # ③ 件自己的**铜箔图形** ✓（线圈绕组 722 条 ✓ —— 不挡它线会压在绕组上 ✗；tag=None ✓）
    # ★★ ③b 安装孔 ✓（2026-10-01 用户定 ✓，见 `HOLE_CLEAR_MM` ✓）—— 孔件**没有铜** ✗，
    #   所以必须**单独**按它的**外接框**挡 ✓（否则走线会直接穿过去 ✗，实测 4 根 ✓）。
    for (c, dia, _cup) in (model.get("holes") or ()):
        rr = U(dia / 2.0)                              # 孔半径 ⇒ sketch 单位 ✓
        gr = U(hole_clear_mm(dia))
        items.append(("both", (c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr),
                      gr, None))
        print_lab.append("安装孔(Ø%.1f mm)" % dia)
        n_hole += 1
        if owners is not None:
            owners.setdefault("hole", []).append(
                ("both", (c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr), gr, dia))
    n_cu = 0
    if part_copper:
        for p in model.get("parts", []):
            if p.get("svg_text") is None or "loc" not in p:
                continue
            mid = p.get("moduleId") or ""
            if PP.is_board(mid) or mid.startswith(("Breadboard", "Via", "Wire")):
                continue
            for lay, bb, sid in PP.part_shapes(p):
                if lay not in LAYERS or sid:
                    continue                                       # 带 id 的 = 焊盘 ✓ 已算过 ✓
                n_cu += 1
                # ★★ 2026-10-03 修 ✓：件铜箔框**不许压住同一只件的焊盘** ✗。
                #   病（**实测** ✓，`_work/probe_start.py` ✓）：4 张网**每一只脚**都被
                #   `tag=None` 的件铜框盖住 ✗ ⇒ 布线器报 **“起点格空”** ✗、那张网永远布不通 ✗
                #   （`U1.connector2/4/12`、`D3.connector3/4`、`J1.2`、`J2.2`、`LED2.2` ✓）。
                #   口径 ✓（与布线器自己的注释同源 ✓）：**这块铜盖住了哪只脚 ⇒ 就算哪张网** ✓
                #   ⇒ 布那张网时它会被“同网豁免”放行 ✓（其它网照旧挡着 ✓）。
                #   ★ 保守处 ✓：被它盖住的脚**若不属于同一张网** ⇒ 保持 `None` ✗（不猜 ✓）。
                _tag = None
                _nets = set()
                for q2 in (model.get("pads") or ()):
                    if q2.get("title") != p.get("title") or "c" not in q2:
                        continue
                    cx, cy = q2["c"]
                    if bb[0] <= cx <= bb[2] and bb[1] <= cy <= bb[3]:
                        _nets.add(net_of.get((q2["title"], q2["cid"])))
                if len(_nets) == 1:
                    _tag = _nets.pop()
                items.append((lay, bb, grow, _tag))
                print_lab.append("件铜:%s" % p.get("title"))
                if owners is not None:
                    owners.setdefault("cu", []).append(
                        (lay, bb, grow, p.get("title"), p.get("moduleId"), _tag))
    return items, dict(pads=n_pad, copper=n_cu, net_of=net_of, holes=n_hole,
                       labels=print_lab)


KEEP_W_MM = 24 * 0.0254        # 保线**兜底**宽度 ✓（数据里没写 `mils` 时才用它 ✓）
KEEP_STEP_MM = 0.2             # 保线**分段**步长 ✓（小方框贴着线走 ✓ 不外溢 ✓）


def keep_obstacles(keep, keep_v, step_mm=KEEP_STEP_MM, default_mils=24.0):
    """「保线」（用户自己画的铜 ✓）⇒ 障碍条目 ✓ —— **唯一实现** ✗（2026-10-05 立 ✓）

    ⇒ `([(lay, box, grow, tag)], [label, …])` ✓（`labels` 与条目**逐条对齐** ✓）

    ★★ 为什么抽出来 ✗：`gen_routes` 与诊断工具各写一份就**迟早会漂** ✗（本仓纪律 ✓）。

    ★★ 两条口径（都是**量出来的** ✗，2026-10-05 ✓）：用户点名「布线器留距要**按线半宽**算」✓
      · **宽度**用**每条线自己的** `mils` ✓ —— ✗ 旧写法一律拿 `KEEP_W_MM`（24 mil ✗）
        当代理 ⇒ 一条 **8 mil** 的线被多封 **0.2 mm/边** ✗
        （实测：`LED2.connector2` 的起步格就被这样封死 ✗、周围 ±2 格全无 ✗）；
      · 每个折线段**再切成 ≤ `step_mm`** 的小框 ✓ —— ✗ 旧写法整段一个**外接框** ✗
        ⇒ 斜线（45° 的线一大把 ✓）框得比线宽出好几倍 ✗ ⇒ 过度封锁 ✓。
    """
    items, labels = [], []
    for row in keep:
        net, lay, pts0 = row[0], row[1], row[2]
        mils = row[3] if len(row) > 3 and row[3] else default_mils
        g = U(1.0) * (mils * MIL_MM / 2.0 + CLEAR_MM)
        for i in range(len(pts0) - 1):
            ax, ay = pts0[i]
            bx, by = pts0[i + 1]
            seg = math.hypot(bx - ax, by - ay)
            n = max(1, int(seg / (U(1.0) * step_mm)) + 1)
            for k in range(n):
                t0, t1 = k / float(n), (k + 1) / float(n)
                x1, y1 = ax + (bx - ax) * t0, ay + (by - ay) * t0
                x2, y2 = ax + (bx - ax) * t1, ay + (by - ay) * t1
                items.append((lay, (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)),
                              g, "__keep__"))
                labels.append("保线:%s(%.0f mil)" % (net, mils))
    gv = U(VIA_CLEAR_MM + VIA_SAFE_MM)
    for row in keep_v:
        net, p = row[0], row[1]
        items.append(("both", (p[0], p[1], p[0], p[1]), gv, "__keep__"))
        labels.append("保线过孔:%s" % net)
    return items, labels


def make_grid(rect, cell, items, extra=(), skip_tag=None, labels=None):
    """⇒ 基准栅格 ✓（障碍表全挡上 ✓；板边留边 ✓）

    ★★ 每张网用 `base.clone()` ✓ 再把自己焊盘的地盘 `free_box` 挖回来 ✓ ——
      比"每段重建一次障碍"快得多 ✓（0.15 mm 网格有 2.8 万格 ✗）。
    ★ `labels` = 与 `items` **逐条对齐** 的出处 ✓（2026-10-03 ✓；`--why` 时由
      `obstacles()` 一起返回 ✓）⇒ 栅格能记住"这格是谁挡的" ✓（见 `Grid.OWN` ✓）。
    """
    grid = Grid(rect, cell)
    grid.block_frame(U(EDGE_MM) + U(TRACE_MM / 2 + CLEAR_MM), owner="板边")
    # ★★ 圆角板 ✓（2026-11-09 加 ✗，见 `Grid.block_corners` ✓）：`BOARD_R_MM > 0` 时
    #   把四个角被切掉的格子也挡上 ✓ —— 否则铜会画到板外 ✗（而判据只认矩形 ⇒ 一起瞎 ✗）。
    if BOARD_R_MM > 0:
        grid.block_corners(U(BOARD_R_MM))
    for _i, it in enumerate(items):
        lay, box, grow, _tag = it
        # ★ 容错 ✓：`items` 可能被调用方**追加过** ✓（`gen_routes` 要把“保线”塞进来 ✓）
        #   ⇒ 出处表可能短一截 ✗ ⇒ 短的当“未记录” ✓，**不报错** ✗（诊断不该把主线弄崩 ✓）。
        lab = labels[_i] if labels and _i < len(labels) else None
        for l2 in (LAYERS if lay == "both" else (lay,)):
            grid.block_box(l2, box, grow, owner=lab)
    for lay, box, grow in extra:
        for l2 in (LAYERS if lay == "both" else (lay,)):
            grid.block_box(l2, box, grow, owner="额外障碍")
    return grid


def neck_zones(pads, grow_mm=None):
    """⇒ `[(box, mm 净宽上限), …]` ✓ = **细间距元件附近要缩宽**的区域 ✓（2026-10-01 用户定 ✓）

    起因（实测 ✓，不是推测 ✗）：`U1` = QFN **0.400 mm 间距** ✓、盘 0.600×0.200 ✓
    ⇒ 相邻两盘**边缘只隔 0.200 mm** ✓；而电源网走 **24 mil（0.6096 ✓ 半宽 0.305 ✓）**
    ⇒ 瞄 `VSS` 中心（离 `PA2` 盘边 **0.300** ✓）时 **超了 0.005 mm** ✗
    ⇒ 铜盖住 `PA2` ⇒ **真短路** ✗（独立校验器 ⑤ 抓到 ✓）。

    ★ 缩宽量是**算出来**的 ✓（不拍脑袋 ✗）：净距规则 `CLEAR_MM` = 0.15 ✓、可用间隙 0.300 ✓
      ⇒ **半宽上限 = 0.150** ✓ ⇒ **线宽上限 = 0.300 mm** ✓
      ⇒ **12 mil（0.3048）过不去** ✗（超 0.0048 ✓）⇒ 取 **`NECK_MIL` = 10 mil（0.254 ✓ 半宽 0.127 ✓）** ✓。
    ★ 只**缩**不涨 ✓：信号线本来 12 mil ⇒ 进区也变 10 ✓（绝不把细线“涨”成粗线 ✗）。
    """
    if grow_mm is None:
        grow_mm = NECK_ZONE_MM
    g = U(grow_mm)
    out = []
    for _k, q in pads.items():
        if not q.get("tight"):
            continue                        # ✗ 只对**间隙放不下线宽**的盘缩宽 ✓（2026-10-01 ✓）
        b = q.get("box")
        if not b:
            continue
        out.append(((b[0] - g, b[1] - g, b[2] + g, b[3] + g), NECK_W_MM))
    return out


def in_neck(x, y, zones):
    """点是否落在**缩宽区**里 ✓"""
    for (b, _w) in zones:
        if b[0] <= x <= b[2] and b[1] <= y <= b[3]:
            return True
    return False


def carve_pads(grid, pads, mem, grow, neck_grow=None):
    """把**本网自己焊盘**的铜与净空区改回可走 ✓ ⇒ 线才进得去 ✓

    ✗ 不挖会怎样（实测 ✓）：`U1` 是 QFN20、脚距 0.4 mm ✗ —— 邻脚的净空就把出口
    堵死了 ✗ ⇒ 逐网 0 段全败 ✗。
    """
    for t, c in mem:
        q = pads.get((t, c))
        if not q:
            continue
        # ★★ 细间距盘：只能按**缩宽后的净空**挖 ✓（2026-10-01 用户定 ✓）：
        #   ✗ 按粗线的 `grow`（GND 0.455 ✓）挖 ⇒ 把**隔壁盘的禁落区**一起挖掉了 ✗
        #     ⇒ 粗线就能从别人盘上穿过去 ✓✓（实测这就是 `GND`↔`PA2` 短路的机制 ✓：
        #     `VSS` 与 `PA2` 只隔 0.4 mm ⇒ VSS 的 0.455 挖盘区把 PA2 也包了进去 ✗）。
        gg = grow
        if neck_grow is not None and q.get("tight"):
            gg = neck_grow
            # ★ 与 `obstacles` 里“细间距盘按缩宽算”**同一个值** ✓（两处必须一致 ✗：
            #   一边 0.277 ✓ 一边 0.302 ✗ ⇒ 挖出来的比挡住的还小 ⇒ 一格可走的都没有 ✓）
        for lay in q["lays"]:
            grid.free_box(lay, q["box"], gg, free=True)


# ★★ A* 的**展开上限** ✓（2026-10-01 抽出来并放大 ✗）：
#   ✗ 旧值是硬写的 `400000` ✗ ⇒ 本板 0.10 mm 格 ~ 250×250×2 层×4 向 ≈ **50 万状态** ✗
#     ⇒ **很容易撞上限** ✗ ⇒ `astar` 返回 None ✗ ⇒ 把"其实能布通"误报成"布不通" ✗✗
#     （而且完全不提示 ✗ —— 我当时据此下了"这个摆位无解"的结论 ✗，**是错的** ✗）。
#   ⇒ 默认放大 10 倍 ✓；真撞上也会在下面打印一声 ✗（不静默 ✗）。
ASTAR_LIMIT = 4000000
_ASTAR_HIT = []          # 撞上限**只报一次** ✓（免得刷屏 ✗）
BFS_USED = []            # A* 没搜到、改用 BFS 兜底的记录 ✓（2026-10-01 ✓）


# ★★ 布不通时的**诊断** ✓（2026-10-01 立 ✓，只需 `--why` 打开 ✓）：
#   目的 —— 区分两件事 ✗（以前不分 ✓，所以老在猜 ✗）：
#     ① **真没路** ✗（障碍模型把目标周围堵死了 ✓）；
#     ② **有路但 A* 没搜到 / 代价结构不对** ✗（如撞上限 ✓、或拐弯/换层代价把它顶歪 ✓）。
#   做法：从起点泛洪一遍 ✓（步法、`no_via` 与 `astar` **同口径** ✓）⇒ 看目标格在不在可达集里 ✓。
DIAG = {"on": False, "fails": []}
_ORD_SHOWN = []          # 实排次序**只打一次** ✓（验证开关真的生效 ✓，2026-10-03 ✓）

# ★★ 2026-10-03 ✓：**细间距/裸露焊盘允许“在盘上打过孔”** ✗（QFN 扇出的标准做法 ✓）
#   默认 False ✗ —— 保持 2026-09-30 用户定的“过孔不许打在起/终点盘格上” ✗；
#   开它 ⇒ **只对 `fine` / `epad` 盘**放行 ✓（其它盘照旧禁 ✓）。
#   病（**量出来的** ✓）：0.4 mm 脚距的 `U1` 外圈脚在铜0 **没有出口** ✗（39 格死胡同 ✗，
#   四墙全是邻脚净空 ✗）⇒ 只有“盘上打孔、立刻下到另一层”才出得去 ✗（嘉立创 QFN 均如此 ✓）。
VIA_AT_PAD = False
# ★★ 2026-10-18 加 ✓（**默认 0 = 原行为** ✗）：挖完自己的盘之后，把**别人的盘**按多大的
#   净空重重挡回去 ✓（mm ✓）。
#   病（载板实测 ✓，`_scratch/carrier_wire_geom.py` ✓）：`carve_pads` 会把本网盘外扩
#   `neck_grow`（≈ 0.29 mm ✓）**整片放开** ✗ ⇒ 它**盖住了隔壁盘的禁落区** ✗ ⇒ 而下面那段
#   只按 `grow=0` 重挡**盘框本身** ✗ ⇒ 走线能从 **0.20 mm 的 QFN 脚缝**里**横穿出去** ✗
#   （实测 `CON_RX` 从 pad17 侧向钻出，离 pad18 的铜只有 **0.118 mm** ✗ < 规则 0.15 ✗）。
#   ⇒ 设成 `走线半宽 + 净空`（本项目 = 0.1016 + 0.16 = 0.2616 ✓）就再也不可能穿缝 ✓
#     （0.20 的缝两边各要 0.26 ⇒ 无解 ✓）。
#   ★ 为什么保留默认 0 ✗：库仓 2026-10-01 在像素板上试过"按净空挡" ⇒ **3/9 → 0/9** ✗
#     （那条是 **24 mil**、净空要 0.45 ✓ ⇒ 把细间距件的出口整个堵死 ✓）⇒ 不能直接改默认值 ✗。
REBLOCK_OTHERS_MM = 0.0


# ★★ 2026-10-03 补 ✓：布不通时**逐格报到"谁堵的"** ✓（`--why` 用 ✓）
#   为什么补 ✗：旧诊断只报「可达 39 格 ⇒ 障碍模型堵死了」✗ ✓ ——
#     数字有了 ✓，但"**堵它的到底是哪只盘/哪根线**"还是不知道 ✗ ⇒ 还得回去猜 ✗
#     （改判据先改"能不能一眼看出病在哪" ✓）。
def _cell_report(grid, lay, ix, iy):
    """一格的状态 ✓：可走 ✓ / 界外 ✗ / **被谁挡住** ✓"""
    if not grid.inside(ix, iy):
        return "界外"
    if grid.free(lay, ix, iy):
        return "可走"
    return "挡住(%s)" % (grid.own_at(lay, ix, iy) or "未记录")


def _why_report(grid, lay, c, no_via):
    """把一个**盘格**的四周（含换层 ✓）逐格报出来 ✓ —— 回答"它是怎么被围死的" ✓"""
    ix, iy = grid.rc(*c)
    nl = "copper1" if lay == "copper0" else "copper0"
    out = ["本格=%s" % _cell_report(grid, lay, ix, iy)]
    for dx, dy, nm in ((1, 0, "东"), (-1, 0, "西"), (0, 1, "北"), (0, -1, "南")):
        out.append("%s=%s" % (nm, _cell_report(grid, lay, ix + dx, iy + dy)))
    if (ix, iy) in no_via:
        out.append("换层=禁落区 ✗")
    else:
        out.append("换层=%s" % _cell_report(grid, nl, ix, iy))
    return "｜".join(out)


def grid_free(grid):
    """全板**可走格数** ✓（用来判"可达 N 格"是大是小 ✓）"""
    return sum(sum(g) for g in grid.g.values())


def boundary_report(grid, reach, topn=6):
    """可达区的**边界**上都是**谁的**障碍 ✓ ⇒ 回答"它被谁围住的" ✓（2026-10-03 ✓）

    ✗ 为什么还要这一问 ✗：`_why_report` 只看**紧邻那一圈** ✓ ⇒ 那一圈常常是"可走"✓
      （因为围住它的东西在**更外面** ✓ —— 实测：`BR+` 起点可达 **2.4 万格（≈全板 92% ✓）**✗、
      终点那一格四面也都可走 ✗，但目标就是不可达 ✗）⇒ 必须看**可达区的边界** ✓：
      边界上出现的出处 ✓ = "把它圈在这个区域里的东西" ✓。
    """
    cnt = {}
    for (lay, (ix, iy)) in reach:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (lay, (ix + dx, iy + dy))
            if nb in reach or not grid.inside(nb[1][0], nb[1][1]):
                continue
            if grid.free(nb[0], nb[1][0], nb[1][1]):
                continue                    # 可走但不在可达集 ⇒ 另成一个区域 ✓（不记 ✓）
            lab = grid.own_at(nb[0], nb[1][0], nb[1][1]) or "未记录"
            cnt[lab] = cnt.get(lab, 0) + 1
    return sorted(cnt.items(), key=lambda kv: -kv[1])[:topn]


def reach_bbox(grid, reach):
    """可达区的**范围** ✓（mm ✓）⇒ 回答"这个口袋**在哪儿、多大**" ✓（2026-10-03 ✓）

    ✗ 为什么需要 ✗：只知道"39 格"还是看不出它在**QFN 环内**还是**环外** ✗ ——
      而这两种情况要改的东西**完全不同** ✓（环内 = 出口全被封 ✓；环外 = 外面有东西挡住 ✓）。
    """
    if not reach:
        return None
    xs = [grid.xy(i, j)[0] / U(1.0) for _l, (i, j) in reach]
    ys = [grid.xy(i, j)[1] / U(1.0) for _l, (i, j) in reach]
    return (min(xs), min(ys), max(xs), max(ys))



def _flood_core(grid, lay0, start, no_via=(), want=None, via_at_start=False, via_at_end=False,
                cap=None):
    """泛洪内核 ✓ —— **唯一实现** ✓：`flood`（要可达集 ✓）与 `bfs_path`（要一条路 ✓）都走它 ✓

    ★ 邻居规则 = `astar` 那一套 ✓（四邻 ✓ + 换层 ✓），**并且**照 `astar` 的过孔规矩：
      起点格 / 终点格**不许打孔** ✗（要换层得先离开盘 ✓，见 `astar` 函数头注 ✓）——
      ✗ 老 `flood` 既不看 `no_via` ✓、也不禁终点打孔 ✗ ⇒ 它说"可达"而 `astar` 说"无路" ✓
      ⇒ 两边口径不一致 ✗（2026-10-01 实测 `5V` 就卡在这个矛盾上 ✓，查了很久 ✗）。
    ★★ 2026-10-03 ✓：`via_at_start`/`via_at_end` = 细间距/裸露焊盘**允许盘上打孔** ✗
      （QFN 扇出 ✓，见 `VIA_AT_PAD` ✓）—— 只在 `VIA_AT_PAD` 开时由调用方传入 ✓。
    ★★ `cap` ✓（2026-10-05 加 ✓）：“泛洪到 `cap` 个状态就**停** ✓（只用来回答
      "这只脚的脚口**够不够大**" ✓，不需要整个区域 ✓）—— 健康时早停 ✓ ⇒ 快 ✓。
      返回的是**截断过**的 `seen` ✓（大小 = 至少 `cap` ✓），调用方按 `≥ cap` 解释 ✓。
    ⇒ 返回 `(seen, prev, hit)` ✓（`hit` = 撞到的目标状态 ✓，没给 `want` 就是 `None` ✓）
    """
    s = (lay0, grid.rc(*start))
    if not grid.free(s[0], s[1][0], s[1][1]):
        return set(), {}, None
    want = {(w[0], w[1]) for w in (want or ())}
    seen, prev, st, head = {s: 0.0}, {}, [s], 0
    while head < len(st):
        cur = st[head]
        head += 1
        cl, (ix, iy) = cur
        if cur in want:
            return seen, prev, cur
        if cap is not None and len(seen) >= cap:
            return seen, prev, None        # ★ 够大了 ⇒ 不用再泛 ✓（调用方只看"够不够大"✓）
        nl = "copper1" if cl == "copper0" else "copper0"
        nbrs = [(cl, (ix + dx, iy + dy)) for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        _can_via = (ix, iy) not in no_via and (
            ((ix, iy) != s[1] and cur not in want)
            or (via_at_start and (ix, iy) == s[1])
            or (via_at_end and cur in want))
        # ★★ 2026-11-09 加 ✓：**兜底路径也要过过孔净空** ✗ ——
        #   ✗ `bfs_path` 走的是这里 ✗，先前只在 `astar` 里加了 `_via_space` ✗
        #   ⇒ 实测 v126 的 4 颗 GND 孔离 `RC` 的线只有 0.098 mm ✗（差 0.05 才到 4 mil ✓）。
        #   口径与 `astar` **同一份**函数 ✓（不许各写一遍 ✗）。
        if _can_via:
            _r = _via_r(grid)
            if not (_via_space(grid, cl, ix, iy, _r)
                    and _via_space(grid, nl, ix, iy, _r)):
                _can_via = False
        if _can_via:
            nbrs.append((nl, (ix, iy)))
        for nxt in nbrs:
            if nxt in seen or not grid.free(nxt[0], nxt[1][0], nxt[1][1]):
                continue
            seen[nxt] = 0.0
            prev[nxt] = cur
            st.append(nxt)
    return seen, prev, None


def flood(grid, lay0, start, no_via=(), via_at_start=False, via_at_end=False, cap=None,
          want=None):
    """从起点泛洪 ✓ ⇒ 可达状态集 `{(层, (ix, iy))}` ✓（与 `astar` 同口径 ✓，见 `_flood_core` ✓）

    ★ 返回**集合** ✓（2026-10-01 修 ✗）：`_flood_core` 内部用 `{状态: 代价}` 记 seen ✓，
      ✗ 直接把它当集合返回 ⇒ 调用方一碰 `&` / `|` 就 TypeError ✗（实测 `_work/probe_reach.py` ✓）。
    ★ `cap` ✓（2026-10-05 ✓）：泛到 `cap` 个状态就停 ✓ ⇒ 返回的集合**至少** `cap` 个 ✓
      （用来问"这只脚的脚口够不够大" ✓，见 `trapped_pins` ✓）。
    ★ `want` ✓（2026-10-05 ✓）：泛到其中**任意一个**就**立刻返回** ✓ ——
      "**它还能不能连上**"这一问 ✓ 在**能**的时候**很快** ✓（广度优先 ⇒ 先碰最近的那个 ✓）。
    """
    return set(_flood_core(grid, lay0, start, no_via, want=want,
                           via_at_start=via_at_start, via_at_end=via_at_end, cap=cap)[0])


def bfs_path(grid, lay0, start, goals, no_via=(), via_at_start=False, via_at_end=False):
    """**朴素 BFS 找一条路** ✓ ⇒ `[(层, (ix, iy)), …]` 或 None ✓（与 `astar` 的邻居规则**同一份** ✓）

    ★★ 为什么要有它 ✗（2026-10-01 实测 ✓）：`5V` 的四个目标，`flood` 说**可达** ✓、
      起点格也**空** ✓，可 `astar` 一条都搜不出来 ✗（也没撞上限 ✓）——
      带代价/加罚的搜索偶尔就会这样 ✓ ⇒ **不能让"搜索没搜到"把本来布得通的线判死** ✗。
      ⇒ 兜底：`not path` 且 `flood` 说可达 ⇒ 用**不带任何代价**的 BFS 再来一次 ✓
        （它一定能找出来 ✓ —— 与 `flood` 用的是同一份邻居规则 ✓）。
      ⚠️ 代价：BFS 的路径**不优化拐弯** ✓（折点可能多几个 ✓）⇒ 只当**兜底**用 ✗、不替代 A* ✓。
    """
    want = [(lay, grid.rc(*xy)) for lay, xy in goals]
    _seen, prev, hit = _flood_core(grid, lay0, start, no_via, want=want,
                                   via_at_start=via_at_start, via_at_end=via_at_end)
    if hit is None:
        return None
    path = [hit]
    node = hit
    while node in prev:
        node = prev[node]
        path.append(node)
    return list(reversed(path))


def escape_shadow(grid, pads, net_pads, net, r_mm=None, protect=None):
    """别人的脚口**影子格** ✓ = 距**别网焊盘** ≤ `r_mm` 的格子 ✓（按**格号**给 ✓）

    ✗ 为什么要它（像素板**实测** ✓）：光板上那些"差网"的目标脚**本来就在主区域里** ✓
      （34350／35114 格 ✓）⇒ 口袋是**线切出来的** ✗ ⇒ 走别人脚口附近时要**加钱** ✓
      （✗ 不是禁死 ✓）⇒ 宁可绕一点 ✓，别把那只脚关进小口袋 ✗。
    ★ 只针对**别的网**的盘 ✓（本网的盘自己会挖开 ✓）；格号用**库自己的 `grid.rc`** ✓
      （✗ 不自己拍 "x/sketch" 的换算 ✗）。

    ★★ `protect` = **只保护这些网**的脚口 ✓（2026-10-05 加 ✓，默认 None = 全保护 ✓）：
      像素板**实测**的病 ✓ —— `GND` 与 `RC` **抢同一个"早布"的位子** ✗：谁先谁活 ✓、
      谁后就死 ✗，总数卡在 8/9 ✓。根因是**已经布完的网**根本不需要保护 ✓
      （它的脚已经连上了 ✓，再被围住也不影响通断 ✓）⇒ 保护集应当**随布线推进而缩小** ✓
      （只剩"还没布完的网" ✓ = 那些**后来者** ✓）。见 `ESCAPE_PROTECT` ✓。
    """
    if not ESCAPE_COST_MM:
        return None
    r = U(r_mm if r_mm is not None else ESCAPE_R_MM)
    mine = set(net_pads.get(net) or ())
    # ★ `protect` 给定时：盘 → 网 反查 ✓（表从 `net_pads` 现建 ✓，✗ 不另存字段 ✗）
    owners = None
    if protect is not None:
        owners = {}
        for n2, ps2 in net_pads.items():
            if n2 in protect:
                for k2 in ps2:
                    owners.setdefault(k2, n2)
    cells = set()
    for k, q in pads.items():
        if k in mine or not q.get("box"):
            continue
        if owners is not None and k not in owners:
            continue                 # ★ 这家的网**已经布完**（或不在保护集 ✓）⇒ 不占影子 ✓
        b = q["box"]
        i0, j0 = grid.rc(b[0] - r, b[1] - r)
        i1, j1 = grid.rc(b[2] + r, b[3] + r)
        for i in range(min(i0, i1), max(i0, i1) + 1):
            for j in range(min(j0, j1), max(j0, j1) + 1):
                cells.add((i, j))
    return cells or None


def trapped_pins(grid_for, pend, net, net_pads, pads, novia_for,
                 watch=None, cap=None):
    """★★「**这一段线把谁切断了**」✓（2026-10-05 加 ✓ = 仓规「布线不许切断别人的脚口」✓）

    判据 ✓（**量**出来的 ✓，而且**与 Fritzing 同义** ✓，见 §13 ✓）：
      某只**还没布完**的网的脚 ✓ ——
      · 在 `grid_for(n2, False)`（试放之前 ✓）上**能**连到它自己的伙伴脚 ✓；
      · 在 `grid_for(n2, True)`（试放之后 ✓）上**连不上**了 ✗；
      ⇒ 就是**这一段线**切的 ✗ ⇒ 返回 `[(网, 脚, 1, 0), …]` ✓。

    ✗ 为什么不用"脚口格数 < 400"那个判据 ✓（**实测** ✓，像素板 ✓）：`RC.connector1`
      还剩 **431 格** ✓（> 400 ⇒ 判"健康" ✗）**可是它已经连不上 `C1.connector0` 了** ✗
      —— 格数是个**代理量** ✗，代理量总会在某一处对不上真问题 ✓；
      而"**能不能连上**" ① 直接就是 Fritzing 的语义 ✓（§13 ✓）② 还是**早停**的 ✓
      （能连上时泛洪一碰伙伴脚就返回 ✓ ⇒ 比数格子还快 ✓）。
    ★ 只要**穿过那一步**就会被抓住 ✓ —— 封口常是一刀一刀累积的 ✓（20000 → … → 431 → 断 ✓），
      "通→断"那一刀就是它 ✓。
    ★ `grid_for(n2, after)` = **按 `n2` 自己的口径**摆好的栅格 ✓（**关键** ✓，见 `_route_once` 里那支 ✓）——
      ✗ 拿"**正在布那张网**"的栅格去量别人的脚 ✗ 量不准（**实测** ✓：`--escape-wall`
      跑了 18 次、0 次命中 ✓，就是因为①本网已布的线没算上 ✗、②别人的盘没挖开 ✗）；
    ★ `watch` = 只查**离新线够近**的脚 ✓（性能 ✓）；`cap` ✓ = 泛洪上限 ✓
      （**本来就连不上**或地方特别大的脚会泛到上限 ✓ ⇒ 那时**不赖这一刀** ✗，`continue` ✓）；
    ★ `novia_for(net)` = **按网**的过孔禁落区 ✓ —— 用**别人的网**自己的口径 ✓。
    """
    hits = []
    for n2 in sorted(pend):
        if n2 == net:
            continue
        nv = novia_for(n2)
        partners = [k for k in net_pads[n2] if k in pads and pads[k].get("box")]
        if len(partners) < 2:
            continue
        for k2 in partners:
            q = pads[k2]
            c = q["c"]
            if watch and not (watch[0] <= c[0] <= watch[2]
                              and watch[1] <= c[1] <= watch[3]):
                continue
            vs_ = bool(VIA_AT_PAD and (q.get("fine") or q.get("epad")))

            def _can(g, _c=c, _q=q, _vs=vs_, _nv=nv, _k2=k2):
                """按 `g` 量：这只脚**还能不能**碰到同网别的脚 ✓"""
                want = set()
                for kk in partners:
                    if kk == _k2:
                        continue
                    for lb in pads[kk]["lays"]:
                        want.add((lb, g.rc(*pads[kk]["c"])))
                reach = _flood_core(g, _q["lays"][0], _c, _nv, want=want,
                                    via_at_start=_vs, via_at_end=_vs, cap=cap)[0]
                return bool(want & set(reach))

            if not _can(grid_for(n2, False)):
                continue              # 本来就连不上 ✗（别的锅 ✓）/ 泛到上限没碰上 ✓ ⇒ 不赖这一刀 ✗
            if not _can(grid_for(n2, True)):
                hits.append((n2, k2, 1, 0))
    return hits


def _via_r(grid):
    r"""过孔合法所需的**额外**格子半径 ✓（配合 `_via_space` ✓）

    ★★ 为什么需要（2026-11-09 ✓，用户指出 v121 里有 6 处过孔贴别的网的线 ✓）：
      栅格里的障碍是按「**一根线**的半宽 + 净距」膨胀的 ✓（= `TRACE_MM/2 + CLEAR_MM` ✓）
      ⇒ “这格可走”只意味着“能放**线**” ✗；而**过孔的铜盘半径是 `VIA_CLEAR_MM` = 0.30**
      ✗ ⇒ 比线半宽（0.1016）宽出 **0.1984 mm** ✗ ⇒ 按线宽判出来的合法位，放孔就会
      **贴到隔壁网的线上** ✗（实测：`过孔(35.93,9.77)` 与 5V 的线净距 **−0.002 mm** ✗，
      另有 5 处 0.090~0.098 mm ✗ —— 都低于 4 mil 工艺下限 ✓）。

    ⇒ 额外要的 = `VIA_CLEAR_MM − TRACE_MM/2` ✓，换算成格数 ✓。
      于是总净距 ≥ `(TRACE/2 + CLEAR) + 额外` = **`VIA_CLEAR + CLEAR`** ✓（= 0.45 mm ✓）。
    """
    need = U(VIA_CLEAR_MM - TRACE_MM / 2.0)
    return max(0, int(math.ceil(need / grid.cell - 1e-9)))


def _via_space(grid, lay, ix, iy, r):
    r"""过孔位置周围 `r` 格（Chebyshev ✓）**全部可走** ⇒ 放孔不会贴到别的铜 ✓"""
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if not grid.free(lay, ix + dx, iy + dy):
                return False
    return True


def astar(grid, lay0, start, goals, via_cost, blocked_extra=None, avoid=None, avoid_w=0.0,
          avoid2=None, avoid2_w=0.0,
          no_via=(), turn=0.0, pen_layer=None, pen=0.0, via_at_start=False, via_at_end=False):
    """两层 A* ✓：`start`/`goals` = `(lay, (x, y))` ✓ ⇒ 路径 `[(lay, (x,y)), …]` 或 None ✓

    `avoid` = **加罚的格子**（`{(ix, iy)}` ✓）+ `avoid_w` = 每格加罚多少 ✓
      ⇒ 电源/地走中间时被顶去绕边 ✓（**「留路」** ✓，见 `MID_KEEP_*` ✓）。
      ★ 罚不是"禁止" ✓ —— 中间确有要接的脚（QFN 在内）✓ ⇒ 只把"穿过"变贵 ✓，
        还是**能走到** ✓（保证不会因禁死而变成布不通 ✗）。

    ★★ 2026-09-30 修 ✗：**过孔不许打在起点/终点盘的格子上** ✓（用户原话：
      「有时候需要添加过孔，来跨层连接」✓ —— 过孔是对的 ✓，但**位置**必须是
      "**离开焊盘之后**" ✓）。
      ✗ 旧写法允许"一开场就在起点盘上换层" ✗ ⇒ 写回时又把该段起点**吸附到焊盘中心** ✗
        ⇒ 那是一条 **copper1 的铜从 copper0 的 SMD 盘正中心出发** ✗ ——
        **看着接上了、电气上根本没接** ✗（实测三处悬空端点就是这个 ✓）。
      ⇒ 现在：起点/终点那两格**只准走本层** ✓，要换层得**先离开盘** ✓ 再换、
        再绕回盘自己那层来收尾 ✓（这才是过孔真正的用法 ✓）。
    """
    def key(S):
        return S
    # ★★ 2026-09-30 加两项（用户："PCB 文件看不懂也改不了" ✓）：
    #   · `turn` = **拐弯代价** ✓ —— ✗ 旧状态只有 `(层, 格)` ✗ ⇒ 无法给拐弯计费 ✗；
    #     现在状态 = `(层, 格, 来向)` ✓（来向 4 = 起点 ✓）⇒ 直行 1.0 ✓、拐弯 +`turn` ✓
    #     ⇒ 路径更直 ✓、折点更少 ✓ ⇒ `split_touchings` 切出的走线对象更少 ✓ ⇒ **Fritzing 里好读好改** ✓。
    #   · `pen_layer`/`pen` = **非主层**每格加 `pen` 分 ✓ ⇒ 每张网尽量待在自己的主层 ✓
    #     ⇒ 只在必要时跨层 ✓ ⇒ 过孔变少 ✓（本板下限 5 ✓、旧版 18 ✗）。
    DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))
    s = (lay0, grid.rc(*start), 4)
    if not grid.free(s[0], s[1][0], s[1][1]):
        return None
    gset = set()
    for lay, xy in goals:
        gset.add((lay, grid.rc(*xy)))
    if (s[0], s[1]) in gset:
        return [(s[0], s[1])]
    s_cell = s[1]
    g_cells = {g[1] for g in gset}
    seen = {s: 0.0}
    pq = [(0.0, 0, s)]
    prev = {}
    cnt = 0
    while pq:
        f, _o, cur = heapq.heappop(pq)
        cl, (ix, iy), cd = cur
        if (cl, (ix, iy)) in gset:
            path, node = [], cur
            while node in prev:
                path.append((node[0], node[1]))
                node = prev[node]
            path.append((node[0], node[1]))
            return list(reversed(path))
        cnt += 1
        if cnt > ASTAR_LIMIT:
            # ★ 撞上限时**报一声** ✗（不静默 ✗）—— 否则"能布"会被当成"无解" ✗（2026-10-01 踩过 ✓）
            if not _ASTAR_HIT:
                _ASTAR_HIT.append(1)
                print("   ⚠ A* 展开到上限 %d ⇒ 这条**可能**本来布得通 ✗（不得当\"无解\" ✗）"
                      % ASTAR_LIMIT)
            return None
        g0 = seen[cur]
        onpen = pen if (pen_layer is not None and cl == pen_layer) else 0.0
        nbrs = []
        for di, (dx, dy) in enumerate(DIRS):
            step = 1.0 + onpen
            if cd != 4 and cd != di:
                step += turn                       # ★ 拐弯加钱 ✓
            nbrs.append(((cl, (ix + dx, iy + dy), di), step))
        # ★★ 过孔只准打在"**离开焊盘之后**" ✓ —— 起点/终点那两格禁掉 ✗（见函数头注 ✓）：
        #   ✗ 否则过孔会落在 SMD 盘中心 ✗ ⇒ 换层后的铜虽然"看着从盘心出发"✗，
        #     但那个盘在**另一层** ✗ ⇒ 电气上没接上 ✗（实测三处悬空端点 ✓）。
        #   ★★ 2026-10-03 ✓：`via_at_start`/`via_at_end` = 细间距/裸露盘**放行盘上打孔** ✗
        #     （QFN 扇出 ✓，见 `VIA_AT_PAD` ✓）—— 有过孔就有真铜接上下两层 ✓，不是假接 ✗。
        _can_via = (ix, iy) not in no_via and (
            ((ix, iy) != s_cell and (ix, iy) not in g_cells)
            or (via_at_start and (ix, iy) == s_cell)
            or (via_at_end and (ix, iy) in g_cells))
        # ★★ 2026-11-09 加 ✓：过孔要按**铜盘半径**留空 ✗（不能拿“线半宽”的判据顶 ✗）——
        #   光看 `grid.free()` 只保证“这格能放**线**”✓，孔盘比线宽 0.1984 mm ✗
        #   ⇒ 实测 v121 有 6 处孔贴到别的网的线（最近 −0.002 mm ✗）。
        #   这里要求**两层**的 5×5（r 由 `_via_r` 算 ✓）都空 ✓ ⇒ 净距 ≥ VIA_CLEAR+CLEAR ✓。
        if _can_via:
            _r = _via_r(grid)
            _oth = 'copper0' if cl == 'copper1' else 'copper1'
            if not (_via_space(grid, cl, ix, iy, _r)
                    and _via_space(grid, _oth, ix, iy, _r)):
                _can_via = False
        if _can_via:
            nbrs.append((('copper0' if cl == 'copper1' else 'copper1', (ix, iy), cd), via_cost))
        for nxt, w in nbrs:
            nl, (jx, jy), _nd = nxt
            if not grid.free(nl, jx, jy):
                continue
            ng = g0 + w
            if avoid is not None and (jx, jy) in avoid:
                ng += avoid_w          # ★ 「留路」加罚 ✓（不是禁死 ✓，仍能走到 ✓）
            if avoid2 is not None and (jx, jy) in avoid2:
                ng += avoid2_w         # ★ **脚口影子**加罚 ✓（2026-10-05 ✓）——
                #   走别人脚口附近要加钱 ✓ ⇒ 宁可绕一点 ✓，别把那只脚关进口袋 ✗。
            if ng < seen.get(nxt, 1e18):
                seen[nxt] = ng
                prev[nxt] = cur
                h = min(abs(jx - g[1][0]) + abs(jy - g[1][1]) + (0 if nl == g[0] else via_cost)
                        for g in gset)
                heapq.heappush(pq, (ng + h, -ng, nxt))
    return None


def _flush(segs, cur, grid):
    """把一段（同层、同向 ✓）收成线段 ✓"""
    if len(cur) >= 2:
        segs.append((cur[0][0], grid.xy(*cur[0][1]), grid.xy(*cur[-1][1])))


def path_to_segments(path, grid):
    """格子路径 ⇒ 线段（同层、同方向合并 ✓）＋ 过孔位置 ✓

    ★★ 转角必须**收到转角点本身** ✓（即 `b` ✓）—— ✗ 老版收到 `path[j-1]` ✗
      ⇒ 相邻两段之间**正好空一格** ✗（实测 0.150 mm ✓）⇒ 整条铜箔是**断**的 ✗
      （而且布线器自己的 `ok` 只说明「A* 找到了路」✗，从不检查拼出来的几何 ✗
       ⇒ 是**写回器的独立复核**抓出来的 ✓ —— 见仓规「不许自证」✓）。
      ⇒ 判据：段与段**必须共享端点** ✓（Fritzing 的 `<connect>` 只认端↔端 ✓）。
    """
    segs, vias = [], []
    cur = [path[0]]                      # 当前段：同层、同向的点列 ✓
    for a, b in zip(path, path[1:]):
        if a[0] != b[0]:                 # 换层 ⇒ 过孔 ✓
            vias.append(grid.xy(*a[1]))
            _flush(segs, cur, grid)
            cur = [b]
            continue
        if len(cur) >= 2:
            d1 = (a[1][0] - cur[-2][1][0], a[1][1] - cur[-2][1][1])
            d2 = (b[1][0] - a[1][0], b[1][1] - a[1][1])
            if d1 != d2:                 # 转向 ⇒ 本段收到**转角 a** ✓
                cur.append(a)
                _flush(segs, cur, grid)
                cur = [a]
        cur.append(b)
    _flush(segs, cur, grid)
    return segs, vias


def seg_hits_rect(p, q, rect, half=0.0):
    r"""线段（沿法向展宽 `half` ✓）与矩形相碰 ⇒ True ✓

    ★ 用途 ✓：判“这段铜是不是**压住**了某个焊盘” ✓ —— 用户 2026-09-30 定：
      **不许线压任何焊盘** ✓，含**没有网的空脚** ✓。
      理由 ✗（实测 ✓）：Fritzing 里“线盖住盘”就等于**接通** ✗
      ⇒ 空脚会被悄悄接进那条网 ✗；且以后要用那个脚时才发现短线 ✗。
    ★ 只管几何 ✓；**层由调用者先筛** ✓（不同层不算碰 ✓ ——
      ✗ 实测：分层前报出过 5 个假阳性 ✗，全是 copper1 的线从 copper0 的盘上方经过 ✓）。
    """
    x0, y0, x1, y1 = rect[0] - half, rect[1] - half, rect[2] + half, rect[3] + half

    def inside(z):
        return x0 <= z[0] <= x1 and y0 <= z[1] <= y1

    if inside(p) or inside(q):
        return True

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def onseg(o, a, b):
        return (min(o[0], b[0]) - 1e-12 <= a[0] <= max(o[0], b[0]) + 1e-12
                and min(o[1], b[1]) - 1e-12 <= a[1] <= max(o[1], b[1]) + 1e-12)

    for e1, e2 in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
                   ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        d1, d2 = cr(e1, e2, p), cr(e1, e2, q)
        d3, d4 = cr(p, q, e1), cr(p, q, e2)
        if ((d1 * d2 < 0 and d3 * d4 < 0)
                or (abs(d1) < 1e-12 and onseg(e1, p, e2))
                or (abs(d2) < 1e-12 and onseg(e1, q, e2))
                or (abs(d3) < 1e-12 and onseg(p, e1, q))
                or (abs(d4) < 1e-12 and onseg(p, e2, q))):
            return True
    return False


def pads_covered(segs, pads, own, half):
    r"""⇒ 被这段铜**压住**的焊盘 key 集合 ✓（`own` = 这条线自己的两端 ✓ 不算 ✓）

    ★★ 层字段**只能用 `pad_index` 的那一套** ✓（`lays` ✓）——
      ✗ 我第一版写成 `w.get("thr")`/`w.get("layer")` ✗ ⇒ 两者都是 None ✗
      ⇒ `lays=(None,)` ⇒ `lay not in lays` 永远成立 ⇒ **一次也没触发** ✗
      ⇒ 跑出来的文件与改之前**字节级相同** ✗（实测 ✓ 这才发现 ✓）。
      教训（本仓第 8 条 ✓）：**改前先看结构里到底叫什么** ✗。
    """
    bad = set()
    for lay, p, q in segs:
        for key, w in pads.items():
            if key in own:
                continue
            lays = w.get("lays") or (LAYERS if w.get("thr") else (w.get("layer"),))
            if lay not in lays:
                continue
            b = w.get("box")
            if b and seg_hits_rect(p, q, b, half):
                bad.add(key)
    return bad


def pad_index(model):
    """⇒ `{(位号, connectorN): dict(lays, c, box)}` ✓（层已含"翻面对调"的修正 ✓）"""
    out = {}
    for q in model["pads"]:
        lays = [l for l in (LAYERS if q["thr"] else (q["layer"],)) if l in LAYERS]
        if not lays:
            continue
        out[(q["title"], q["cid"])] = dict(
            lays=lays, box=q["box"],
            # ★★ 过孔例外的两个标记要**带过来** ✓（2026-10-01 ✓，否则布线器看不见 ✗）：
            #   `epad` = 裸露焊盘 ✓、`fine` = 细间距盘 ✓ ⇒ 同网时它们不设禁落区 ✓
            #   （校验器 `pcb_check` 用**同一套**标记判 ✓，两边口径一致 ✓）
            epad=bool(q.get("epad")), fine=bool(q.get("fine")),
            # ★★ 「该缩宽」标记也必须带过来 ✗（2026-10-01 实测踩过 ✓）：
            #   ✗ 漏了它 ⇒ `neck_zones()` 拿到的一律是 `None` ⇒ **缩宽区是空的** ✗
            #     ⇒ 写回不缩宽 ✗ ⇒ 实测「缩宽段 **0** 条」✗ + 独立复核报
            #       「④ 同层交叉 6 处」✗ 与「⑤ GND 粘上 U1.connector2」✗ 一起回来 ✓。
            #   ★ 判据本身只写在 `pcb_check.collect` 一处 ✓（`tight` / `gap_mm` ✓）⇒ 这里只**搬运** ✓。
            tight=bool(q.get("tight")), gap=q.get("gap_mm"),
            # ★ 焊盘中心**只有一个口径** ✓：用 `part_pads` 的 `abs` ✓
            #   ✗ 别自作聪明取外接框中心 ✗ —— 两者实测差 0.05 mm ✗ ⇒
            #   布线器吸附到 A ✓、写回器按 B 找焊盘 ✗ ⇒ 焊盘端对不上 ✗（悬空端点 ✗）。
            c=q["c"])
    return out


# ★★ 2026-10-05 加 ✓（**默认关** ✗；本项目实测要开 ✓）：
#   病（**量出来的** ✓，`_work/diag_ripup.py` ✓）：终点脚被困在小口袋里 ✗，
#   而封口的是**别的网先布下去的线 / 过孔** ✓——
#     · `RC` 的 `U1.connector1` 口袋 **33 格** ✗，封口：`线:DATA_IN×10` ✓、`盘:U1.connector0×9` ✓ …
#     · `GND` 的 `C1.connector1` 口袋 **109 格** ✗，封口：`线:COIL_A×16` ✓、`过孔:LED_DIN×11` ✓ …
#   而默认次序把 `RC` 排第 7 ✗、`GND` 排**最后** ✗ ⇒ 轮到它们时那条缝已经没了 ✓。
#   ⇒ 新键 = **先布「被围得最死」的脚** ✓。
#   ★ 判据取**便宜的那个** ✓（不求精确 ✓）：每只脚的 `VIA_PAD_KEEPOUT_MM` 光晕里
#     压着几块**障碍** ✓，按网求和 ✓，越大越先 ✓（无洪水 ✓、纯几何 ✓，本板 ~3.6 万次比较 ✓）。
ORDER_DIFFICULTY = False
# ★★ 2026-10-05 加 ✓（**默认关** ✗）：拆线重布时"**拆谁**"按**线↔盘**距离排 ✓
#   （= 量出来的封口者 ✓），✗ 不再是 `near_net` 的"盘↔盘"猜测 ✓。
#   起因：库自己的诊断点名 `线:DATA_IN` 封 `RC` 的出口 ✓、`线:COIL_A` 封 `GND` 的 ✓。
RIP_BY_WIRES = False
# ★★ 2026-10-05 加 ✓（**默认关** ✗）：把「**脚口闸门**」接进**候选解的打分** ✓。
#   由来（像素板实测 ✓）：光板上那两只"差网"的目标脚本来在**主区域**里 ✓ ⇒
#   口袋是**线切出来的** ✗ ⇒ 规则 = **布线不许切断别人的脚口** ✓。
#   而人被确认过的交付件（`pixel-pcb-v69.fzz`）上该闸门报 **0 只** ✓
#   ⇒ **规则与实物相容** ✓（闸门没有把已接受的成品判死 ✓）。
#   ⇒ 打分时多一维：**被封成小口袋的脚数越少越好** ✓（接在连通数之后、长度之前 ✓）。
ESCAPE_PENALTY = False
# ★★ 2026-10-05 加 ✓（**默认关** ✗，本项目选 ② 时打开 ✓）：**逐路径**的脚口代价 ✓
#   —— 走"**别人脚口附近**"的每一格加 `ESCAPE_COST_MM` ✓（✗ 不是禁死 ✓）
#   ⇒ 宁可绕一点 ✓，也别把那只脚关进小口袋 ✗（见 `escape_shadow` ✓）。
#   ★ 为什么必须**逐路径**✗（2026-10-05 实测 ✓）：接在**候选解打分**上（`ESCAPE_PENALTY` ✓）
#     **没用** ✗ —— 打分第一维是连通数 ✓，它一旦不同 ✓ 后面的维就轮不上说话 ✓
#     （实测仍 7/9 ✗）⇒ 只能进**每步代价** ✓。
ESCAPE_COST_MM = 0.0          # 每格加价（mm ✓；0 = 关 ✓）
ESCAPE_R_MM = 0.45            # 影子半径（mm ✓）—— 比过孔禁落 0.55 稍小 ✓
# ★★ 「只保护**还没布完的网**的脚口」✓（2026-10-05 加 ✓，默认关 ✗，CLI `--escape-protect` ✓）：
#   ✗ 病的模样（像素板实测 ✓）：`GND` 与 `RC` **抢同一个早布位** ✓ ⇒ 谁先谁活 ✓、谁后就死 ✗，
#     总数卡在 8/9 ✓。根因 = 保护集里混进了**已经布完的网** ✗ —— 它们已经连上了 ✓，
#     再被围住也不影响通断 ✓ ⇒ 白占影子 ✓、把后来者逼得没路走 ✗。
#   ✓ 改法：每段布线前重算影子 ✓，**只**把"还没布完的网"的盘算进去 ✓（有界 ✓、一处调用 ✓）。
#   ★ 随布线推进，保护集**单调缩小** ✓；失败的网**留在集合里** ✓（还有机会重来 ✓）。
ESCAPE_PROTECT = False
# ★★ 「**不许切断别人的脚口**」✓（2026-10-05 加 ✓，默认关 ✗，CLI `--escape-wall` ✓）：
#   规则正文 = 仓规 §5b「布线不许把**还没布完的网**的脚关进小口袋」✓。
#   ✗ 为什么"影子加价"那条路走不通 ✓（像素板**实测** ✓）：`--escape-cost` 只在**盘外 0.45 mm**
#     那一圈加价 ✗，而**围住脚的那道墙通常在外圈** ✗（`R1.connector1` 的墙离它 > 0.45 mm ✓）
#     ⇒ 半径扫到 **2.0 mm 也还是 7/9** ✗ —— 封口者**根本没被罚到** ✓。
#   ✓ 改法：**直接量**（不估 ✗）—— 把这一段线**试放上去** ✓（`simulate_commit` ✓），
#     再对"还没布完的网"的脚**泛洪** ✓（`trapped_pins` ✓）：
#     某只脚**从"够大"掉成"小口袋"** ✓ ⇒ 就是这段线切的 ✗ ⇒ **禁掉这条走廊重搜** ✓。
#   ★ 有界 ✓：只看新线 `WATCH_MM` 以内的脚 ✓、泛洪带上限 ✓（够大就早停 ✓）、最多改道几次 ✓。
ESCAPE_WALL = False
ESCAPE_WALL_TRIES = 4        # 最多改道几次 ✓（每改一次多搜一次 A* ✓）
ESCAPE_WALL_CAP = 30000      # 量"还能不能连上"时的泛洪上限 ✓（够不着就是够不着 ✓，但**别泛全板** ✗）
# ★ `WATCH_MM` 一开始是 **3.0** ✗ —— **实测**（像素板 ✓）：`RC.connector1` 所在那块
#   口袋的中心**刚好落在 3 mm 框外** ✗ ⇒ 一刀都没量到它 ✓（只有极少数命中 ✓）⇒ 放宽到 **8.0** ✓。
#   ★ 代价可控 ✓：这只是**先筛一遍坐标** ✓，真正的量（泛洪）在"能连上"时**早停** ✓。
ESCAPE_WALL_WATCH_MM = 8.0
# ★★ 2026-11-09 加 ✓：板件外形的**圆角半径**（mm ✓；0 = 矩形板 ✓）——
#   用于 `Grid.block_corners()` ✓。✗ 不写死 3.0 ✗（由 `gen_routes` 从板件外形 svg 读出来传进来 ✓，
#   读法见 `pcb_pads.board_corner_r` ✓ —— 与判据 ② 用**同一个值** ✓）。
BOARD_R_MM = 0.0
# ★★ 2026-11-09 加 ✓：件内**同一条 `<bus>`** 的焊盘（= 件内部已经同电位 ✓）——
#   做生成树时要把它们**并成一个节点** ✗ 不并的话：
#     · 布线器会把 `U1.connector3`（VSS）↔ `U1.connector20`（EPAD）当成**需要一条线** ✗
#       ⇒ 那一条永远布不通（EPAD 在芯片肚子底下、四周被脚围住 ✓）⇒ 自报 **11/12** ✗
#     · 而**判据**（已按 Fritzing 的 `scoreOneNet` 建模 bus ✓）说 **12/12 全通** ✓
#       ⇒ 两边口径不一致 ✗（= 仓规 §13 要消灭的“两个声音”✓，2026-11-09 实测 ✓）。
#   ⇒ 数据由 `resolve_nets()` 从 `model["parts"][i]["buses"]` 填 ✓（唯一来源 ✓）。
SAME_BUS = ()            # `(frozenset({(位号, connectorN), …}), …)` ✓
_GATE = {}            # `route_ripup` 设一次 ✓ ⇒ `_score` 里读 ✓（两处打分自动一致 ✓）


def _difficulty(net_pads, pads, items, rect=None, cell=None):
    """网的**难度** ✓ = 它各脚里**最小的那片可走区格数** ✓（越小越难 ✓）

    ✗ 上一版（用"0.55 光晕里压着几块障碍"当拥挤度 ✓）**实测不帮忙** ✗：
      像素板⇒《难先》**5/9** ✗ 而《脚数↑》**7/9** ✓（⇒ 已改成现在这版 ✓）。
    ★ 现在用**真口袋大小** ✓：直接调库自己的 `flood` ✓（✗ 不另写 BFS ✓），
      每只脚在本层洪水一遍 ✓ 取最小 ✓（本板 ~9×几×3 万格 ✓，几秒 ✓）。
    """
    if rect is None or cell is None:
        return {}
    g0 = make_grid(rect, cell, items)
    out = {}
    for n, mem in net_pads.items():
        worst = None
        for k in mem:
            q = pads.get(k)
            if not q or not q.get("box"):
                continue
            best = None
            for lay in (q.get("lays") or ()):
                if lay not in g0.g:
                    continue
                r = len(flood(g0, lay, q["c"]))
                best = r if best is None else min(best, r)
            if best is not None:
                worst = best if worst is None else min(worst, best)
        out[n] = worst if worst is not None else 0
    return out


def _net_keys(net_pads, pads, items=None, rect=None, cell=None):
    """几种**排序键** ✓（= \"先布哪张网\"的几种策略 ✓）—— 单次序不稳 ✗，多种取优 ✓

    ✗ 实测教训（2026-09-30 ✓）：**先布 GND/5V** ⇒ 中间走廊被抢光 ✗ ⇒ 小网接不上 ✗；
      **只改成\"短网先\"** ⇒ 又把 `COIL_B`/`DATA_OUT`/`5V` 挤掉 ✗（失败只是换了个位置 ✗）
      ⇒ 单贪心不够 ✓ ⇒ 多跑几个次序、比较取优 ✓（见 `route` ✓）。
    """
    def pts(n):
        return [pads[k]["c"] for k in net_pads[n] if k in pads]

    def area(n):
        p = pts(n)
        if len(p) < 2:
            return 0.0
        return ((max(q[0] for q in p) - min(q[0] for q in p))
                * (max(q[1] for q in p) - min(q[1] for q in p)))

    def span(n):
        p = pts(n)
        if len(p) < 2:
            return 0.0
        return ((max(q[0] for q in p) - min(q[0] for q in p))
                + (max(q[1] for q in p) - min(q[1] for q in p)))
    keys = [("短网先（面积↑）", lambda n: area(n)),
            ("脚数↑", lambda n: len(net_pads[n])),
            ("周长↑", lambda n: span(n)),
            ("长网先（面积↓）", lambda n: -area(n)),
            ("多脚先（脚数↓）", lambda n: -len(net_pads[n])),
            ("周长↓", lambda n: -span(n))]
    if ORDER_DIFFICULTY and items:
        _d = _difficulty(net_pads, pads, items, rect=rect, cell=cell)
        # ★ 升序 ✓（**最小的口袋先布** ✓）；开了就**排最前** ✓ —— `route()` 用
        #   `[:tries]` **截断** ✓ ⇒ 排第 7 等于**没跑** ✗（2026-10-05 踩过 ✓）。
        keys.insert(0, ("难先（口袋↑）", lambda n: _d.get(n, 0)))
    return keys


def route(items, rect, net_pads, pads, cell=CELL_MM, via_cost=K_VIA, verbose=True, tries=6,
          width_of=None, first=(), last=(), mid_keep=(), ban_via=(), copper_keep=(),
          pre=None, labels=(), seed=None):
    """⇒ **多种次序里最优的那份** ✓（先比连通网数 ✓，再比总长 ✓）

    `pre` = **已经布好、要钉住的网** ✓ `{net: d}` —— 它们既不重布 ✓、又照旧当障碍 ✓
      （2026-10-01 加 ✓，用于「留走廊」：先把某个网单独布好 ✓、后面所有网的栅格里
       它的铜就是硬障碍 ✓ ⇒ 谁都不许占它的通道 ✓）。

    ★★ 2026-09-30 加**按网分宽** ✓（用户定 ✓：「用与 JST-SH 1.0 功率匹配的 5V 和 GND 线宽 ✓，
      信号线 12 或 8 mil ✓」）——JST SH 官方额定 **1 A/触点**（AWG #28 ✓）⇒ 电源网要宽 ✓。
      · `width_of(net)` ⇒ 该网的**线宽 mm** ✓（同时决定它的净空 ✓）；缺省 ⇒ `TRACE_MM` ✓；
      · `first` ⇒ **先布的网** ✓（宽线要先占地方 ✗ —— 这就是仓规 §5b 第 ⑩ 条"留路"的"先宽后细"版 ✓）。

    ★★ 2026-10-03 加 `last` ✓（`first` 的反面 ✓）：**把某几张网排到最后布** ✓。
      为什么需要 ✗（诊断量出来的 ✓）：`GND`/`5V` **脚最多** ✓、自己又有很大的"回旋余地"✓
      （同网铜相碰合法 ✓）⇒ 让它们**先布**就会把待接的信号脚**围成小口袋** ✗ ——
      实测 `DATA_IN` 起点只剩 **39 格**（全板可走 ≈2.7 万 ✓）✗、`BR+` 终点只剩 **1321 格** ✗，
      而围住它的正是 `线:GND` / `线:5V` / `过孔:5V` ✓。
      ⇒ 反过来：**信号先走** ✓、电源/地最后收拾残局 ✓（它们最好找绕法 ✓）。
    """
    w_of = width_of or (lambda n: TRACE_MM)
    best = None
    _mark0 = len(DIAG["fails"])                 # ★ 诊断起点的水位 ✓（下面只留胜者的 ✓）
    _best_snap = []
    for name, key in _net_keys(net_pads, pads, items, rect, cell)[:tries]:
        # ★★ 2026-10-03 修 ✗：`last` **必须先判** ✓ —— ✗ 旧写法 `(0 if in first else 2 if in last …)`
        #   在一张网**同时**出现在 `first` 与 `last` 里时让 `first` 赢 ✗ ⇒ `last` **静默失效** ✗
        #   （实测撞到 ✓：`--signals-first` 忘了不再传 `first=power` ✓ ⇒ 开关成了 **no-op** ✗，
        #    而 A/B 两边数字**一模一样** ⇒ 我把“no-op”读成了“中性” ✗✗）。
        order = sorted(net_pads, key=lambda n: (
            2 if n in tuple(last) else (0 if n in tuple(first) else 1), key(n)))
        if DIAG["on"] and order not in _ORD_SHOWN:
            # ★ 把**实排**打出来 ✓ —— 验证“开关真的改了次序”不能靠“结果一样就当中性” ✗
            #   （血的教训 ✓：开关是 no-op 时 A/B 会显示“完全相同” ✗ ≡ 不是“中性” ✓）。
            #   ★ 按**不同次序**各打一次 ✓（去重 ✓）：第一个 `route()` 调用可能只布一张网 ✓
            #     （如“先钉 5V”那一趟 ✓），只看它会把真正的次序看漏 ✗。
            print("   [--why] 次序实排（《%s》）：%s"
                  % (name, " → ".join(order)))
            _ORD_SHOWN.append(order)
        _m = len(DIAG["fails"])
        res = _route_once(items, rect, net_pads, pads, cell, via_cost, order,
                          pre=pre, width_of=w_of, mid_keep=mid_keep, ban_via=ban_via,
                          copper_keep=copper_keep, labels=labels, seed=seed)
        _snap = DIAG["fails"][_m:]              # 本次次序的诊断 ✓
        n_ok = sum(1 for d in res.values() if d["ok"])
        miss = sum(int(d.get("miss", 0)) for d in res.values())
        ln = sum(math.hypot(s[1][0] - s[2][0], s[1][1] - s[2][1])
                 for d in res.values() for s in d["segs"])
        if verbose:
            print("   次序《%-14s》：连通 %d/%d ✓｜还差 %2d 条连接 ✓｜长 %6.1f mm"
                  % (name, n_ok, len(res), miss, MM(ln)))
        # ★ 同一把尺子 ✓（**先"还差几条连接" ✓ → 再连通网数 ✓ → 后总长 ✓**，同 `_score` ✓）
        if best is None or (-miss, n_ok, -ln) > (-best[1], best[0], -best[2]):
            best = (n_ok, miss, ln, res, name)
            _best_snap = list(_snap)            # ★ 记住**胜出那份**的诊断 ✓
    if verbose and best:
        print("   ⇒ 取《%s》那份 ✓（连通 %d/%d ✓｜还差 %d 条连接 ✓）"
              % (best[4], best[0], len(best[3]), best[1]))
    # ★★ 2026-10-03 只留胜者 ✓：6 种次序各报一遍 ✗ ⇒ 日志里 6 倍噪音 ✗，
    #   而且**最后那遍未必是胜者** ✗ ⇒ 会把不存在的病报给用户 ✗。
    if DIAG["on"]:
        del DIAG["fails"][_mark0:]
        DIAG["fails"].extend(_best_snap)
    return best[3]


def escape_penalty(res, rect, pads, net_pads, cell, items, width_of=None, pct=3.0):
    """⇒ **被关进小口袋的脚数** ✓（越小越好 ✓；口径与 `_work/escape_gate.py` 同 ✓）

    · 障碍 = 基础障碍 `items` ✓ ＋ **本候选自己布的线/过孔** ✓
      （当保线 ✓，逐段按**它自己的 mils** ✓ ⇒ 调库自己的 `keep_obstacles` ✓）；
    · 每张网先 `carve_pads` ✓ ⇒ 用库自己的 `flood` ✓ 逐脚泛洪 ✓（✗ 不另写 BFS ✓）；
    · 阈值 `pct`（默认 3% 的全板可走格 ✓）—— 低于它就当"被关进口袋" ✗。
    """
    w_of = width_of or (lambda n: TRACE_MM)
    keep, keep_v = [], []
    for n, d in (res or {}).items():
        for (lay, p, q) in (d.get("segs") or ()):
            keep.append((n, lay, [p, q], w_of(n) / MIL_MM))
        for p in (d.get("vias") or ()):
            keep_v.append((n, p))
    ki, _kl = keep_obstacles(keep, keep_v)
    its = list(items) + list(ki)
    bad = 0
    total = None
    for n, mem in net_pads.items():
        g = make_grid(rect, cell, its)
        carve_pads(g, pads, mem, U(w_of(n) / 2.0 + CLEAR_MM))
        if total is None:
            total = sum(sum(1 for v in row if v) for row in g.g.values())
            if not total:
                return 0
        for k in mem:
            q = pads.get(k)
            if not q:
                continue
            best = None
            for lay in (q.get("lays") or ()):
                if lay not in g.g:
                    continue
                r = len(flood(g, lay, q["c"]))
                best = r if best is None else min(best, r)
            if best is not None and best < pct * total / 100.0:
                bad += 1
    return bad


def _score(res):
    """打分 ✓ ⇒ **先比"还差几条连接" ✓ → 再比连通网数 ✓ → 最后比总长 ✓**

    ★★ 2026-10-05 定 ✓（**为什么它当第一维** ✓，实测把我说服的 ✓）：
      **"还差几条连接 = 0" ⟺ 每张网都接完了 ⟺ 9/9** ✓✓ —— 它就是**离目标多远**的真尺子 ✓；
      而"连通网数"**不是**（一张网差 1 条与差 7 条都算"没通" ✗）：
        实测同一道题两种解 ✓ —— `8/9 差 7 条` ✗ 与 `7/9 差 2 条` ✓ —— **后者离 9/9 近得多** ✓。
      ★ 它正是 **Fritzing 状态栏**那句数的东西 ✓（`mainwindow.cpp:2298` ✓：
        `%1 of %2 nets routed - %n connector(s) still to be routed` ✓ —— 数的是 **connector** ✗）；
      ⇒ 仓规 §13「**同一把尺子**」✓。
    ★ `ESCAPE_PENALTY` 开着时，中间还夹一维**「被封成小口袋的脚数」** ✓（越少越好 ✓）。
    """
    n_ok = sum(1 for d in res.values() if d["ok"])
    miss = sum(int(d.get("miss", 0)) for d in res.values())
    ln = sum(math.hypot(s[1][0] - s[2][0], s[1][1] - s[2][1])
             for d in res.values() for s in d["segs"])
    if _GATE.get("on"):
        return (-miss, n_ok, -escape_penalty(res, **_GATE["ctx"]), -ln)
    return (-miss, n_ok, -ln)


def _sgn(v):
    return 0 if abs(v) < 1e-12 else (1 if v > 0 else -1)


def _orient(a, b, c):
    """叉积 ✓（> 0 = 逆时针 ✓）"""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _on(p, q, r):
    """`r` 是否落在线段 `pq` 的框里 ✓（调用方已保证共线 ✓；含两端 ✓）"""
    return (min(p[0], q[0]) - 1e-9 <= r[0] <= max(p[0], q[0]) + 1e-9 and
            min(p[1], q[1]) - 1e-9 <= r[1] <= max(p[1], q[1]) + 1e-9)


def _seg_hit(a, b, c, d):
    """两线段**是否相交** ✓ —— 真 X 形 ✓、T 形搭上 ✓、共线重叠 ✓ **都算** ✓

    ★ 为什么三种都要算 ✗：短路**不挑姿势** ✓（2026-10-01 起，仓规 §5b 第 ⑤ 条对面包板
      也定了"X / T / 穿过"都算 ✓）—— 少算一种 ⇒ 目标函数就看不见用户看见的东西 ✗。
    """
    o1, o2 = _sgn(_orient(a, b, c)), _sgn(_orient(a, b, d))
    o3, o4 = _sgn(_orient(c, d, a)), _sgn(_orient(c, d, b))
    if o1 * o2 < 0 and o3 * o4 < 0:
        return True
    return ((o1 == 0 and _on(a, b, c)) or (o2 == 0 and _on(a, b, d)) or
            (o3 == 0 and _on(c, d, a)) or (o4 == 0 and _on(c, d, b)))


def _pt_seg_d(p, a, b):
    """点到线段的最短距离（内部单位 ✓）"""
    vx, vy = b[0] - a[0], b[1] - a[1]
    wx, wy = p[0] - a[0], p[1] - a[1]
    L2 = vx * vx + vy * vy
    t = 0.0 if L2 <= 1e-18 else max(0.0, min(1.0, (wx * vx + wy * vy) / L2))
    dx, dy = wx - t * vx, wy - t * vy
    return math.sqrt(dx * dx + dy * dy)


def _seg_dist(a, b, c, d):
    """两线段**中心线**最短距离（内部单位 ✓）；相交 ⇒ **0** ✓

    ★★ 几何公式**必须拿手算真值对一遍** ✗✓ —— 本仓栽过一次 ✓（2026-09-26：算"导线盖住
      孔的面积比"的圆弓公式平方根项符号写反 ✗ ⇒ 真值 78% 报成 15% ✗ ⇒ 那条硬规则形同虚设 ✗）。
      ⇒ 本函数的逐例真值在 `_work/check_segdist.py` ✓（8 例：X / 平行 / T / 共线重叠 /
        退化点 / 斜线 / 对角错开 ✓）。
    """
    if _seg_hit(a, b, c, d):
        return 0.0
    return min(_pt_seg_d(a, c, d), _pt_seg_d(b, c, d),
               _pt_seg_d(c, a, b), _pt_seg_d(d, a, b))


def copper_overlap(seg_a, hw_a, seg_b, hw_b):
    """两段（**同层** ✓）的铜是否重叠 ✓ —— `seg` = `(lay, p, q)` ✓、`hw` = 半宽（内部单位 ✓）

    ★ 过孔也能用 ✓：把它写成**退化段** `(lay, v, v)` ✓、半宽给铜盘半径 ✓
      （过孔本来就在**两层**上 ✓ ⇒ `lay` 传哪一层都对 ✓）。
    """
    if seg_a[0] != seg_b[0]:
        return False
    return _seg_dist(seg_a[1], seg_a[2], seg_b[1], seg_b[2]) < hw_a + hw_b - 1e-9


def copper_clashes(res, width_of=None):
    """同层、**不同网**的两段线，**铜真的叠了** ⇒ `[(网A, 网B, 段A, 段B, 叠了多少单位), …]` ✓

    ★ 判据 = 中心线最短距离 < **半宽A + 半宽B** ✓（半宽 = 本网线宽的一半 ✓）
    ★★ 为什么要有它 ✗（2026-10-01 实测 ✓）：v61 里 `BR+` 的竖段与 `DATA_OUT` 的近横段
      **真交叉** ✗（中心线距 0.000 ✓、叠 0.203 mm ✓ = 两个半宽之和 ✓）—— 而**不是** A* 放的 ✗
      （A* 的栅格把别的网挡着 ✓），是**后面的 pass**（拆线重布 / 去白钻对 / 确定性合并 ✓）
      动了几何、却只按「连通 / 线长」验收 ✗ ⇒ 谁也没看"有没有叠" ✗。
    ★ 口径**只有一份** ✓：生成器用它决定要不要修 ✓；**独立复核**另有校验器 `pcb_check` 第 ④ 条
      与 `_work/diag_pairw.py`（按线宽算真铜间隙 ✓）✗ —— 不许自证 ✓。
    """
    w_of = width_of or (lambda n: TRACE_MM)
    segs = []
    for net, d in res.items():
        for (lay, p, q) in d["segs"]:
            segs.append((net, lay, p, q, U(w_of(net) / 2.0)))
    out = []
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            na, la, pa, qa, ha = segs[i]
            nb, lb, pb, qb, hb = segs[j]
            if na == nb:
                continue
            if copper_overlap((la, pa, qa), ha, (lb, pb, qb), hb):
                out.append((na, nb, (la, pa, qa), (lb, pb, qb),
                            _seg_dist(pa, qa, pb, qb) - ha - hb))
    out.sort(key=lambda t: t[4])
    return out


def route_ripup(items, rect, net_pads, pads, cell, via_cost, tries=6, passes=4,
                blockers=8, verbose=True, width_of=None, first=(), last=(), mid_keep=(),
                ban_via=(), copper_keep=(), pre=None, labels=(), seed=None):
    """先多次序布 ✓，再对布不通的网**拆掉挡它的线**重来 ✓（rip-up & reroute ✓）

    ★ 为什么要它 ✓（实测 2026-09-30 ✓）：9 个网只连通 3 个 ✗，而线宽 8～32 mil 全一样 ✗
      ⇒ 卡住的不是宽窄 ✓，是**先布的网把走廊占光了** ✗（贪心只看已放好的线 ✗，
      看不见后面的需要 ✗ —— 正是仓规 §5b 第 ⑩ 条「留路」的同一条病 ✓）。
    ★★ 两条铁律 ✓：
      ① **只在总分变好时接受** ✓（`(连通数, -线长)` ✓）⇒ 拆完更差就**原样退回** ✓
         （不许悄悄变差 ✗）；
      ② 每轮只拆**一张**网 ✓、拆完**必须把它重布回去** ✓ —— 否则数字好看 ✗
         但板上少了几条线 ✗（自欺 ✓）。
    """
    _mark0 = len(DIAG["fails"])              # ★ 诊断水位 ✓（只留最终这份 ✓）
    best = route(items, rect, net_pads, pads, cell, via_cost, verbose=verbose, tries=tries,
                 width_of=width_of, first=first, last=last, mid_keep=mid_keep, ban_via=ban_via,
                 copper_keep=copper_keep, pre=pre, labels=labels, seed=seed)
    if ESCAPE_PENALTY:
        _GATE["on"] = True
        _GATE["ctx"] = dict(rect=rect, pads=pads, net_pads=net_pads, cell=cell,
                             items=items, width_of=width_of)
    best_s = _score(best)
    if verbose:
        print("   [拆线重布] 起点：连通 %d/%d ✓｜还差 %d 条连接 ✓｜长 %.1f mm"
              % (best_s[1], len(best), -best_s[0], -best_s[-1]))

    def near_net(net, other):
        """两张网最近的一对焊盘距离 ✓（用来猜"谁挡住了我" ✓）"""
        bestd = 1e18
        for a in net_pads[net]:
            if a not in pads:
                continue
            for b in net_pads[other]:
                if b not in pads:
                    continue
                d = math.hypot(pads[a]["c"][0] - pads[b]["c"][0],
                               pads[a]["c"][1] - pads[b]["c"][1])
                bestd = min(bestd, d)
        return bestd

    def wire_near(net, other, segs):
        """候选网的**线**离本网焊盘的最近距离 ✓（**量出来的封口者** ✓）

        ✗ 为什么要它（2026-10-05 ✓，像素板实测 ✓）：挑"拆谁"原先用 `near_net`
          —— 那是"**盘↔盘**"的猜测 ✗；而库自己的诊断把真正的封口者**点名**了 ✓：
          `线:DATA_IN` 封住 `RC` 的目标口袋 ✓、`线:COIL_A` 封住 `GND` 的 ✓
          ⇒ 封口的是**线** ✗ ⇒ 就该按"**线↔盘**"距离排序 ✓。
        """
        bestd = 1e18
        for (_lay, p, q) in (segs or ()):
            vx, vy = q[0] - p[0], q[1] - p[1]
            L2 = vx * vx + vy * vy
            for k in net_pads[net]:
                if k not in pads:
                    continue
                c = pads[k]["c"]
                if L2 <= 0:
                    d = math.hypot(c[0] - p[0], c[1] - p[1])
                else:
                    t = max(0.0, min(1.0, ((c[0] - p[0]) * vx + (c[1] - p[1]) * vy) / L2))
                    d = math.hypot(c[0] - (p[0] + t * vx), c[1] - (p[1] + t * vy))
                if d < bestd:
                    bestd = d
        return bestd

    for rnd in range(1, passes + 1):
        fails = sorted([n for n in best if not best[n]["ok"]], key=lambda n: len(net_pads[n]))
        if not fails:
            break
        gain = False
        for net in fails:
            cand = [n for n in best if n != net and best[n]["ok"] and best[n]["segs"]
                    and n not in (pre or {})]
            for blk in sorted(cand, key=(lambda n: (wire_near(net, n, best[n]["segs"]),
                                                      near_net(net, n)))
                              if RIP_BY_WIRES else (lambda n: near_net(net, n))
                              )[:blockers]:
                pre = {k: v for k, v in best.items() if k not in (net, blk)}
                _m2 = len(DIAG["fails"])
                trial = _route_once(items, rect, net_pads, pads, cell, via_cost,
                                    [net, blk], pre=pre, width_of=width_of,
                                    mid_keep=mid_keep, ban_via=ban_via,
                                    copper_keep=copper_keep, labels=labels, seed=seed)
                _s2 = DIAG["fails"][_m2:]
                s = _score(trial)
                if s > best_s:
                    best, best_s, gain = trial, s, True
                    # ★ 采纳了 ⇒ 用**它的**诊断替掉旧水位之后的一切 ✓（旧的是非最终状态 ✓）
                    if DIAG["on"]:
                        del DIAG["fails"][_mark0:]
                        DIAG["fails"].extend(_s2)
                    if verbose:
                        print("   [拆线重布] 第 %d 轮：拆《%s》⇒ 重布《%s》✓｜连通 %d/%d ✓"
                              "｜还差 %d 条连接 ✓｜长 %.1f mm"
                              % (rnd, blk, net, s[1], len(trial), -s[0], -s[-1]))
                    break
                # ✗ 否决了 ⇒ 它的诊断**丢掉** ✗（那是没被采纳的中间状态 ✓）
                if DIAG["on"]:
                    del DIAG["fails"][_m2:]
            if gain:
                break
        if not gain:
            if verbose:
                print("   [拆线重布] 第 %d 轮：没有一种拆法更优 ⇒ 停 ✓" % rnd)
            break
    return best


def _snap_ends(sg, pa, pb):
    r"""把首段的起点吸到 `pa` ✓、末段的终点吸到 `pb` ✓ —— ★★ 必须**保持横平竖直** ✗✓

    （2026-10-01 定案 ✓，实测真凶 ✓）
    ✗ 旧写法直接改端点 ✗ ⇒ 那一段变成**斜段** ✗（实测 **33 条** ✓，斜 0.025∼0.067 mm
      = **半个格** ✓）⇒ 写回器按“横平竖直”切缩宽区（`split_neck` ✓）时把它当竖线处理 ✗
      ⇒ **把端点搬走** ✗ ⇒ 报 **17 处「悬空端点」** ✗（独立复核也 8 处 ✗），
      而且逐点看都“有主” ✓ ⇒ 极难查 ✗。
    ✓ 现在：吸附偏移在**半个格**之内 ✓ ⇒ 用**两条正交小折线**接过去 ✓（拐点取
      `(吸附点.x, 原 y)` 或 `(原 x, 吸附点.y)` ✓）⇒ 全仓「线都横平竖直」的前提继续成立 ✓。
    """
    if not sg:
        return sg
    out = list(sg)
    # 首段：`(lay, a, b)` ⇒ 改成 `pa → 拐点 → b` ✓（拐点选得让**两段都正交** ✓）
    lay, a, b = out[0]
    if a != pa:
        hor = abs(a[1] - b[1]) < 1e-9
        corner = (pa[0], a[1]) if hor else (a[0], pa[1])
        out[0:1] = [(lay, pa, corner), (lay, corner, b)]
    # 末段：`(lay, a, b)` ⇒ 改成 `a → 拐点 → pb` ✓
    lay, a, b = out[-1]
    if b != pb:
        hor = abs(a[1] - b[1]) < 1e-9
        corner = (pb[0], b[1]) if hor else (b[0], pb[1])
        out[-1:] = [(lay, a, corner), (lay, corner, pb)]
    return [s for s in out if s[1] != s[2]]            # 零长段丢掉 ✓


def _route_once(items, rect, net_pads, pads, cell, via_cost, order, pre=None, width_of=None,
                mid_keep=(), ban_via=(), copper_keep=(), labels=(), seed=None):
    """按给定次序贪心布一遍 ✓ ⇒ `{net: dict(ok, segs, vias, note)}`

    `pre` = **已经布好**的 `{net: d}` ✓ —— 它们既不重布 ✓、又照旧当障碍 ✓（拆线重布用 ✓）。

    ★★ `seed` ✓（2026-10-05 加 ✓）：**已经铺好的铜箔** ✓（格式与 `pre` 同 ✓）——
      与 `pre` 只差一点 ✗：`pre` 里的网**会被跳过** ✗（当它布完了 ✓），
      而 `seed` 里的网**照样要布** ✓（那些铜是它已经**占住的地盘** ✓，比如**扇出存根** ✓）。
      ★ 它**天然**对本网不设障碍 ✓ —— "挡别人线"那一步本来就 `if net2 == net: continue` ✓
        （同网铜相碰合法 ✓）⇒ **不用另写一份逻辑** ✓。
      ★ 交付时注意 ✗：`seed` 的段**不在** `out[net]["segs"]` 里 ✗ ⇒ 调用方要把两边**并起来** ✓。

    ★★ 每**段**重建栅格 ✓：**只挡别人网**的线 ✓（同网铜相碰合法 ✓；
      把自己挡死会让多脚网再也接不上剩下的脚 ✗ —— 实测 GND 1 段之后 7 段全败 ✗）。
    ★ 每段都把自己焊盘的地盘**挖回可走** ✓（`carve_pads` ✓）—— 否则 QFN 的脚距
      0.4 mm ✗、邻脚净空就把出口堵死 ✗（逐网 0 段全败 ✗）。
    ★★ 端点**吸附到焊盘中心** ✓ —— 栅格化会舍成整格（≤0.075 mm ✗），
      而最小的焊盘只有 0.2 mm ✗ ⇒ 不舍回去可能"落在盘外" ✗。
    """
    w_of = width_of or (lambda n: TRACE_MM)   # ★ 按网分宽 ✓（没给 ⇒ 用全局那一档 ✓）
    grow = U(TRACE_MM / 2 + CLEAR_MM)         # 兜底 ✓（报不出网名时用 ✓）
    zones = neck_zones(pads)                  # ★ 缩宽区 ✓（闸门要按**局部**线宽算 ✓）
    out, traces = dict(pre or {}), {}
    # ★ 把 `pre` 里已布的铜箔**原样**收进障碍表 ✓（并集要跟正常布线时一模一样 ✓，
    #   否则"拆线重布"就是在跟一个假障碍打过 ✗）
    for net2, d in (pre or {}).items():
        g2 = U(w_of(net2) / 2 + CLEAR_MM)      # ★ 预置网按**它自己**的宽度算净空 ✓
        for lay, p, q in d["segs"]:
            traces.setdefault(net2, []).append(
                (lay, (min(p[0], q[0]), min(p[1], q[1]),
                       max(p[0], q[0]), max(p[1], q[1])), g2,
                 "线:%s" % net2))
        for p in d["vias"]:
            traces.setdefault(net2, []).append(
                ("both", (p[0], p[1], p[0], p[1]), U(0.45), "过孔:%s" % net2))
    base = make_grid(rect, cell, items, labels=labels)
    # ★★ `seed`（**扇出存根** ✓）—— 收进 `traces` ✓ 而不是 `pre` ✗：
    #   · 进了 `traces` ⇒ ①**当障碍** ✓（别的网要绕 ✓）②**本网不被跳过** ✓；
    #   · 格式与 `pre` 逐字相同 ✓ ⇒ 后面那支"挡别人线"的代码**原样**能用 ✓（一份实现 ✓）。
    for net2, tlist in (seed or {}).items():
        for lay, box, gr, lab in tlist:
            traces.setdefault(net2, []).append((lay, box, gr, lab))
    # ★★ 「留路」✓（2026-09-30 ✓）：把"中间"那圈子算出来 —— `mid_keep` 里的网
    #   （电源/地 ✓）走它们要加罚 ✓ ⇒ 中间走廊留给后面的信号线 ✓。
    keep_cells = set()
    if mid_keep:
        cx, cy = (rect[0] + rect[2]) / 2.0, (rect[1] + rect[3]) / 2.0
        i0, j0 = base.rc(cx - MID_KEEP_MM, cy - MID_KEEP_MM)
        i1, j1 = base.rc(cx + MID_KEEP_MM, cy + MID_KEEP_MM)
        for ix in range(i0, i1 + 1):
            for jy in range(j0, j1 + 1):
                x, y = base.xy(ix, jy)
                if (x - cx) ** 2 + (y - cy) ** 2 <= MID_KEEP_MM ** 2:
                    keep_cells.add((ix, jy))
    # ★ 实测记录 ✓（2026-09-30，**已回退** ✗）：这里曾加过"过孔不许落在焊盘框内"
    #   （起因：v35 的 18 个过孔里有 5 个压在焊盘上 ✓）——但实测**反而更差** ✗：
    #   过孔 18 → **28** ✗、走线 129 → **196** 条 ✗、总长 196.8 → **278.8 mm** ✗
    #   （不让它"在盘上换层" ⇒ 它绕远去换层 ✓）⇒ 已回退 ✓。
    #   要想真正降过孔，得换策略（先布长干、少换层 ✓），不是加禁令 ✗。
    # ★★ 过孔**绝对不许与元件重叠** ✓（2026-09-30 用户定，硬规矩 ✓）：
    #   把**元件本体框**（= 障碍表里带 `tag` 的那些 ✓）外扩"过孔环 + 净空" ⇒ 该范围内禁止过孔 ✓。
    #   ★ 与上次失败的"禁止压焊盘"不同 ✗：那次禁的是**焊盘框**（布线必须用的地方 ✗
    #     ⇒ 逼它绕远 ✓，过孔 18→28 ✗）；这次禁的是**元件肚子里**（本来就不许走线 ✓）
    #     ⇒ 只切掉"贴着元件边钻出来的孔" ✓，代价应该小得多 ✓（做完**量结果** ✓，变差就回退 ✗）。
    novia = set()
    for _lay, box, grow, tag in (items or ()):
        if tag is None:
            continue
        g = grow + U(VIA_CLEAR_MM)
        i0, j0 = base.rc(box[0] - g, box[1] - g)
        i1, j1 = base.rc(box[2] + g, box[3] + g)
        for ix in range(i0, i1 + 1):
            for jy in range(j0, j1 + 1):
                novia.add((ix, jy))
    # ★★ 2026-10-18 修 ✗：**EPAD / 细间距盘自己的禁落区要挖掉** ✓
    #   病（**本板量出来的** ✓，`_scratch/carrier_astar_probe2.py` ✓）：上面这段是按
    #   `items` 建的 ⇒ **盘自己的框也在 `novia` 里** ✗ ⇒ 明写着的「EPAD / 细间距盘
    #   允许盘上打孔」（见下面 `halo_own` 那段 ✓，用户 2026-10-01 定）**被它整段抵消** ✗：
    #   实测 `U1`（QFN20）的中央散热盘 `VSS` 中心那一格 `在 no_via=True` ✗ ⇒ 单网 GND
    #   **0/1** ✗（起/终点格都空 ✓、目标也空 ✓，就是不许在盘上落孔 ⇒ 无路可走 ✗）。
    #   ★ 只挖**这两类盘自己的框内** ✓（不外扩 ✗）：别的网还有 `halo`（0.55 ✓）挡着 ✓，
    #     所以"别人的孔打进我的盘"照样被拦 ✓；自己那网则由 `halo_own` 决定（这两类是空集 ✓）。
    #   ★ 真铜安全性仍由**硬闸门**兜底 ✓（`via_pad_conflicts` / `pcb_check` ⑥⑦ ✓，各自实现 ✓）。
    for _k, _q in pads.items():
        if not (_q.get("epad") or _q.get("fine")):
            continue
        _b = _q.get("box")
        if not _b:
            continue
        i0, j0 = base.rc(_b[0], _b[1])
        i1, j1 = base.rc(_b[2], _b[3])
        for ix in range(i0, i1 + 1):
            for jy in range(j0, j1 + 1):
                novia.discard((ix, jy))
    # ★★ 焊盘禁落区 ✓ —— **按网**分开算 ✓（2026-10-01 修 ✗，见 `VIA_PAD_KEEPOUT_MM` ✓）：
    #   · **别的网**的盘：禁落区 = 盘框 + 铜盘半径 + 净空 ✓（= 0.45 ✓）—— 这是**硬**的 ✓
    #     （v47 就是这里出的事 ✗：孔心离盘边 0.10 mm 也能落 ✓ ⇒ 铜盘压进别人的盘 ⇒ 短路 ✗✗）。
    #   · **本网自己**的盘：**不设**禁落区 ✓ ⇒ 允许落在本网盘里（via-in-pad ✓，QFN 常见做法 ✓、
    #     同网本就不短路 ✓）—— ★ 实测：一刀全禁（不分网）时只连通 **5/9** ✗；
    #     按网分后布线器才有地方换层 ✓（本板 0.4 mm 间距 QFN ⇒ 禁止向盘内落孔等于封死扇出 ✗）。
    #   · 取整余量只给**半格** ✓；剩下的交给**精确闸门**兜底 ✓（`via_pad_conflicts` ✓ 真几何 ✓）。
    #   ★★ 2026-10-01 用户定 ✗：**同网络的 via-in-pad 也不再放行** ✗ ——
    #     原话：「我想先实现通孔不能在元件内，并与有安全距离的规则，比如 Via10 在 J1 焊盘上打孔了」✓
    #     ⇒ `keep_own` 与 `keep` **同值** ✓（下面那行 = 规则的落点 ✓）。
    #     ✗ 旧口径（同网只留 `VIA_CLEAR_MM` = 盘半径 ⇒ 允许落在自己盘里 ✗）已被用户否掉 ✗；
    #       当时写成"via-in-pad ✓ 合法 ✓"✗，理由是 QFN 扇出方便 ✗ ⇒ 现在按用户规则走 ✓。
    #     ★ 代价要认 ✓：扇出会变难 ✓ ⇒ **布不通就报出来** ✓（不许为了好看偷偷放行 ✗）。
    keep = U(VIA_PAD_KEEPOUT_MM) + 0.5 * base.cell      # ★ 一律 0.55（= 铜盘 0.30 + 规则 0.25 ✓）
    # ★ 本网的盘⇒**同一个值** ✗（2026-10-01 第二次修 ✗）：
    #   ✗ 旧值 `U(VIA_SAFE_MM)` = 0.25 是当作「**孔心**→盘边」用的 ✗ ⇒ 实际净距 = 0.25 − 0.30 = **−0.05** ✗
    #     ⇒ 同网的盘**一定被压** ✗（实测 `#3` 压 `C2.connector0` 叠 0.300 mm ✗ 就是它 ✓）。
    #   ★ `VIA_SAFE_MM` 的语义是「**铜盘边**→盘边」✓（见它的定义 ✓）⇒ 用的时候**必须加铜盘半径** ✓。
    keep_own = keep
    # ★★ EPAD / 细间距例外 ✓（2026-10-01 用户定 ✓）：「是在 EPAD 上开通孔接 GND 吗？这个必须允许」✓
    #   这两类盘上**完全不设**禁落区 ✓（允许孔落在它里面 ✓ = via-in-pad ✓）——
    #   QFN 的中央散热盘接地就是这么接 ✓、0.4 mm 间距的脚也是靠它扇出 ✓；
    #   其余盘（接插件 / 电阻 / 电容，**含同网的** ✗）一律按规则躲 ✓。
    halo, halo_own = {}, {}
    for key, q in pads.items():
        box = q.get("box")
        if not box:
            continue
        st, st2 = set(), set()
        i0, j0 = base.rc(box[0] - keep, box[1] - keep)
        i1, j1 = base.rc(box[2] + keep, box[3] + keep)
        for ix in range(i0, i1 + 1):
            for jy in range(j0, j1 + 1):
                st.add((ix, jy))
        # ★★ 本网自己的盘也同样要躲 ✗（2026-10-01 第三次修 ✗）：
        #   ✗ `keep_own` 先前**算出来但从来没被用上** ✗ —— 组网时只 OR 了「**别的网**的 `halo`」✗
        #     ⇒ 本网的盘**完全不设防** ✗ ⇒ 实测 3 处真违规**全部是同网的盘** ✓
        #     （`#3`@`C2.connector0` 叠 0.300 ✗、`#7`@`R1.connector0` 0.353 ✗、`#10`@`LED2.connector1` 0.474 ✗
        #     —— 需要 0.550 ✓）⇒ 这就是“改了禁落区、孔却纹丝不动”的原因 ✓。
        #   ★ EPAD / 细间距盘 = **例外** ✓ ⇒ `st2` 保持**空集** ✓（不设任何禁落区 ✓）。
        if q.get("epad") or q.get("fine"):
            halo[key], halo_own[key] = st, st2
            continue
        i0, j0 = base.rc(box[0] - keep_own, box[1] - keep_own)
        i1, j1 = base.rc(box[2] + keep_own, box[3] + keep_own)
        for ix in range(i0, i1 + 1):
            for jy in range(j0, j1 + 1):
                st2.add((ix, jy))
        halo[key], halo_own[key] = st, st2
    # ★ 外部点名要禁的过孔位 ✓（`ban_via` = **点** `(x, y)` ✓，单位 = 草图单位 ✓）——
    #   用于"成对过孔回收" ✓：把"下去一小段又上来"的那两个孔位禁掉再布一遍 ✓。
    for (bx, by) in ban_via or ():
        novia.add(base.rc(bx, by))
    # ★★ 元件**画出来的铜**（`copper_keep` ✓ 矩形表 ✓，含 NFC 线圈那几百条螺旋 ✓）——
    #   2026-10-01 用户定 ✗：「通孔不能在元件内，并与有安全距离」✓
    #   （校验器那边是第 ⑦ 条 ✓，**各自实现** ✓ 不许共用一份 ✗）。
    #   ✗ 旧版只按"带 `tag` 的障碍框"禁 ✓ ⇒ 线圈这类"画出来的铜"完全没管 ✗
    #     ⇒ 实测 v49 有 **7 个孔**贴着/压着线圈的铜 ✗（如 `Via15` 距 −0.006 mm ✗）。
    for box in copper_keep or ():
        g = U(VIA_CLEAR_MM + VIA_SAFE_MM)          # 铜盘半径 + 安全间隔 ✓
        i0, j0 = base.rc(box[0] - g, box[1] - g)
        i1, j1 = base.rc(box[2] + g, box[3] + g)
        for ix in range(i0, i1 + 1):
            for jy in range(j0, j1 + 1):
                novia.add((ix, jy))
    # ★★ 「只保护**还没布完的网**的脚口」✓（见 `ESCAPE_PROTECT` ✓）：
    #   起点 = **所有网** − **已经布好的**（`pre` ✓）✓；每布完一张网就**移出** ✓。
    #   ✗ `pre is None` 时也给同一份集合 ✓（`route()` 单趟也走这条路 ✓）。
    #   ★ `ESCAPE_WALL`（切脚口检查 ✓）也要这份表 ✓ ⇒ 两个开关**共用**同一份 ✓（口径一致 ✓）。
    pend = None
    if (ESCAPE_PROTECT and ESCAPE_COST_MM) or ESCAPE_WALL:
        pend = set(net_pads) - set(pre or {})
    # ★ 按网的过孔禁落区 ✓（`trapped_pins` 要按**别人的口径**量别人的脚 ✓，见该函数头注 ✓）
    _nv_cache = {}

    def novia_for(n2):
        st = _nv_cache.get(n2)
        if st is None:
            mk = set(net_pads.get(n2) or ())
            st = set(novia)
            for k2, s2 in halo.items():
                st |= (halo_own[k2] if k2 in mk else s2)
            _nv_cache[n2] = st
        return st

    for net in order:
        if net in (pre or {}):
            continue
        mem = [(t, c) for t, c in net_pads[net] if (t, c) in pads]
        # ★★ 同 `<bus>` 的脚并成一个节点 ✓（2026-11-09 加 ✓，见 `SAME_BUS` / `contract_same_bus` ✓）
        mem, _folded = contract_same_bus(mem)
        if _folded:
            print("   [同 bus] 网 %s：%d 只件内同电位脚并成一个节点 ✓（不需要走线 ✓）"
                  % (net, _folded))
        miss = ["%s.%s" % (t, c) for t, c in net_pads[net] if (t, c) not in pads]
        if len(mem) < 2:
            out[net] = dict(ok=len(mem) == 1, segs=[], vias=[], miss=0,
                            note="单脚网 ✓" if mem else "无脚 ✗")
            continue
        # ★★ 每张网的**主层** ✓（2026-09-30 用户要求"图要能看懂能改" ✓）：
        #   "脚多在哪层就选哪层" ✓（平手取 copper0 ✓）⇒ A* 会尽量待在主层 ✓、
        #   只在必要时跨层 ✓ ⇒ 过孔自然变少 ✓。
        cntl = {}
        for (t, c) in mem:
            for l in pads[(t, c)]["lays"]:
                cntl[l] = cntl.get(l, 0) + 1
        pref = "copper1" if cntl.get("copper1", 0) > cntl.get("copper0", 0) else "copper0"
        other = "copper1" if pref == "copper0" else "copper0"
        linked, todo = [mem[0]], list(mem[1:])
        segs, vias, fails = [], [], 0
        why = []                                   # ★ 失败原因（首例足够 ✓）—— 2026-10-01 补 ✗
        #   ✗ 起因：`5V` 报"有 4 段没连上 ✗" ✓ 但**哪一段、为什么**全无 ✗ ⇒
        #     只能靠 `--why` 的 DIAG ✓，而 DIAG 只存**最后一次** `_route_once` ✗ ⇒
        #     真正失败的那次已经在拆线重布里被覆盖掉了 ✗ ⇒ 看不见 ✓。
        # ★★ 这张网的**禁落孔集合** ✓ = 元件体禁落区 ✓ ∪ **所有焊盘**的禁落区 ✓：
        #   · 别的网 ⇒ 用 `halo` ✓（⚠ 0.55 ✓）；
        #   · **本网自己** ⇒ 用 `halo_own` ✓（同样是 0.55 ✓，**除了** EPAD/细间距 ⇒ 空集 ✓）。
        #   ✗ 2026-10-01 第三次修 ✓：原来本网只写“不设禁落区”✗ ⇒ 3 处真违规全是本网盘被压 ✓。
        mykeys = set(mem)
        # ★★ 2026-12-28 加 ✓：**本网的全部脚**（含同 `<bus>` 被 `contract_same_bus` 折掉的 ✓）——
        #   下面「挖完自己的盘再把别人的盘挡回去」那段要跳过它们 ✗。
        #   病（节点板 v201 实测 ✓）：`CH32V006F8U7` 的 `EPAD` 与它 9 根热过孔同一条 `<bus>` ✓
        #   ⇒ `mem` 只剩 `EPAD` 一只 ✓ ⇒ 9 只热过孔被当成"别人的盘"重新挡住 ✓
        #   ⇒ 正中间那只过孔（`EPAD_VIA5`，就在 `EPAD` 盘心）把**起点格**堵死 ✗（起点格空 ✗）。
        #   ✓ 它们本来就是同一块铜（网表里都列着 ✓、`obstacles()` 里也按本网豁免 ✓）⇒ 不重挡 ✓。
        _own_raw = set(net_pads.get(net) or ())
        no_via = set(novia)
        for k2, st2 in halo.items():
            no_via |= (halo_own[k2] if k2 in mykeys else st2)
        # ★★ 这张网**自己的**净空 ✓（按网分宽 ✓）—— 宽网要多占地方 ✓、细网不必陪跑 ✗。
        grow = U(w_of(net) / 2 + CLEAR_MM)
        # ★★ 细间距区：只按**缩宽后**的净空挖盘 ✓（否则粗线能借“挖盘”穿过别人盘 ✗，
        #   见 `carve_pads` 的注释 ✓ —— 实测就是 `GND`↔`PA2` 短路的机制 ✓）
        neck_grow = U(min(w_of(net), NECK_W_MM) / 2 + CLEAR_MM)
        # ★★ 「量**别人的脚**」要用的那套口径 ✓（2026-10-05 ✓，见 `trapped_pins` 头注 ✓）：
        #   ✗ 不能拿 `grid` 直接量 ✗（它是"**正在布这张网**"的视角 ✓）——
        #     ① `grid` **故意不挡自己已布的线** ✗（否则多脚网接不上后面的脚 ✓）
        #       ⇒ 这张网前几段的铜**不存在** ✗ ⇒ 累积出来的封口量不出来 ✗；
        #     ② `carve_pads` 只为**本网**挖出口 ✗ ⇒ 别人那只脚**自己口都没挖开** ✗
        #       ⇒ 泛洪只有几十格 ✓ ⇒ 一律判成"本来就小" ✗（**实测**：命中 0 次 ✓）。
        #   ✓ 所以：挡上**所有**线（含本网已布的 ✓）＋ 挖开**它自己**的盘 ✓。
        _seg = [None, None]        # ★ 本段"试放"的候选 ✓（判官量"放上之后"时读它 ✓）

        def grid_for(n2, after=False):
            o = grid.clone()
            for _lay5, _box5, _gr5, _lb5 in (traces.get(net) or ()):
                _g5 = max(_gr5, _gr5 - U(CLEAR_MM) + U(max(CLEAR_MM, PITCH_MIN_MM)))
                for _l6 in (LAYERS if _lay5 == "both" else (_lay5,)):
                    o.block_box(_l6, _box5, _g5, owner="线:%s" % net)
            if after and _seg[0]:
                for _lay6, _p6, _q6 in _seg[0]:
                    o.block_box(_lay6, (min(_p6[0], _q6[0]), min(_p6[1], _q6[1]),
                                        max(_p6[0], _q6[0]), max(_p6[1], _q6[1])),
                                grow, owner="试:线")
                for _p6 in (_seg[1] or ()):
                    for _l7 in LAYERS:
                        o.block_box(_l7, (_p6[0], _p6[1], _p6[0], _p6[1]),
                                    U(0.45), owner="试:孔")
            carve_pads(o, pads, net_pads.get(n2) or (),
                       U(w_of(n2) / 2 + CLEAR_MM),
                       U(min(w_of(n2), NECK_W_MM) / 2 + CLEAR_MM))
            return o

        while todo:
            best = None
            for a in linked:
                for b in todo:
                    d = math.hypot(pads[a]["c"][0] - pads[b]["c"][0],
                                   pads[a]["c"][1] - pads[b]["c"][1])
                    if best is None or d < best[0]:
                        best = (d, a, b)
            _d, a, b = best
            # ★★ 每段重建栅格：**只挡别人网**的线 ✓ —— 同网铜相碰是合法的 ✓，
            #    而"把自己挡死"会让多脚网再也接不上剩下的脚 ✗（实测：GND 1 段之后 7 段全败 ✗）。
            grid = base.clone()
            # ★★ 按**自己的线宽**多留余量 ✓（2026-10-01 用户定 ✓，实测根因 ✓）：
            #   ✗ 障碍表（焊盘 / 件铜 / 安装孔 / 板边 ✓）的净空是按**信号档**（`TRACE_MM` = 12 mil
            #     ⇒ 半宽 0.152 ✓）算的 ✗ ⇒ **粗电源线**（24 mil ⇒ 半宽 **0.305** ✓）照那样走 ⇒
            #     铜**外溢 0.153 mm** ✗ ⇒ 独立复核报「④ 同层交叉 4 处」✗ + 「⑤ 粘上了别的脚」✗
            #     （`DATA_IN` / `GND` 粘一堆 ✓）。和「`VSS` 差 0.005 mm」是同一类算术问题 ✓。
            #   ✓ 现在：把障碍**再挡一圈** = `(自己的半宽 − 信号半宽)` ✓ —— 物理上就是
            #     “宽线离障碍更远” ✓。
            #   ★ **跳掉紧间隙盘** ✗（`grow` 已经是缩宽档的那些 ✓）：那些地方线会缩到 10 mil ✓
            #     ⇒ 不能再按粗线挡 ✗（否则一格可走的都没有 ⇒ 实测掉到 **0/9** ✗，前车之鉴 ✓）。
            extra = U(max(0.0, w_of(net) / 2.0 - TRACE_MM / 2.0))
            if extra > 1e-9:
                neck_g = U(NECK_W_MM / 2 + CLEAR_MM)
                for _i2, (lay, box, grow0, _tag) in enumerate(items):
                    if abs(grow0 - neck_g) < 1e-9:
                        continue
                    lab2 = labels[_i2] if labels else None
                    for l2 in (LAYERS if lay == "both" else (lay,)):
                        grid.block_box(l2, box, grow0 + extra, owner=lab2)
                grid.block_frame(U(EDGE_MM) + U(w_of(net) / 2 + CLEAR_MM), owner="板边")
            for net2, tlist in traces.items():
                if net2 == net:
                    continue
                for lay, box, gr, lab2 in tlist:
                    # ★★ 线↔线**中心距下限** ✓（`PITCH_MIN_MM` ✓）—— 老的"平值下限"语义保留 ✓：
                    #   正常时由下面的按宽度公式兜住 ✓；量化不够时才用平值抬 ✓
                    #   （详见 `PITCH_MIN_MM` 的注释：0.15 栅格把 0.4032 量化成 0.30 ✗）。
                    # ★★ 2026-10-08 **改口径** ✗✓（**量出来的** ✓）：两线中心距要求 =
                    #   **半宽(自己) + 半宽(对方) + 净空 + 栅格余量** ✓ ——
                    #   ✗ 旧式只写"对方的半宽 + 净空"（`gr` ✓）＋一个**平值下限**（`PITCH_MIN_MM`）✗
                    #     ⇒ **自己**那一半**根本没进公式** ✗ ⇒ 布**粗线**时按细线的间距放 ✗
                    #     ⇒ 实测 `--mil-power=24` 出现 **21 对** `5V`×`GND` **叠 0.010 mm** ✗
                    #       （= 中心距 0.60 < 两个半宽之和 0.61 ✓ 铜边真的碰上 ✓）；
                    #       同一个公式在 8 mil 下只差 0.048 mm ✓ ⇒ 一直没被发现 ✗。
                    #   ★ 栅格余量 ✗（为什么必须有 ✓）：`Grid.rc` 是 `int(round(...))` ✓
                    #     ⇒ 被挡的格是"格心落进外扩框"的那些 ✓ ⇒ 最坏**少挡半格** ✗
                    #     ⇒ 公式上先加 `CELL_MM/2` ✓，量化后真实净距才**不会低于** `CLEAR_MM` ✓
                    #     （实测 8 mil ＋ 本口径 ⇒ 中心距 3 格 = 0.45 ✓ 净距 **0.247 mm** ✓
                    #      ≥ 嘉立创下限 0.127 ✓，与手调 `--pitch=0.45` 等价 ✓）。
                    # ★★ 2026-10-03 改成**按各自铜半径**算 ✓（原先是**同一平值** ✗）：
                    #   障碍半径 `gr = 本件半径 + CLEAR_MM` ✓（走线 = 半宽 ✓、过孔 = 盘半径 ✓）
                    #   ⇒ 想让**任意两件**的铜边净距 ≥ `C` ✓，就需要 `半径 + C` ✓ ——
                    #   ✗ 平值（如 0.50）对**过孔**（半径 0.30 ✓）只给 0.20 ⇒ 两孔
                    #     中心 ≥0.50 ⇒ 铜边净距 **−0.10** ✗ = 重叠 ✗（旧口径的真病根 ✓）；
                    #   ✓ 现在：`gr' = 半宽(自己) + gr + 栅格余量` ✓
                    #     ⇒ 8 mil 两条：0.1016+0.1016+0.15+0.075 ⇒ 量化 **0.45** ⇒ 净距 0.247 ✓；
                    #       24 mil 两条：0.305+0.305+0.15+0.075 ⇒ 量化 **0.90** ⇒ 净距 0.290 ✓；
                    #       24 mil 线 ↔ 过孔（盘半径 0.30 ✓）：0.305+0.45+0.075 ⇒ 0.825 ⇒ 净距 **0.225** ✓。
                    g2 = gr + U(w_of(net) / 2.0) + U(CELL_MM / 2.0)
                    if PITCH_MIN_MM > 0:
                        g2 = max(g2, U(PITCH_MIN_MM))
                    for l2 in (LAYERS if lay == "both" else (lay,)):
                        grid.block_box(l2, box, g2, owner=lab2)
            carve_pads(grid, pads, _own_raw, grow, neck_grow)
            # ★★ 挖完自己的盘之后，把**别人的盘框本身**重新挡住 ✗✓（2026-10-01 ✓）
            #   为什么需要 ✗（实测 ✓）：`carve_pads` 为让线进自己的盘会挖 0.277 mm ✓，
            #   而 QFN 脚距只有 0.400 mm ✓ ⇒ 挖开区**盖住隔壁盘框的一角** ✗
            #   ⇒ 栅格以为能走 ✓ ⇒ 实测 `网 GND（EPAD→VSS）` 的线在 y=16.922 横穿 `PA2` 的盘框 ✗
            #     （`_work/repro_clash.py` 量过 ✓：与 PA2 的框 x 交 **+0.377 mm**、y 交 **+0.177 mm** ✓
            #      ⇒ **真压盘** ✗，不是误判 ✓）⇒ 直接短路 ✗。
            #   ★ 只挡**盘框本身**（`grow=0` ✓、不加肥 ✓）：线仍可从盘**外侧的净空**里绕 ✓
            #     ⇒ 不会把细间距件的出口堵死 ✓（对比：按净空挡会 ⇒ 实测 0/9 ✗）。
            for k2, q2 in pads.items():
                if k2 in mykeys or k2 in _own_raw:
                    continue
                bb = q2.get("box")
                if not bb:
                    continue
                # ★★ 只挡**盘框本身**（`grow=0` ✓）—— 试过「按净空挡」✗、**更差** ✗：
                #   2026-10-01 实测 ✓：按 `半宽 + 净空` 挡（紧间隙盘按缩宽后的半宽 ✓ 也不行 ✗）
                #     ⇒ 连通 **3/9 → 0/9** ✗、问题 6 → **10 处** ✗，还多出一处 GND↔RC 短路 ✗。
                #   ⇒ 维持 `grow=0` ✓（用户 2026-10-01 选定的“零短路”配置 ✓）；
                #     要再往前走，得从**摆位/拓扑**下手 ✓（≠ 调这个系数 ✗）。
                for l2 in q2["lays"]:
                    grid.block_box(l2, bb, U(REBLOCK_OTHERS_MM),
                                   owner="盘:%s.%s" % (k2[0], k2[1]))
            # ★★ 2026-10-03 ✓：细间距/裸露焊盘**允许盘上打孔** ✗（QFN 扇出标准做法 ✓）
            #   默认关 ✗（`VIA_AT_PAD` ✓）；开时只对 `fine`/`epad` 盘放行 ✓（其它盘照旧 ✗）。
            via_s = VIA_AT_PAD and (pads[a].get("fine") or pads[a].get("epad"))
            via_e = VIA_AT_PAD and (pads[b].get("fine") or pads[b].get("epad"))
            # ★★ 「**不许切断别人的脚口**」✓（`ESCAPE_WALL` ✓，见它的定义 ✓）——
            #   ★ 它现在是个**判官** ✓（**只报不改** ✓）：每段选好之后**量一遍** ✓ ——
            #   这段线有没有把某只**还没布完**的脚**从"能连上"变成"连不上"** ✗（= Fritzing 语义 ✓）。
            #   ✗ 为什么不做"改道" ✗（**实测** ✓，像素板 ✓）：试过 **两种** ──
            #     ① **禁掉这条走廊再搜** ✗：命中 **100%** 落进"**搜不到别的路**" ✓ ⇒
            #        因为被切的那一段往往是**必须连**的那条 ✓ ⇒ 禁了就没路 ✓ ⇒ 只能退回 ✓；
            #     ② **把"未布完的脚从它自己出发的前 2000 格"整片加价** ✗（"留路"的实测版 ✓）：
            #        连通**没涨** ✗（还是 7/9 ✓），而**质量塌了** ✗ —— 线长 **271.7 → 473.0 mm** ✗、
            #        过孔 **11 → 47** ✗（价把线逼得到处绕 ✓）。
            #   ⇒ 按仓规 §0 第 3 条（要靠叠补偿才成立 = 方向错了 ✓）**停手回退** ✗✓；
            #     但**判官留着** ✓ —— 它能**精确点名**"哪一段切了哪只脚" ✓（实测 ✓：
            #     `GND` 的某段 ⇒ `RC.connector1 通→断` ✓），这正是**下一步该改哪里**的入口 ✓。
            #   ★ 判官**不改结果** ✗ ⇒ 报出来的东西和"没开这个开关"**必须逐字节一样** ✓（可自检 ✓）。
            path = None
            for la in pads[a]["lays"]:
                # ★ 本网**已用几颗过孔** ⇒ 下一颗贵多少 ✓（递增 ✓，见 `VIA_ESCALATE` ✓）
                vc = via_cost * (1.0 + VIA_ESCALATE * len(vias))
                path = astar(grid, la, pads[a]["c"],
                             [(lb, pads[b]["c"]) for lb in pads[b]["lays"]], vc,
                             avoid=keep_cells if net in tuple(mid_keep) else None,
                             avoid_w=MID_KEEP_W, no_via=no_via,
                             avoid2=escape_shadow(grid, pads, net_pads, net,
                                                  protect=pend if ESCAPE_PROTECT else None),
                             avoid2_w=U(ESCAPE_COST_MM),
                             turn=TURN_COST, pen_layer=other, pen=LAYER_PEN,
                             via_at_start=via_s, via_at_end=via_e)
                if path:
                    break
            if path and ESCAPE_WALL and pend:
                _sg3, _vs3 = path_to_segments(path, grid)
                if _sg3:
                    _seg[0], _seg[1] = _sg3, _vs3
                    # ★ 只查**离这条线够近**的脚 ✓（性能 ✓；远处的脚不会被这一段切 ✓）
                    _wx = [grid.xy(i, j) for _l, (i, j) in path]
                    _wm = U(ESCAPE_WALL_WATCH_MM)
                    _watch = (min(p[0] for p in _wx) - _wm, min(p[1] for p in _wx) - _wm,
                              max(p[0] for p in _wx) + _wm, max(p[1] for p in _wx) + _wm)
                    _bad = trapped_pins(grid_for, pend, net, net_pads, pads, novia_for,
                                        watch=_watch, cap=ESCAPE_WALL_CAP)
                    if _bad:
                        # ★★ 名字要**分清两件事** ✗（2026-10-05 ✓）：`n2` = **网名** ✓、
                        #   `k2` = **焊盘的 key** = `(位号, connectorN)` ✓ ⇒ 写成
                        #   `U1.connector1（网 RC）` ✓。
                        #   ✗ 我第一版印成 `RC.connector1` ✗ —— 把**网名**当成**位号** ✗
                        #     （读起来还像个合理名字 ✓ ⇒ 正是仓规 §13 说的"两个声音" ✗）。
                        print("   ⚠ [判官] 网 %s 的这一段（%s.%s → %s.%s）把**还没布完**的脚"
                              "切断了 ✗：%s"
                              % (net, a[0], a[1], b[0], b[1],
                                 "、".join("%s.%s（网 %s）" % (k2[0], k2[1], n2)
                                           for n2, k2, _b, _a in _bad[:4])))
            if not path:
                # ★★ 兜底 ✓（2026-10-01 ✓）：A* 没搜到 ⇒ 用**不带任何代价**的 BFS 再来一次 ✓
                #   出处（实测 ✓）：`5V` 四个目标 `flood` 说可达 ✓、起点格也空 ✓，
                #     而 `astar` 一条都没搜出来 ✗（也没撞上限 ✓）—— 带代价/加罚的搜索会这样 ✓。
                #   ✗ 不许把它当"无解"咽下去 ✗（那就是静默失败 ✓）⇒ 能兜就兜、兜了要**报** ✓。
                #   ★ BFS 的邻居规则与 `flood` **同一份** ✓ ⇒ `flood` 说可达它就一定找得出 ✓。
                for la in pads[a]["lays"]:
                    path = bfs_path(grid, la, pads[a]["c"],
                                    [(lb, pads[b]["c"]) for lb in pads[b]["lays"]],
                                    no_via, via_at_start=via_s, via_at_end=via_e)
                    if path:
                        if len(BFS_USED) < 3:
                            print("   ⚠ A* 没搜到路 ⇒ **BFS 兜底** ✓：网 %s 的 %s.%s→%s.%s ✓"
                                  % (net, a[0], a[1], b[0], b[1]))
                        BFS_USED.append((net, a, b))
                        break
            if not path:
                fails += 1
                hit = False
                for la in pads[a]["lays"]:
                    reach = flood(grid, la, pads[a]["c"], no_via,
                                  via_at_start=via_s, via_at_end=via_e)
                    hit = hit or any((lb, grid.rc(*pads[b]["c"])) in reach
                                     for lb in pads[b]["lays"])
                if len(why) < 3:
                    _s_free = [la for la in pads[a]["lays"]
                               if grid.free(la, *grid.rc(*pads[a]["c"]))]
                    why.append("%s.%s→%s.%s 不可达/可达=%s 起点格%s"
                               % (a[0], a[1], b[0], b[1], hit,
                                  "空 ✓" if len(_s_free) == len(pads[a]["lays"])
                                  else "**被占** ✗（%s）" % (pads[a]["lays"],)))
                if DIAG["on"]:
                    _nfree = grid_free(grid)                    # 全板可走格数 ✓（用来判数量级 ✓）
                    for la in pads[a]["lays"]:
                        reach = flood(grid, la, pads[a]["c"], no_via,
                                      via_at_start=via_s, via_at_end=via_e)
                        hit = [lb for lb in pads[b]["lays"]
                               if (lb, grid.rc(*pads[b]["c"])) in reach]
                        DIAG["fails"].append(
                            "网 %s：%s.%s → %s.%s｜起点层 %s ⇒ 可达 %d 格 ✓"
                            "（全板可走 %d 格 ✓）｜目标%s"
                            % (net, a[0], a[1], b[0], b[1], la, len(reach), _nfree,
                               ("**可达** ⇒ A* 的问题（上限/代价）✗" if hit
                                else "**不可达** ⇒ 障碍模型堵死了 ✗")))
                        # ★★ 谁堵的 ✓（2026-10-03 ✓）：起点/终点**逐格**报出处 ✓
                        DIAG["fails"].append(
                            "     · 起点格（%s）%s" % (la, _why_report(grid, la, pads[a]["c"], no_via)))
                        for lb in pads[b]["lays"]:
                            DIAG["fails"].append(
                                "     · 终点格（%s）%s"
                                % (lb, _why_report(grid, lb, pads[b]["c"], no_via)))
                        # ★★ 围住它的是谁 ✓（2026-10-03 ✓）：可达区**边界**上的出处统计 ✓
                        _bd = boundary_report(grid, reach)
                        if _bd:
                            DIAG["fails"].append(
                                "     · 可达区边界（%s）挡住它的：%s"
                                % (la, "｜".join("%s×%d 格" % (t2, n2) for t2, n2 in _bd)))
                        # ★ 口袋**在哪儿、多大** ✓ —— 分清"QFN 环内"与"环外被挡" ✓（两者改法不同 ✓）
                        _bb2 = reach_bbox(grid, reach)
                        if _bb2:
                            DIAG["fails"].append(
                                "     · 可达区范围：x %.3f…%.3f（宽 %.3f mm）｜"
                                "y %.3f…%.3f（高 %.3f mm）"
                                % (_bb2[0], _bb2[2], _bb2[2] - _bb2[0],
                                   _bb2[1], _bb2[3], _bb2[3] - _bb2[1]))
                        # ★ 目标那侧自己有多大 ✓ ⇒ 一眼看出"是两个区域被隔开 ✗"
                        #   还是"某一侧被单独封死 ✗" ✓
                        _rb = [(lb, flood(grid, lb, pads[b]["c"], no_via,
                                           via_at_start=via_e, via_at_end=via_s))
                               for lb in pads[b]["lays"]]
                        DIAG["fails"].append(
                            "     · 从**目标**泛洪 ⇒ 可达 %s 格 ✓"
                            % "/".join("%d" % len(x) for _l2, x in _rb))
                        # ★★ 判决 ✓（**算出来**的 ✗ —— 不许写死一句话 ✗）：
                        #   两侧格数一比，就知道"堵在哪一头" ✓（实测两种病都出现过 ✓）。
                        _big = 0.3 * _nfree
                        _s_n = len(reach)
                        _t_n = max([len(x) for _l2, x in _rb] or [0])
                        if _s_n < _big <= _t_n:
                            _verdict = "**起点侧被封成小口袋** ✗ ⇒ 堵在起点扇出（`U1` 那种细间距）✓"
                        elif _t_n < _big <= _s_n:
                            _verdict = "**终点侧被封成小口袋** ✗ ⇒ 堵在目标那一片 ✓"
                        elif _s_n < _big and _t_n < _big:
                            _verdict = "**两侧都小** ✗ ⇒ 板中间被切断了 ✓"
                        else:
                            _verdict = "**两侧都大却互不相交** ✗ ⇒ 被隔成两块 ✓"
                        DIAG["fails"].append("     · 判决：%s" % _verdict)
                        for _l2, _r2 in _rb:
                            _bd2 = boundary_report(grid, _r2)
                            if _bd2:
                                DIAG["fails"].append(
                                    "     · **终点**可达区边界（%s）挡住它的：%s"
                                    % (_l2, "｜".join("%s×%d 格" % (t3, n3)
                                                      for t3, n3 in _bd2)))
                todo.remove(b)
                continue
            sg, vs = path_to_segments(path, grid)
            # ★★ 吸附前先验**层** ✗（2026-09-30 补 ✓，就是那三处悬空端点的病因 ✓）：
            #   ✗ 旧版无条件把段的两端吸到焊盘中心 ✗ ⇒ 段在 copper1、盘在 copper0 时，
            #     端点**正好落在盘心**✗ ⇒ 写回器以为接上了（其实是错的 ✗），或报一个
            #     "差 0.000 mm 却接不上"的怪悬空 ✗（两种都是自欺 ✓）。
            #   ⇒ 现在：层对不上就**记失败** ✓（宁可不通、不许假装通 ✓）。
            if sg and (sg[0][0] not in pads[a]["lays"] or sg[-1][0] not in pads[b]["lays"]):
                fails += 1
                if len(why) < 3:
                    why.append("%s.%s→%s.%s 层对不上（段 %s→%s ✓）"
                               % (a[0], a[1], b[0], b[1], sg[0][0], sg[-1][0]))
                # ★★ 2026-10-01 补 ✗：这一支以前**静默**记失败 ✗ ⇒ `--why` 看不见它 ✓
                #   （实测：`5V` 5 个脚、0 段 ✓，而 `为什么布不通` 那一节是**空的** ✗
                #    ⇒ 我就没法从日志判断"是堵死了 ✗ 还是层对不上 ✗" ✓ ⇒ 补上 ✓。）
                if DIAG["on"]:
                    DIAG["fails"].append(
                        "网 %s：%s.%s → %s.%s｜**层对不上** ✗（A* 出来的段在 "
                        "%s → %s ✓，而起点盘层 = %s ✓、目标盘层 = %s ✓）"
                        % (net, a[0], a[1], b[0], b[1], sg[0][0], sg[-1][0],
                           pads[a]["lays"], pads[b]["lays"]))
                todo.remove(b)
                continue
            if sg:
                # ★★ 吸附到两个盘心 ✓ —— 用 `_snap_ends` ✓（**保持横平竖直** ✗✓，2026-10-01 ✓）
                sg = _snap_ends(sg, pads[a]["c"], pads[b]["c"])
                # ★★★ 闸门 ✓：线身/折线段**不许压「别的网」的盘框** ✗（2026-10-01 装回 ✓）
                #   ★ 曾撤过一次、现装回 ✓ —— 撤的理由是“误判太多”✗，而 `_work/repro_clash.py`
                #     复现下来 **闸门是对的** ✓：真正压盘的是 `y=16.922` 那根 ✓
                #     （与 `PA2` 的框 x 交 **+0.377 mm** ✓、y 交 **+0.177 mm** ✓ —— 就是那条短路 ✓）；
                #     当时是我把“哪根线”记混了 ✗（mm 与内部单位混着看 ✓）。
                #   ★ 配套：栅格已把**别人的盘框**挡住（上面那段 ✓）⇒ 正常路线不该命中 ✓；
                #     命中即“这段真会压盘”✗ ⇒ 记失败、换走法 ✗。
                _half = grow - U(CLEAR_MM)                 # = 本网线宽的一半 ✓
                _half_neck = U(NECK_W_MM / 2)              # = 缩宽区内那一半 ✓（10 mil ✓）
                _clash = None
                for (lay2, p2, q2) in sg:
                    _mx, _my = (p2[0] + q2[0]) / 2.0, (p2[1] + q2[1]) / 2.0
                    hw = _half_neck if in_neck(_mx, _my, zones) else _half
                    bx = (min(p2[0], q2[0]) - hw, min(p2[1], q2[1]) - hw,
                          max(p2[0], q2[0]) + hw, max(p2[1], q2[1]) + hw)
                    for k2, q in pads.items():
                        # ★★ 2026-12-28：同 `<bus>` 被 `contract_same_bus` 折掉的**本网脚**（`_own_raw`）
                        #   也要跳过 —— 否则 `GND` 的 `U1.VSS→EPAD` 一进 EPAD 就撞上同网的
                        #   `EPAD_VIA` 盘框被判「压盘」（节点板 v201 实测 ✓，9 根热过孔全在同一条 bus 上）。
                        #   同网 ⇒ 不是短路；它们本来就是一块铜。
                        if k2 in mykeys or k2 in _own_raw:
                            continue
                        # ★★ 2026-10-01 修 ✗：**盘不在这一层就不算压** ✓！
                        #   ✗ 旧版不看层 ✗ ⇒ 一条 **copper1** 的段会被判成"压了 **copper0** 的盘" ✗。
                        #   证据（实测 ✓）：`5V` **单独**布时（没有任何别的线 ✗）只差最后一段
                        #     `U1.connector5→LED2.connector3` ✓，报的却是
                        #     「压盘 `U1.connector10`（**段 copper1**）」✗ —— 而 `U1` 是**背面件**
                        #     ⇒ 它所有脚都在 **copper0** ✓ ⇒ 两层不相干 ✓ ⇒ **是误判** ✓✓
                        #     （`_work/probe_5v_alone.py` 量出来的 ✓）。
                        #   ★ 闸门本身**该留** ✓（同层真压盘 ⇒ 短路 ✓，见 `_work/repro_clash.py` ✓）。
                        if lay2 not in q["lays"]:
                            continue
                        bb = q.get("box")
                        if not bb:
                            continue
                        if bx[0] <= bb[2] and bb[0] <= bx[2] and \
                                bx[1] <= bb[3] and bb[1] <= bx[3]:
                            _clash = (lay2, p2, q2, k2)
                            break
                    if _clash:
                        break
                if _clash and DIAG["on"]:
                    # ✗ 别用 `MM(...)` ✗ —— 那是 `gen_routes` 的函数 ✓，本模块没有 ⇒ 会 NameError 崩掉 ✓
                    #   （实测踩过 ✓）；本模块用 `U()` 作 mm↔单位 的换算 ✓ ⇒ 反算 = `值 / U(1.0)` ✓。
                    DIAG["fails"].append(
                        "net %s: %s.%s -> %s.%s | CLASH pad %s.%s | line (%.3f,%.3f)-(%.3f,%.3f)"
                        % (net, a[0], a[1], b[0], b[1], _clash[3][0], _clash[3][1],
                           _clash[1][0] / U(1.0), _clash[1][1] / U(1.0),
                           _clash[2][0] / U(1.0), _clash[2][1] / U(1.0)))
                if _clash:
                    fails += 1
                    if len(why) < 3:
                        why.append("%s.%s→%s.%s 压盘 %s.%s（段 %s ✓）"
                                   % (a[0], a[1], b[0], b[1], _clash[3][0],
                                      _clash[3][1], _clash[0]))
                    todo.remove(b)
                    continue
            # ★★ 2026-10-01：“不许压焊盘”**试过两版、都撤了** ✗ —— 不再往这里加补偿改动 ✗：
            #   ① 先试“吸附 ⇒ 压了就改成不吸附” ✗：端点差**半个格**（0.071 mm ✗）⇒
            #      写回器“端↔端/端↔盘必须正中”的判据对不上 ✗ ⇒ 报 6 个悬空端点 ✗ ⇒ **文件写不出** ✗；
            #   ② 再试“永远吸附 + 被压的盘加硬禁位重布（避不开就保底留吸附版）” ✗：
            #      仍报 2 个悬空端点 ✗（其中一处是: 端点正好落在 `D3.connector4` 盘心 0.000 mm
            #      却“谁也没接上” ✗）⇒ **文件还是不写** ✗。
            #   ⇒ 结论（待办 ✗）：要改得先解决两件事 ——
            #      (a) **写回器的“端必须正中”判据** vs **布线器端点落在栅格上** 这对矛盾 ✗；
            #      (b) “真压了盘”的**证据本身** ✗：我那 5 处是从**导出 svg** 里按
            #          `partID = modelIndex + 层号` **前缀匹配**认出来的 ✗ ⇒
            #          8/9 位 modelIndex 会**前缀碰撞** ✗（`9001317`+`5` vs `90013175` ✓）⇒
            #          可能认错了线 ✗ ⇒ **先在自家几何上用无碰撞的对应关系复测** ✓ 再谈改 ✗。
            #   判据函数 `pads_covered`/`seg_hits_rect` **保留** ✓（供**独立核对**脚本用 ✓，
            #   布线期不用 ✗）—— “一份实现、两处调用” ✓。
            segs += sg
            # ★★ 过孔**去重** ✓（2026-10-06 修 ✗，实测 v70 踩到 ✓）：
            #   一张网的**多段**常常**共用同一个换层点** ✓ ⇒ 同一颗孔会被记两遍 ✗
            #   ⇒ 写进文件就是**两颗孔叠在同一点** ✗（`pcb_check` 第 ⑪ 条实测点名
            #     `Via7`/`Via8` 坐标**完全相同** ✗）—— 孔是**物理对象** ✗ ⇒ 必须唯一 ✓。
            #   ★ 只去**完全同点**的 ✓（同一点不同层对不可能出现 ✓：换层点是"两层的接点" ✓）。
            _seen_v = set(tuple(p) for p in vias)
            _vs_new = []
            for _p in vs:
                if tuple(_p) in _seen_v:
                    continue
                _seen_v.add(tuple(_p))
                _vs_new.append(_p)
            vs = _vs_new
            vias += vs
            # ★★ 2026-11-09 加 ✓：**孔↔孔**也要留净距 ✗（中心距 ≥ `VIA_CLEAR + VIA_SAFE` = 0.55 ✓）——
            #   实测 v124：`Via12`(43.03,15.37) 与 `Via15`(42.83,15.37) 中心距 **0.20 mm** ✗
            #   ⇒ 孔 Ø0.30 的孔壁互相吃掉 0.10 ✗（`pcb_check` ⑪ 报 **−0.100 mm** ✗）。
            #   病因同「过孔按线宽判空」✓：`no_via` 只在**开布这张网之前**算一次 ✗ ⇒
            #   **同一张网**后面几段看不见刚放的孔 ✗ ⇒ 必须放一颗记一颗 ✓。
            for _p in vs:
                _g = U(VIA_CLEAR_MM + VIA_SAFE_MM)
                _i0, _j0 = base.rc(_p[0] - _g, _p[1] - _g)
                _i1, _j1 = base.rc(_p[0] + _g, _p[1] + _g)
                for _ix in range(_i0, _i1 + 1):
                    for _jy in range(_j0, _j1 + 1):
                        no_via.add((_ix, _jy))
            for lay, p, q in sg:
                traces.setdefault(net, []).append(
                    (lay, (min(p[0], q[0]), min(p[1], q[1]),
                           max(p[0], q[0]), max(p[1], q[1])), grow, "线:%s" % net))
            for p in vs:
                traces.setdefault(net, []).append(
                    ("both", (p[0], p[1], p[0], p[1]), U(0.45), "过孔:%s" % net))
            linked.append(b)
            todo.remove(b)
        note = "" if not fails else "有 %d 段没连上 ✗（%s）" % (fails, "；".join(why))
        if miss:
            note = (note + "；网表里的 %s 在板上找不到 ✗" % ",".join(miss)).strip("；")
        out[net] = dict(ok=not fails, segs=segs, vias=vias, miss=fails, note=note)
        # ★ 布完的网 ⇒ **移出保护集** ✓（失败的留着 ✓，它还有机会重来 ✓，见 `ESCAPE_PROTECT` ✓）
        if pend is not None and not fails:
            pend.discard(net)
    return out


def _bus_gid(k):
    """这个焊盘属于哪一条 `<bus>` ✓（不在任何 bus 里 ⇒ None ✓）"""
    for gi, b in enumerate(SAME_BUS):
        if k in b:
            return gi
    return None


def contract_same_bus(mem):
    """把一张网里的脚按“**同一条 `<bus>`**”并成一个代表 ✓

    ★ 口径 ✓：同 bus = **件内部已经同电位**（Fritzing 的 `scoreOneNet` 就是这么算的 ✓）
      ⇒ 不需要画线 ✓；画了反而占地方 ✓。
    ★ 返回 `(代表表, 被并掉的个数)` ✓ —— 个数要**报出来** ✗（不静默 ✗）。
    """
    if not SAME_BUS:
        return list(mem), 0
    used, out = set(), []
    for k in mem:
        if k in used:
            continue
        gi = _bus_gid(k)
        if gi is None:
            out.append(k)
            used.add(k)
            continue
        grp = [z for z in mem if _bus_gid(z) == gi]
        used |= set(grp)
        out.append(grp[0])
    return out, len(mem) - len(out)


def resolve_nets(model, nets):
    """网表 `{网: [(位号, 脚名)]}` ⇒ `{(位号, connectorN)}` ✓（**唯一实现** ✓）

    ★ 为什么要抽出来 ✓：写回器也要把网表变成 `(位号, connectorN)` ✓ ——
      两头各写一份 ⇒ 一处改了另一处不跟 ✗（第 §5 「一份实现」纪律 ✓）。
    ★★ 2026-11-09 加 ✓：顺手把**件内同 bus 的焊盘**记到 `SAME_BUS` ✓ ——
      生成树要把它们并成一个节点 ✓（否则 VSS↔EPAD 这种“件内已连”的配对会永远布不通 ✗，
      实测自报 11/12 而判据 12/12 ✗，见 `SAME_BUS` 的头注 ✓）。
    """
    global SAME_BUS
    byttl = {}
    for p in model.get("parts", []):
        if p.get("fzp") is not None and "title" in p:
            byttl[p["title"]] = (p.get("names") or {}, set(p.get("connectors") or []))
    _sb = []
    for p in model.get("parts", []):
        _ttl = p.get("title")
        for _mem in (p.get("buses") or ()):
            _ks = frozenset((_ttl, _c) for _c in _mem)
            if len(_ks) > 1:
                _sb.append(_ks)
    SAME_BUS = tuple(_sb)
    net_pads, unresolved = {}, []
    for net, lst in nets.items():
        got = []
        for t, nm in lst:
            names, cids = byttl.get(t, ({}, set()))
            cid = PP.cid_of(names, cids, nm)
            if cid is None:
                unresolved.append("%s.%s（网 %s）" % (t, nm, net))
                continue
            got.append((t, cid))
        net_pads[net] = got
    return net_pads, unresolved


def via_pad_conflicts(vias, pads, net_of_pad, keep_mm=VIA_PAD_KEEPOUT_MM):
    """⇒ `[(网, (x,y), 位号, cid, 距边 mm, 需要 mm), …]` ✓（空 = 全过 ✓）
    `vias` = `[(网, (x, y)), …]` ✓；`pads` = `{(位号, cid): dict(box=…)}` ✓

    ★ 这是**生成器的硬闸门** ✓：非空就**不许写文件** ✗（与"悬空端点必须 0"同级 ✓）。
    ★ 与校验器 `pcb_check` 的第 ⑥ 条**各自实现** ✓（不许自证 ✗）：
      那边按“**铜盘与盘框重叠**”判 ✗（严格 0 重叠 ✓）；这边按“**净空够不够**”判 ✓。
      ★★ 2026-10-01 二次修 ✗：两边**都按规则值 0.25 mm** ✓ —— 这边比的是
        「**孔心**→盘框 ≥ `keep_mm` = 0.55 ✓（= 铜盘半径 0.30 + 0.25 ✓）」✓；
        ✗ 旧口径按同网/异网分 0.25 / 0.45 ✗ ⇒ **同网少了铜盘半径** ✗ ⇒ 实测 `#3`/#7/#10 漏过去 ✓。
    """
    bad = []
    for net, (x, y) in vias:
        for (ttl, cid), q in pads.items():
            b = q.get("box")
            if not b:
                continue
            dx = max(b[0] - x, 0.0, x - b[2])
            dy = max(b[1] - y, 0.0, y - b[3])
            d = MM((dx * dx + dy * dy) ** 0.5)
            # ★ 同网的盘：只要**铜盘不伸出到别人头上**就合法 ✓ ⇒ 这里只要求"不叠"（≥ 0.30 ✓）；
            #   真正确保邻盘安全的是**别的网那一条**（≥ 0.45 ✓）⇒ 短路仍然抓得住 ✓。
            # ★★ 同网的盘：**压上去也合法** ✓（via-in-pad ✓，同网铜相接 ✓，电气不断路 ✓）
            #   ⇒ 判据是 **0**（不管）；真正要守的是**别的网那条 0.45** ✓ —— 短路仍然抓得住 ✓
            #   （从 0.30 改成 0.0 的依据 ✗：本板实测 ✓ 一刀禁本网盘 ⇒ 只剩 8/9 ✗；
            #     允许本网盘内落孔 ⇒ 9/9 ✓ 且**异网零重叠** ✓ —— 拿 `pcb_check` ⑥ 复核过 ✓）。
            # ★★★ 2026-10-01 用户规则 ✓：**同网的盘要 0.25 mm** ✗（不许 via-in-pad ✗）——
            #   ✗ 旧口径写的是 `need = 0.0 if 同网 else 0.45` ✗（把同网盘当“随便压”✗）。
            #   ★★ 但 **EPAD 是例外** ✓（2026-10-01 用户定 ✓）：「在 EPAD 上开通孔接 GND……必须允许」✓
            #     ⇒ 同网 + EPAD ⇒ `need = 0.0` ✓（允许孔落在 EPAD 里 ✓）；其余同网盘仍需 0.25 ✓。
            # ★★ 例外（同网 + EPAD / 细间距盘 ✓）⇒ `need = 0.0` ✓（允许孔落在它里面 ✓）；
            #   其余的盘**一律** `VID_PAD_KEEPOUT_MM` = 0.55 ✓ —— 即「**孔心**→盘边 ≥ 铜盘半径 0.30
            #   + 规则 0.25」✓（✗ 旧口径按同网/异网分 0.25 / 0.45 ✗ ⇒ 同网少了铜盘半径
            #     ⇒ 实测 `#7`（离 `R1` 盘边 0.053 mm ✗）、`#10`（0.150 ✗）就是这么漏过去的 ✓）。
            if net_of_pad.get((ttl, cid)) == net and (q.get("epad") or q.get("fine")):
                need = 0.0
            else:
                need = keep_mm
            if d < need - 1e-9:
                bad.append((net, (x, y), ttl, cid, d, need))
    return bad


def opt(argv, name, default=None, cast=str):
    """取命令行选项 ✓ —— **两种写法都认**：`--x=1` ✓ 与 `--x 1` ✓。

    ✗ 教训（2026-09-30 ✓）：原来只写 `"--via" in argv` ✗ ⇒ 我传 `--via=40` ✗
      ⇒ 选项**被静默忽略** ✗ ⇒ 跑出的结果与没传时**一模一样** ✗，
      而我还把"数字没变"当成"参数无效" ✗ ⇒ 差点当场下错结论 ✗。
    """
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return cast(argv[i + 1])
        if a.startswith(name + "="):
            return cast(a.split("=", 1)[1])
    return default


def main(argv):
    netsf, rest = projdata.strip_argv(argv)
    if not rest:
        print(__doc__)
        return 2
    fzz = rest[0]
    data = projdata.load(netsf, need=("NETS",))
    cell = opt(argv, "--cell", CELL_MM, float)
    via_cost = opt(argv, "--via", K_VIA, float)
    tries = opt(argv, "--tries", 6, int)
    passes = opt(argv, "--passes", 4, int)
    mil = opt(argv, "--mil", TRACE_MIL, int)
    if mil not in MIL_TIERS:
        raise SystemExit("✗ 线宽只能是这几档 ✓（Fritzing 的宽度下拉 ✓）：%s（mil ✓）"
                         % "、".join("%s %d" % (MIL_TIERS[k], k) for k in sorted(MIL_TIERS)))
    global TRACE_MM
    TRACE_MM = mil * MIL_MM
    if "--order-diff" in argv:            # ★ 2026-10-05 加 ✓（默认关 ✗）：难先次序 ✓
        global ORDER_DIFFICULTY
        ORDER_DIFFICULTY = True
    if "--rip-wires" in argv:             # ★ 2026-10-05 加 ✓（默认关 ✗）：拆封口者按线↔盘 ✓
        global RIP_BY_WIRES
        RIP_BY_WIRES = True
    if "--escape-penalty" in argv:        # ★ 2026-10-05 加 ✓（默认关 ✗）：打分多一维脚口 ✓
        global ESCAPE_PENALTY
        ESCAPE_PENALTY = True
    if any(a.startswith("--escape-cost=") for a in argv):
        global ESCAPE_COST_MM              # ★ 2026-10-05 加 ✓（默认关 ✗）：逐路径脚口代价 ✓
        ESCAPE_COST_MM = float(next(a.split("=", 1)[1] for a in argv
                                    if a.startswith("--escape-cost=")))
    if any(a.startswith("--escape-r=") for a in argv):
        global ESCAPE_R_MM                 # ★ 影子半径（mm ✓）
        ESCAPE_R_MM = float(next(a.split("=", 1)[1] for a in argv
                                 if a.startswith("--escape-r=")))
    if "--escape-protect" in argv:         # ★ 2026-10-05 加 ✓（默认关 ✗）：只保护没布完的网 ✓
        global ESCAPE_PROTECT
        ESCAPE_PROTECT = True
    if "--escape-wall" in argv:            # ★ 2026-10-05 加 ✓（默认关 ✗）：不许切别人的脚口 ✓
        global ESCAPE_WALL
        ESCAPE_WALL = True
    model = PC.collect(fzz)
    r = model["board"]
    pads = pad_index(model)
    # ★ 先把网表**解析成 (位号, connectorN)** ✓ 再建障碍 ✓（障碍要按网打标签 ✓）
    net_pads, unresolved = resolve_nets(model, data.NETS)
    model["net_pads"] = net_pads
    print("== 布线（**只算不写** ✓）：%s ==" % os.path.basename(fzz))
    print("   板 %.2f×%.2f mm｜栅格 %.2f mm｜线宽 %s %d mil（%.4f mm ✓）｜净空 %.2f｜过孔折 %.0f 格"
          % (MM(r[2] - r[0]), MM(r[3] - r[1]), cell, MIL_TIERS[mil], mil, TRACE_MM,
             CLEAR_MM, via_cost))
    items, st = obstacles(model)
    g0 = make_grid(r, cell, items)
    tot = g0.nx * g0.ny
    for lay in LAYERS:
        print("   %s：可走 %d / %d 格（%.1f%% ✓）｜障碍：焊盘 %d ＋ 件铜箔 %d 条"
              % (lay, sum(g0.g[lay]), tot, 100.0 * sum(g0.g[lay]) / tot,
                 st["pads"], st["copper"]))
    if unresolved:
        print("   ✗ 脚名解析不了：%s" % ", ".join(unresolved))

    res = route_ripup(items, r, net_pads, pads, cell, via_cost, tries=tries, passes=passes)
    print("\n== 逐网 ==")
    tot_len = tot_via = 0.0
    n_ok = 0
    for net in sorted(res, key=lambda n: -len(net_pads[n])):
        d = res[net]
        ln = sum(math.hypot(s[1][0] - s[2][0], s[1][1] - s[2][1]) for s in d["segs"])
        tot_len += ln
        tot_via += len(d["vias"])
        n_ok += 1 if d["ok"] else 0
        print("   %-9s 脚 %d｜%s｜段 %2d｜长 %6.2f mm｜过孔 %d %s"
              % (net, len(net_pads[net]), "✓" if d["ok"] else "✗", len(d["segs"]),
                 MM(ln), len(d["vias"]), d["note"]))
    print("\n   合计：**%d/%d 个网连通** ✓｜线长 **%.1f mm**｜过孔 **%d** 个"
          % (n_ok, len(res), MM(tot_len), int(tot_via)))
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
