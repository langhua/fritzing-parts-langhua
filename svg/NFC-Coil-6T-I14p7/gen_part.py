# -*- coding: utf-8 -*-
"""NFC sensing coil, **tight-pitch** variant of ../NFC-Coil (6 turns, 0.2 mm gap).

    spiral      OUTER_R 9.75  INNER_R 7.35  6 turns  0.2 mm copper, 0.2 mm gap
                                     (0.4 mm pitch: (9.75 - 7.35) / 6 = 0.4)
    pads        OD 2.0 / drill 1.0
    pad centre  inner (3.85, 0)   outer (11.47, -2.54)   mm, coil-centred
                -> dx = 7.62 = 3 x 2.54, dy = -2.54 = 1 x 2.54 (grid aligned;
                   the outer pad is ONE step off the spiral's own ray: two
                   pins in the same breadboard column share one 5-hole bus
                   and would short the coil - see
                   fritzing-parts-langhua/docs/pcb-rules.md section 8)
    canvas      26 x 26 mm (the outer pad reaches r = 12.47)

History (2027-01-02):
  * `../NFC-Coil-6T-I10p6` (bore 10.6, 0.583 gap) is what the v202 board was
    routed with.  User asked for a gap as narrow as the trace width, and for
    the biggest possible bore - first cut was a bore 15.2 variant (outer left
    at 20 mm).
  * That variant **could not ship**: `check_coil_clear.py` showed the top-layer
    `LED_DIN` trace (`Wire91100376/377/378`, y ~ 23.8-23.9, r >= 9.913 around
    the coil centre) was threaded through the **gap between the two outermost
    turns** of the old spiral (gap 0.583 > 0.2 trace + 2 x 0.15 = 0.5).  With
    the turns packed at 0.4 mm pitch that gap is 0.197 -> the trace **overlaps
    the outermost turn** (copper gap -0.053 mm).  Moving that trace below the
    coil was blocked by the BR+ via at (17.10, 24.50) + `Wire91100277/278`,
    which sit in the only free strip between the coil's keep-out disc
    (r >= 10.35) and the via keep-out; there is no room to relocate BR+
    (D3's pad row at y >= 25.25, COIL_A's copper0 trunk at x ~ 17.8, BR+'s
    own verticals at x = 16.09/17.10).
  * So this variant keeps the **0.2 mm gap** and the **6 turns** and gives up
    0.45 mm of outer radius instead: outer copper ends at r = 9.6, i.e.
    0.21 mm clear of that trace -> the board's routing stays untouched.
    Compared with `I10p6`: sum r^2 x1.21 (induced voltage), bore 10.6 -> 14.2 mm.

Everything else (spiral ribbon, silk style, schematic symbol, views, fzp) is
inherited from the ../NFC-Coil generator, so the parts cannot drift.
"""

import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.normpath(os.path.join(HERE, "..", "NFC-Coil"))

PART_ID = "NFC_Coil_6T_0p2_I14p7_1"
FZPZ = "NFC-Coil-I14p7.fzpz"
PART_NUMBER = "NFC-Coil-6T-I14p7"
TITLE = "NFC Coil (tight 14.7)"
DESC = ("13.56 MHz NFC sensing coil (PCB spiral, 6 turns, 14.7 mm bore, "
        "0.2 mm copper / 0.2 mm gap = 0.4 mm pitch, 2.54 mm header pads on a "
        "2.54 mm grid: inner (3.85,0), outer (11.47,-2.54))")

OUTER_D_MM = 19.5        # outer copper ends at r 9.85 (keeps LED_DIN clear)
INNER_D_MM = 14.7        # bore = 2 x INNER_R
OUTER_R = 9.75           # mm
INNER_R = 7.35           # mm  -> (9.75 - 7.35) / 6 = 0.4 mm pitch, 0.2 mm gap
TURNS = 6
# pad centres, mm, in the coil-centred frame (unchanged from ../NFC-Coil)
INNER_PAD = (3.85, 0.0)
OUTER_PAD = (11.47, -2.54)
PAD_OD = 2.0             # mm  header pin pad
PAD_HOLE = 1.0           # mm  header pin drill
CANVAS_MM = 26.0         # mm  viewBox -13..13
BB_BOARD_MM = 25.0       # mm  green board square in the breadboard view
SILK_GAP_DEG = 8.0       # leave the silk circle off the outer pad
SILK_GAP_AT = math.degrees(math.atan2(OUTER_PAD[1], OUTER_PAD[0]))
# spiral end angle = outer pad angle -> the outer lead-out is radial (90 deg to
# the last turn instead of a 30 deg sliver); costs 0.035 of a turn.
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
    g.DESC = DESC
    g.OUTER_D_MM = OUTER_D_MM
    g.INNER_D_MM = INNER_D_MM
    g.OUTER_R = OUTER_R
    g.INNER_R = INNER_R
    g.TURNS = TURNS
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
