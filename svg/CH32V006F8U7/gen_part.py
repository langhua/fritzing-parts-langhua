# -*- coding: utf-8 -*-
"""CH32V006F8U7 -- QFN20 3x3 mm, 0.4 mm pitch; SAME pin numbering as
CH32V002F4U6 / CH32V003F4U6, so this script reuses the CH32V002F4U6 generator
(repo-internal cross-folder reference is allowed) and only overrides the
identity strings:

  part id / title / moduleId   -> CH32V006F8U7
  icon + breadboard top mark   -> V006
  schematic symbol label       -> CH32V006
  fzp description / tags       -> 2.0-5.5 V, 12-bit ADC (8+2), 62 KB / 8 KB

Datasheet: downloads/CH32V006DS0.PDF (V2.0) -- ch.4 lists
"QFN20 3*3mm 0.4mm 15.7mil  CH32V006F8U7"; pin table 2-1-1 (QFN20 column) has
the SAME numbering as CH32V003F4U6:
  1 PD7  2 PA1  3 PA2  4 VSS  5 PD0  6 VDD  7 PC0  8 PC1  9 PC2 10 PC3
  11 PC4 12 PC5 13 PC6 14 PC7 15 PD1/SWIO 16 PD2 17 PD3 18 PD4 19 PD5 20 PD6
  plus EPAD (pin 0) = VSS.
(table 2-1-2 for CH32V006F4U6 confirms the same 1..20 numbering; only the
per-pin mux list is shorter because F4U6 has no OPA/TouchKey.)

The breakout-board geometry copies CH32V003F4U6's (same physical 17.5 mm wide
QFN20 breakout board); see that folder's comments for the BB_* overrides.
"""

import importlib.util
import os
import re
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.normpath(os.path.join(HERE, "..", "CH32V002F4U6"))
FZPZ_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "fzpz"))

PART_ID = "CH32V006F8U7"
TOP_MARK = "V006"
CHIP = "CH32V006"
SCHEM_NAME = "CH32V006"
TAGS = "<tag>IC</tag><tag>MCU</tag><tag>RISC-V</tag><tag>CH32V006</tag>"
DESC = ("WCH CH32V006F8U7 RISC-V MCU, QFN20 3x3 mm / 0.4 mm pitch, 2.0-5.5 V "
        "(2.0 V min; ADC needs VDD >= 2.4 V), 12-bit ADC (8+2 ch), 62 KB flash "
        "/ 8 KB SRAM, 18 I/O. Pin compatible with CH32V003F4U6 / CH32V002F4U6 - "
        "drop-in. Exposed pad EPAD (internally VSS) - route to GND.")


def main():
    spec = importlib.util.spec_from_file_location(
        "ch32v002f4u6_gen", os.path.join(BASE_DIR, "gen_part.py"))
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    # override the identity (geometry / pins stay the same)
    g.OUT_DIR = HERE
    g.PART_ID = PART_ID
    g.TITLE = PART_ID
    g.TOP_MARK = TOP_MARK
    g.CHIP = CHIP
    g.SCHEM_NAME = SCHEM_NAME
    # same physical 17.5 mm wide QFN20 breakout board as CH32V003F4U6
    g.BB_CANVAS_W = 800.0
    g.BB_BOARD_X = 50.0
    g.BB_BOARD_W = 700.0
    g.BB_PIN_X = (100.0, 700.0)
    files = {
        "svg.icon.%s_icon.svg" % PART_ID: g.icon_svg(),
        "svg.breadboard.%s_breadboard.svg" % PART_ID: g.breadboard_svg(),
        "svg.schematic.%s_schematic.svg" % PART_ID: g.schematic_svg(),
        "svg.pcb.%s_pcb.svg" % PART_ID: g.pcb_svg(),
        "part.%s.fzp" % PART_ID: g.fzp_xml(),
    }
    out = {}
    for fn, text in files.items():
        text = text.replace("CH32V002F4U6", PART_ID).replace("CH32V002", "CH32V006")
        if fn.endswith(".fzp"):
            # only the MODULE description (right after </properties>)
            text = re.sub(r"(</properties>\s*)<description>.*?</description>",
                          lambda m: m.group(1) + "<description>%s</description>" % DESC,
                          text, count=1, flags=re.S)
            text = re.sub(r"<tags>.*?</tags>", "<tags>%s</tags>" % TAGS, text, flags=re.S)
            # ★ 2026-12-28（节点板 v201 踩到）：GND 总线里**去掉 `connector3`（VSS）** —— 只留
            #   `EPAD` + 它的 9 根热过孔（那 10 只确实是**同一块铜** ✓）。
            #   病：走线器对同 `<bus>` 的脚 `contract_same_bus` 折成一个节点 ⇒ VSS 与 EPAD
            #   只会有**一只**接到铜 ✗（另一只还被当"别人的盘"重新挡住）⇒ 两块焊盘都要各自的 GND 铜 ✓。
            text = text.replace('   <nodeMember connectorId="connector3"/>\n', '', 1)
        out[fn] = text
    for fn, text in out.items():
        with open(os.path.join(HERE, fn), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote %-46s %6d bytes" % (fn, len(text.encode("utf-8"))))
    os.makedirs(FZPZ_DIR, exist_ok=True)
    dst = os.path.join(FZPZ_DIR, PART_ID + ".fzpz")
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for fn in sorted(out):
            z.write(os.path.join(HERE, fn), fn)
    print("wrote %s  (%d bytes)" % (dst, os.path.getsize(dst)))


if __name__ == "__main__":
    main()
