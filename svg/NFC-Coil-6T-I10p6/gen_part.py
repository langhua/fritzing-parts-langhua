# -*- coding: utf-8 -*-
"""NFC sensing coil, big-bore variant of ../NFC-Coil.

Same 6-turn / 0.2 mm spiral and same outer radius as the original part, but
every turn is pushed outward and the two end pads are 2.54 mm-header pads
(OD 2.0 / drill 1.0, like `NetLabel-Pad`) that sit on ONE 2.54 mm grid:

    spiral      OUTER_R 10.0  INNER_R 5.3  6 turns  0.2 mm copper
    pads        OD 2.0 / drill 1.0
    pad centre  inner (3.85, 0)   outer (11.47, -2.54)   mm, coil-centred
                -> dx = 7.62 = 3 x 2.54, dy = -2.54 = 1 x 2.54 (grid aligned)
                -> the outer pad is ONE step off the spiral's own ray: two
                   pins in the same breadboard column share one 5-hole bus
                   (i.e. would short the coil), so they must differ along the
                   axis the board is plugged in on.  See
                   fritzing-parts-langhua/docs/pcb-rules.md section 8.
    canvas      26 x 26 mm (the outer pad reaches r = 12.47, which does not
                fit the original part's 24 x 24 canvas)

Why: keeping the turn count while widening the bore makes the induced
voltage (propto sum of r_k^2) go UP (~ +16%) instead of down, and the clear
bore (the only place inside the coil where vias / through-hole pads may sit)
grows from 8.6 to 11.3 mm.  Numbers and the rejected alternatives:
AuroraTessellation-NFC/hardware/pixel/coil-spec.md.

Everything else (spiral ribbon, silk style, schematic symbol, views, fzp)
is inherited from the ../NFC-Coil generator, so the two parts cannot drift.
"""

import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.normpath(os.path.join(HERE, "..", "NFC-Coil"))

PART_ID = "NFC_Coil_6T_0p2_I10p6_1"
FZPZ = "NFC-Coil-I10p6.fzpz"
PART_NUMBER = "NFC-Coil-6T-I10p6"
TITLE = "NFC Coil (big bore)"
OUTER_D_MM = 20          # same spiral outer diameter as ../NFC-Coil
INNER_D_MM = 10.6        # bore = 2 x INNER_R
DESC = ("13.56 MHz NFC sensing coil (PCB spiral, 6 turns, 10.6 mm bore, "
        "2.54 mm header pads on a 2.54 mm grid: inner (3.85,0), outer (11.47,-2.54))")

INNER_R = 5.3            # mm (was 4.0)
# pad centres, mm, in the coil-centred frame.  The outer pad sits ONE 2.54
# step off the spiral's own ray so the two pins land in different breadboard
# columns (same column = same 5-hole bus = the coil shorted).
INNER_PAD = (3.85, 0.0)
OUTER_PAD = (11.47, -2.54)
PAD_OD = 2.0             # mm  header pin pad (was 1.6)
PAD_HOLE = 1.0           # mm  header pin drill (was 0.6)
CANVAS_MM = 26.0         # mm  viewBox -13..13
BB_BOARD_MM = 25.0       # mm  green board square in the breadboard view
SILK_GAP_DEG = 8.0       # leave the silk circle off the outer pad
SILK_GAP_AT = math.degrees(math.atan2(OUTER_PAD[1], OUTER_PAD[0]))
# ★ 2027-01-02：螺旋的**末端极角 = 外盘极角**（−12.49°）⇒ 外端那根引出线是**径向**的
#   ⇒ 与末端切线成 90°（原来外盘偏了 12.5°，引出线成斜弦 ⇒ 跟切线夹成 **30° 的锐角** ✗）
#   代价：螺旋少 0.035 圈（6 → 5.965，感量 ~−1%），铜还全在原来的环带里 ✓
SPIRAL_END_DEG = SILK_GAP_AT


def main():
    spec = importlib.util.spec_from_file_location(
        "nfc_coil_gen", os.path.join(BASE_DIR, "gen_part.py"))
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    g.OUT_DIR = HERE
    g.PART_ID = PART_ID
    g.FZPZ = FZPZ
    g.PART_NUMBER = PART_NUMBER
    g.TITLE = TITLE
    g.OUTER_D_MM = OUTER_D_MM
    g.INNER_D_MM = INNER_D_MM
    g.DESC = DESC
    g.INNER_R = INNER_R
    g.INNER_PAD = INNER_PAD
    g.OUTER_PAD = OUTER_PAD
    g.PAD_OD = PAD_OD
    g.PAD_HOLE = PAD_HOLE
    g.CANVAS_MM = CANVAS_MM
    g.BB_BOARD_MM = BB_BOARD_MM
    g.SILK_GAP_DEG = SILK_GAP_DEG
    g.SILK_GAP_AT = SILK_GAP_AT
    g.SPIRAL_END_DEG = SPIRAL_END_DEG
    g.main()


if __name__ == "__main__":
    main()
