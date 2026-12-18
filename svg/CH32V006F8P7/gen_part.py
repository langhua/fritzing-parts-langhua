# -*- coding: utf-8 -*-
"""Generate a Fritzing part for the WCH CH32V006F8P7 -- TSSOP20, body
4.4 x 6.5 mm, 0.65 mm pitch.

Datasheet: C:\\Users\\huaru\\Downloads\\CH32V006DS0.PDF (V2.0), ch.4 package table
("TSSOP20 4.4*6.5mm 0.65mm 25.6mil  薄小型的 20 脚贴片  CH32V006F8P7")
+ pin table 2-1-1 (TSSOP20 column, p.10):
  1 PD4/T1/T2/SCK_/OPO0/A7            11 PC1/T1C2N_/T2/RX_/SDA/NSS
  2 PD5/T2/TX/RX_/MISO_/A5            12 PC2/T1C3N_/T2/SCL
  3 PD6/T2/RX/TX_/MOSI_/A6            13 PC3/T1/T2
  4 PD7/RST/T2C4/OPP1/PA4/OPN2        14 PC4/T1C1_/T1/MCO/A2
  5 PA1/T1/T2/OPN0/XI/A1              15 PC5/T1C2_/T1/T2/TX_/SCK
  6 PA2/T1/T2/U2TX_/OPP0/XO/A0        16 PC6/T1C3_/T1/RX_/MOSI
  7 VSS                               17 PC7/T1C4_/T1/T2/MISO
  8 PD0/T1/SDA_/TX_/OPN1              18 PD1/SWIO/T1/SCL_/RX_/OPP3
  9 VDD                               19 PD2/T1/T2/U2TX_/A3
 10 PC0/T1/T2/NSS_/TX_/MOSI_          20 PD3/T1/T2/U2RX_/NSS_/OPP2/A4

Pin numbering is counterclockwise, pin 1 = top-left, going DOWN the left side;
the right side goes UP (11 = bottom-right ... 20 = top-right).  No exposed pad.

Connector model (connector0..19 = package pin 1..20), connector NAME = bare
port name (the same names the QFN20 siblings use, so `pixel_nets.py` /
`pixel_bench_nets.py` keep working): PD4 PD5 PD6 PD7 PA1 PA2 VSS PD0 VDD PC0
PC1 PC2 PC3 PC4 PC5 PC6 PC7 PD1 PD2 PD3.

Views
  icon       : TSSOP20 top view (body 4.4 x 6.5 mm portrait, 10+10 gull-wing
               leads at 0.65 mm pitch, pin-1 dot, top mark) 4 units/mm.
  breadboard : green breakout board (2 columns x 10 pins on the 2.54 mm hole
               grid, chip 1:1 in the middle, pin numbers INSIDE the pads) --
               same conventions as the CH32V002F4U6 / CH32V003F4U6 family
               generators.  Geometry = 6 grid between the two pin columns
               (15.24 mm), canvas 800 x 1100, i.e. the IDENTICAL footprint to
               CH32V003F4U6 -> the bench drawing can swap U1 in place.
  schematic  : two-column rectangle symbol (pin 1..10 down the left, 20..11
               down the right), pin numbers above the pin lines, names inside.
  pcb        : TSSOP20 SMD land -- 20 plain <rect> pads 1.50 x 0.45 mm at
               0.65 mm pitch, pads from 2.15 to 3.65 mm off the centre line
               (same numbers as the repo's TS3A44159PWR TSSOP-16 land),
               silkscreen = body top/bottom lines + pin-1 dot.

Repo rules honoured (AGENTS.md): plain <rect> only on copper (no rx/ry),
breadboard/pcb svg carry width+height in mm, breadboard pins on the 100-unit
(2.54 mm) grid, board edges half a grid off the pin lines, pin numbers inside
the pads, .fzp image refs use icon/ breadboard/ schematic/ pcb/, .fzpz is
written flat into the repo-level fzpz/ directory.
"""

import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
FZPZ_DIR = os.path.normpath(os.path.join(OUT_DIR, "..", "..", "fzpz"))

# ---------------------------------------------------------------- part identity
PART_ID = "CH32V006F8P7"
TITLE = "CH32V006F8P7"
CHIP = "CH32V006"
SCHEM_NAME = "CH32V006"
TOP_MARK = "V006"
TAGS = "<tag>IC</tag><tag>MCU</tag><tag>RISC-V</tag><tag>CH32V006</tag><tag>TSSOP20</tag>"
DESC = ("WCH CH32V006F8P7 RISC-V MCU, TSSOP20 4.4x6.5 mm / 0.65 mm pitch, "
        "2.0-5.5 V (2.0 V min; ADC needs VDD >= 2.4 V), 12-bit ADC (8+2 ch), "
        "62 KB flash / 8 KB SRAM, 18 I/O, OPA, TouchKey. Easy-to-hand-solder "
        "alternative to the QFN20 CH32V006F8U7 / CH32V006F4U6.")

# ---------------------------------------------------------------- package config
BODY_W_MM = 4.4            # x -- across the two lead rows
BODY_L_MM = 6.5            # y -- along the lead rows
PITCH_MM = 0.65            # lead pitch
PER_SIDE = 10              # 2 x 10 = 20 pins
PAD_W_MM = 0.45            # pad width  (along y)
PAD_L_MM = 1.50            # pad length (along x)
PAD_CX_MM = 2.90           # pad centre distance from the package centre line
LEAD_LEN_MM = 1.00         # gull-wing lead, drawn from the body edge outward
LEAD_W_MM = 0.28
ICON_S = 4.0               # icon units per mm

PIN_NAMES = ["PD4", "PD5", "PD6", "PD7", "PA1", "PA2", "VSS", "PD0", "VDD", "PC0",
             "PC1", "PC2", "PC3", "PC4", "PC5", "PC6", "PC7", "PD1", "PD2", "PD3"]
PIN_ALT = {
    "PD4": "T1/T2/SCK_/OPO0/A7",
    "PD5": "T2/TX/RX_/MISO_/A5 (ADC_IN5)",
    "PD6": "T2/RX/TX_/MOSI_/A6 (ADC_IN6)",
    "PD7": "T2C4/OPP1/PA4/OPN2, RST pin",
    "PA1": "T1/T2/OPN0/XI/A1",
    "PA2": "T1/T2/U2TX_/OPP0/XO/A0",
    "VSS": "ground",
    "PD0": "T1/SDA_/TX_/OPN1",
    "VDD": "supply 2.0-5.5 V (ADC needs VDD >= 2.4 V)",
    "PC0": "T1/T2/NSS_/TX_/MOSI_",
    "PC1": "T1C2N_/T2/RX_/SDA/NSS",
    "PC2": "T1C3N_/T2/SCL",
    "PC3": "T1/T2",
    "PC4": "T1C1_/T1/MCO/A2",
    "PC5": "T1C2_/T1/T2/TX_/SCK",
    "PC6": "T1C3_/T1/RX_/MOSI",
    "PC7": "T1C4_/T1/T2/MISO",
    "PD1": "1-wire SWIO debug / T1/SCL_/RX_/OPP3",
    "PD2": "T1/T2/U2TX_/A3",
    "PD3": "T1/T2/U2RX_/NSS_/OPP2/A4",
}

# ---- breadboard geometry (1 unit = 1 mil = 0.0254 mm; 100 units = 2.54 mm) ----
BB_CANVAS_W = 800.0        # 20.32 mm  (same footprint as CH32V003F4U6)
BB_PIN_X = (100.0, 700.0)  # 6 grid = 15.24 mm between the two pin columns
BB_PITCH = 100.0
BB_PAD_R, BB_HOLE_R = 39.4, 19.1
BB_DOT_R = 5.0
BB_DOT_INSET = 10.0        # pin-1 dot centre, from the body's left edge


def pin_name(i):
    """i = 1-based package pin number."""
    return PIN_NAMES[i - 1]


def pin_y_mm(i):
    """Vertical offset (mm, SVG y down) of pin i's lead centre."""
    k = (i - 1) % PER_SIDE
    return (k - (PER_SIDE - 1) / 2.0) * PITCH_MM


# ---------------------------------------------------------------------- icon
def icon_svg():
    """TSSOP20 top view: portrait body, 10+10 gull-wing leads, pin-1 dot."""
    S = ICON_S
    BW, BH = BODY_W_MM * S, BODY_L_MM * S
    BX, BY = (32 - BW) / 2.0, (32 - BH) / 2.0
    PITCH = PITCH_MM * S
    LW, LL = LEAD_W_MM * S, LEAD_LEN_MM * S
    yc0 = 16 - (PER_SIDE - 1) * PITCH / 2.0
    L = []
    L.append('<?xml version="1.0" encoding="UTF-8"?>\n')
    L.append('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n')
    L.append(' <g id="icon">\n')
    L.append('  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#303030" stroke="none"/>\n'
             % (BX, BY, BW, BH))
    for k in range(PER_SIDE):
        yc = yc0 + k * PITCH
        L.append('  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#f7bf13" stroke="none"/>\n'
                 % (BX - LL, yc - LW / 2, LL, LW))
        L.append('  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#f7bf13" stroke="none"/>\n'
                 % (BX + BW, yc - LW / 2, LL, LW))
    L.append('  <circle cx="%.2f" cy="%.2f" r="0.9" fill="#c0c0c0" stroke="none"/>\n'
             % (BX + 1.7, BY + 1.7))
    L.append('  <text x="16" y="16" font-size="3.0" font-family="DroidSans" fill="#c0c0c0" '
             'text-anchor="middle" transform="rotate(90 16 16)">%s</text>\n' % TOP_MARK)
    L.append(' </g>\n')
    L.append('</svg>\n')
    return "".join(L)


# ----------------------------------------------------------------- breadboard
def breadboard_svg():
    """Green breakout board, 2 x 10 pins on the 2.54 mm grid, chip 1:1 in the
    middle, pin numbers horizontal and INSIDE the pads."""
    n = len(PIN_NAMES)
    n_col = n // 2
    y0 = 100.0
    y1 = y0 + (n_col - 1) * BB_PITCH
    bh = y1 + 100.0
    cy = (y0 + y1) / 2.0
    cx0 = BB_CANVAS_W / 2.0
    S = 100.0 / 2.54                       # units per mm (39.37)
    bw, bl = BODY_W_MM * S, BODY_L_MM * S
    L = []
    L.append('<?xml version="1.0" encoding="utf-8"?>\n')
    L.append('<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
             'viewBox="0 0 %.0f %.0f">\n' % (BB_CANVAS_W * 0.0254, bh * 0.0254, BB_CANVAS_W, bh))
    L.append(' <g id="breadboard">\n')
    L.append('  <rect x="50" y="50" width="%.0f" height="%.0f" fill="#00aa44" stroke="#00772f" '
             'stroke-width="5"/>\n' % (BB_CANVAS_W - 100, bh - 100))
    # chip body (portrait) + 10+10 gull-wing leads, 1:1
    L.append('  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#303030" stroke="none"/>\n'
             % (cx0 - bw / 2, cy - bl / 2, bw, bl))
    ll, lw = LEAD_LEN_MM * S, LEAD_W_MM * S
    for k in range(n_col):
        y = cy + (k - (n_col - 1) / 2.0) * PITCH_MM * S
        L.append('  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#c0c0c0" stroke="none"/>\n'
                 % (cx0 - bw / 2 - ll, y - lw / 2, ll, lw))
        L.append('  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#c0c0c0" stroke="none"/>\n'
                 % (cx0 + bw / 2, y - lw / 2, ll, lw))
    # pin-1 dot inside the body, on pin 1's lead row; top mark centred
    L.append('  <circle cx="%.2f" cy="%.2f" r="%.1f" fill="#c0c0c0" stroke="none"/>\n'
             % (cx0 - bw / 2 + BB_DOT_INSET, cy + pin_y_mm(1) * S, BB_DOT_R))
    L.append('  <text x="%.0f" y="%.2f" font-size="22" fill="#c0c0c0" text-anchor="middle" '
             'dominant-baseline="central" font-family="DroidSans">%s</text>\n' % (cx0, cy, TOP_MARK))
    # pins: left column = 1..n_col top->bottom, right = n..n_col+1 top->bottom
    left = list(range(1, n_col + 1))
    right = list(range(n, n - n_col, -1))
    for col, order in ((0, left), (1, right)):
        x = BB_PIN_X[col]
        nx = x + BB_PAD_R + 11.8 if col == 0 else x - BB_PAD_R - 11.8
        for j, pno in enumerate(order):
            y = y0 + j * BB_PITCH
            L.append('  <circle id="connector%dpin" connectorname="%s" cx="%.1f" cy="%.1f" r="%.1f" '
                     'fill="#d4af37" stroke="#8a6d00" stroke-width="4"/>\n'
                     % (pno - 1, pin_name(pno), x, y, BB_PAD_R))
            L.append('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="#2b2b2b" stroke="none"/>\n'
                     % (x, y, BB_HOLE_R))
            L.append('  <text x="%.1f" y="%.1f" font-size="32" fill="#ffffff" text-anchor="%s" '
                     'dominant-baseline="central" font-family="DroidSans">%d</text>\n'
                     % (nx, y, "start" if col == 0 else "end", pno))
    L.append(' </g>\n')
    L.append('</svg>\n')
    return "".join(L)


# ----------------------------------------------------------------- schematic
def schematic_svg():
    """Two-column rectangle symbol: left = pins 1..10 top->bottom, right =
    pins 20..11 top->bottom (counter clockwise), pin numbers above the lines.

    width/height are given in `in` (1 unit = 1/90 in, i.e. the size the SOP8
    sibling CH32V002J4M6 renders at with its unit-less 150-unit header);
    the chip-name label is font 14 -- clearly larger than the pin labels
    (7), like the 79 vs 35 of the big symbols, so `schem_check` does not
    mistake it for a pin name.
    """
    n = len(PIN_NAMES)
    n_col = n // 2
    BL, BR, BT, BB = 34, 118, 10, 170
    FN = 7
    PIN_PITCH = 16
    H = BB + 14
    L = []
    L.append('<?xml version="1.0" encoding="utf-8"?>\n')
    L.append('<svg xmlns="http://www.w3.org/2000/svg" width="%.4fin" height="%.4fin" '
             'viewBox="0 0 150 %d">\n' % (150 / 90.0, H / 90.0, H))
    L.append(' <g id="schematic">\n')
    L.append('  <rect x="%d" y="%d" width="%d" height="%d" fill="#FFFFFF" stroke="#000000" '
             'stroke-width="1.6"/>\n' % (BL, BT, BR - BL, BB - BT))
    pin_y0 = int(BT + (BB - BT - (n_col - 1) * PIN_PITCH) / 2)
    for i in range(n_col):
        cn, lab, num = i, pin_name(i + 1), i + 1
        y = pin_y0 + i * PIN_PITCH
        L.append('  <line class="pin" id="connector%dpin" connectorname="%s" x1="%d" y1="%d" x2="%d" '
                 'y2="%d" stroke="#787878" stroke-width="1.0"/>\n' % (cn, lab, BL, y, 10, y))
        L.append('  <rect class="terminal" id="connector%dterminal" x="10" y="%d" width="0.0001" '
                 'height="0.0001" fill="none"/>\n' % (cn, y))
        L.append('  <text x="%d" y="%d" font-size="%d" fill="#000000" text-anchor="start" '
                 'font-family="DroidSans">%s</text>\n' % (BL + FN, y + int(FN * 0.35), FN, lab))
        L.append('  <text x="%d" y="%d" font-size="%d" fill="#8C8C8C" text-anchor="middle" '
                 'font-family="DroidSans">%d</text>\n' % ((10 + BL) // 2, y - 3, FN, num))
    for i in range(n_col):
        pno = n - i
        cn, lab = pno - 1, pin_name(pno)
        y = pin_y0 + i * PIN_PITCH
        L.append('  <line class="pin" id="connector%dpin" connectorname="%s" x1="%d" y1="%d" x2="142" '
                 'y2="%d" stroke="#787878" stroke-width="1.0"/>\n' % (cn, lab, BR, y, y))
        L.append('  <rect class="terminal" id="connector%dterminal" x="142" y="%d" width="0.0001" '
                 'height="0.0001" fill="none"/>\n' % (cn, y))
        L.append('  <text x="%d" y="%d" font-size="%d" fill="#000000" text-anchor="end" '
                 'font-family="DroidSans">%s</text>\n' % (BR - FN, y + int(FN * 0.35), FN, lab))
        L.append('  <text x="%d" y="%d" font-size="%d" fill="#8C8C8C" text-anchor="middle" '
                 'font-family="DroidSans">%d</text>\n' % ((BR + 142) // 2, y - 3, FN, pno))
    txc, tyc = (BL + BR) // 2, (BT + BB) // 2
    L.append('  <text x="%d" y="%d" font-size="14" fill="#000000" text-anchor="middle" '
             'font-family="DroidSans" transform="rotate(90 %d %d)">%s</text>\n'
             % (txc, tyc, txc, tyc, SCHEM_NAME))
    L.append(' </g>\n')
    L.append('</svg>\n')
    return "".join(L)


# ----------------------------------------------------------------------- pcb
def _pad_rect(i):
    """(x, y, w, h) of pad i in mm: left column = pins 1..10, right = 20..11."""
    y = pin_y_mm(i) - PAD_W_MM / 2.0
    x = -PAD_CX_MM - PAD_L_MM / 2.0 if i <= PER_SIDE else PAD_CX_MM - PAD_L_MM / 2.0
    return (x, y, PAD_L_MM, PAD_W_MM)


def pcb_svg():
    """TSSOP20 SMD land: pads 1.50 x 0.45 mm, 0.65 mm pitch, 2.15..3.65 mm off
    the centre line.  Plain <rect> only -- NO rx/ry."""
    n = len(PIN_NAMES)
    limx = PAD_CX_MM + PAD_L_MM / 2.0 + 0.35           # 4.00
    limy = max(abs(pin_y_mm(1)), abs(pin_y_mm(PER_SIDE))) + PAD_W_MM / 2.0 + 0.35  # 3.50
    L = []
    L.append('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n')
    L.append('<!-- %s -->\n' % TITLE)
    L.append('<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
             'viewBox="%.2f %.2f %.2f %.2f">\n' % (2 * limx, 2 * limy, -limx, -limy, 2 * limx, 2 * limy))
    L.append('  <g id="silkscreen">\n')
    bw = BODY_W_MM / 2.0
    bl = BODY_L_MM / 2.0
    L.append('   <line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" stroke="#f0f0f0" stroke-width="0.12"/>\n'
             % (-bw, -bl, bw, -bl))
    L.append('   <line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" stroke="#f0f0f0" stroke-width="0.12"/>\n'
             % (-bw, bl, bw, bl))
    L.append('   <circle cx="%.3f" cy="%.3f" r="0.25" fill="#f0f0f0" stroke="none"/>\n'
             % (-bw + 0.30, pin_y_mm(1) + 0.15))
    L.append('  </g>\n')
    L.append('  <g id="copper1">\n')
    for i in range(1, n + 1):
        x, y, w, h = _pad_rect(i)
        L.append('   <rect id="connector%dpad" x="%.3f" y="%.3f" width="%.3f" height="%.3f" '
                 'fill="#F7BD13" stroke="none" connectorname="%s"/>\n'
                 % (i - 1, x, y, w, h, pin_name(i)))
    L.append('   <g id="copper0"/>\n')
    L.append('  </g>\n')
    L.append('</svg>\n')
    return "".join(L)


# ----------------------------------------------------------------------- fzp
def fzp_xml():
    conns = []
    for i in range(1, len(PIN_NAMES) + 1):
        cn, name = i - 1, pin_name(i)
        conns.append(
            '  <connector id="connector%d" name="%s" type="male">\n'
            '   <description>pin %d - %s: %s</description>\n'
            '   <views>\n'
            '    <breadboardView><p layer="breadboard" svgId="connector%dpin"/></breadboardView>\n'
            '    <schematicView><p layer="schematic" svgId="connector%dpin" terminalId="connector%dterminal"/></schematicView>\n'
            '    <pcbView><p layer="copper1" svgId="connector%dpad"/></pcbView>\n'
            '   </views>\n'
            '  </connector>\n'
            % (cn, name, i, name, PIN_ALT.get(name, ""), cn, cn, cn, cn))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="0.9.9b" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>%s</title>\n'
        ' <label>U</label>\n'
        ' <date>2026-12-18</date>\n'
        ' <tags>%s</tags>\n'
        ' <properties>\n'
        '  <property name="family">WCH RISC-V MCU</property>\n'
        '  <property name="chip">%s</property>\n'
        '  <property name="pins">%d</property>\n'
        '  <property name="part number">%s</property>\n'
        '  <property name="package">TSSOP20</property>\n'
        ' </properties>\n'
        ' <description>%s</description>\n'
        ' <views>\n'
        '  <iconView><layers image="icon/%s_icon.svg"><layer layerId="icon"/></layers></iconView>\n'
        '  <breadboardView fliphorizontal="true" flipvertical="true"><layers image="breadboard/%s_breadboard.svg"><layer layerId="breadboard"/></layers></breadboardView>\n'
        '  <schematicView fliphorizontal="true" flipvertical="true"><layers image="schematic/%s_schematic.svg"><layer layerId="schematic"/></layers></schematicView>\n'
        '  <pcbView><layers image="pcb/%s_pcb.svg"><layer layerId="silkscreen"/><layer layerId="copper1"/></layers></pcbView>\n'
        ' </views>\n'
        ' <connectors>\n%s</connectors>\n'
        '</module>\n'
    ) % (PART_ID, TITLE, TAGS, CHIP, len(PIN_NAMES), PART_ID, DESC,
         PART_ID, PART_ID, PART_ID, PART_ID, "".join(conns))


def main():
    files = {
        "svg.icon.%s_icon.svg" % PART_ID: icon_svg(),
        "svg.breadboard.%s_breadboard.svg" % PART_ID: breadboard_svg(),
        "svg.schematic.%s_schematic.svg" % PART_ID: schematic_svg(),
        "svg.pcb.%s_pcb.svg" % PART_ID: pcb_svg(),
        "part.%s.fzp" % PART_ID: fzp_xml(),
    }
    for fn, text in files.items():
        with open(os.path.join(OUT_DIR, fn), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote %-46s %6d bytes" % (fn, len(text.encode("utf-8"))))
    os.makedirs(FZPZ_DIR, exist_ok=True)
    dst = os.path.join(FZPZ_DIR, PART_ID + ".fzpz")
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for fn in sorted(files):
            z.write(os.path.join(OUT_DIR, fn), fn)
    print("wrote %s  (%d bytes)" % (dst, os.path.getsize(dst)))


if __name__ == "__main__":
    main()
