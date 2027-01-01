# -*- coding: utf-8 -*-
"""Generate a complete Fritzing part for the NFC sensing coil.

Produces the four view SVGs + .fzp manifest + .fzpz package so the coil
can be dropped into the Fritzing part library and used in breadboard /
schematic / PCB views (2 connectors: inner end, outer end).

Files are written next to this script.

Connector layout:
    connector0 = coil inner end  (start of the innermost turn)
    connector1 = coil outer end  (end of the outermost turn)
    Breadboard and PCB pads are identical: r = 3.30 / 10.70 (pitch 7.40),
    through-hole OD 1.6 mm / drill 0.6 mm.
"""

import math
import os
import zipfile

# ---- coil geometry (must match gen_coil.py) ----
OUTER_R = 10.0      # mm
INNER_R = 4.0       # mm
TURNS = 6
TRACE_W = 0.2       # mm
PAD_R = 0.5         # mm
# single-coil breadboard/PCB artwork uses the array-safe outer radius
ARRAY_OUTER_R = 9.5  # mm (OD 19)

# ---- part identity (overridable by a sibling generator, e.g. the big-bore
# variant in ../NFC-Coil-6T-I10p6) ----
PART_NUMBER = "NFC-Coil-20-6T"
OUTER_D_MM = 20
INNER_D_MM = 8
TITLE = "NFC Coil"
DESC = "13.56 MHz NFC sensing coil (PCB spiral, 20 mm OD, 6 turns)"
# 0 = derive from OUTER_R (OUTER_R*2 + 4); a variant with pads outside the
# spiral needs its own, bigger canvas.
CANVAS_MM = 0.0
# half-angle (deg) of the silkscreen circle to leave out around SILK_GAP_AT
# where a pad sits (0 = draw the circle unbroken, the 2026-08 part)
SILK_GAP_DEG = 0.0
SILK_GAP_AT = 0.0
# 2027-01-02：螺旋的**末端极角**（deg，0 = 收在 +x 射线上，原来的件）。
#   变体的外盘不在 +x 射线上时，把它设成**外盘的极角** ⇒ 外端那根引出线变成**径向**的
#   ⇒ 与末端切线成直角 ✓（不设的话引出线是根斜弦，跟切线夹成 **30° 的锐角** ✗ ——
#   大孔径变体 `NFC-Coil-6T-I10p6` 就是这么被用户看出来的）。
SPIRAL_END_DEG = 0.0

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "NFC_Coil_20mm_6T_0p2_1"

def names(pid=None):
    """All per-part identifiers, derived from PART_ID (a sibling generator can
    override PART_ID and still get consistent file names)."""
    pid = PART_ID if pid is None else pid
    return dict(
        # View SVG filenames (Fritzing convention inside fzpz: flat svg.* files)
        pcb="svg.pcb.%s_pcb.svg" % pid,
        schem="svg.schematic.%s_schematic.svg" % pid,
        bb="svg.breadboard.%s_breadboard.svg" % pid,
        icon="svg.icon.%s_icon.svg" % pid,
        fzp="part.%s.fzp" % pid,
        # Standard Fritzing .fzp references images by SUBDIRECTORY path
        # (icon/, breadboard/, schematic/, pcb/) even though the zip stores
        # them as flat svg.* files. Fritzing relocates them on import.
        icon_ref="icon/%s_icon.svg" % pid,
        bb_ref="breadboard/%s_breadboard.svg" % pid,
        schem_ref="schematic/%s_schematic.svg" % pid,
        pcb_ref="pcb/%s_pcb.svg" % pid,
    )


_N = names()
PCB_SVG, SCHEM_SVG, BB_SVG, ICON_SVG = _N["pcb"], _N["schem"], _N["bb"], _N["icon"]
FZP = _N["fzp"]
FZPZ = "NFC-Coil.fzpz"
ICON_REF, BB_REF, SCHEM_REF, PCB_REF = (_N["icon_ref"], _N["bb_ref"],
                                        _N["schem_ref"], _N["pcb_ref"])


def spiral_centerline(outer_r=OUTER_R):
    a = (outer_r - INNER_R) / (2.0 * math.pi * TURNS)
    n = int(TURNS * 120)
    theta_end = 2.0 * math.pi * TURNS + math.radians(SPIRAL_END_DEG)
    pts = []
    for i in range(n + 1):
        theta = theta_end * i / n
        r = INNER_R + a * theta
        pts.append((r * math.cos(theta), r * math.sin(theta)))
    return pts


def lead_out(pad, end, r0):
    """`pad` 圆心 → `end` 那条引出线的**起点**：落在离 pad 圆心 `r0` 处 ✓

    ★ 2027-01-02：`r0` = **钻孔半径 + 线宽的一半**（圆头端帽正好切在孔边上 ✓）——
      原来从 pad **圆心**画起 ✗ ⇒ 孔里横着一道铜 ✗（用户在 PCB 视图里看到的「缺了一块」就是它；
      钻孔当然会把它钻掉，但**画出来的铜不该进孔** ✓）。
    """
    dx, dy = end[0] - pad[0], end[1] - pad[1]
    L = math.hypot(dx, dy)
    return (pad[0] + dx / L * r0, pad[1] + dy / L * r0)


def ribbon_path(outer_r=OUTER_R):
    pts = spiral_centerline(outer_r)
    half = TRACE_W / 2.0
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == len(pts) - 1:
            dx, dy = x - pts[-2][0], y - pts[-2][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(dx, dy)
        tx, ty = dx / L, dy / L
        nx, ny = -ty, tx
        left.append((x + nx * half, y + ny * half))
        right.append((x - nx * half, y - ny * half))
    d = ["M %.3f %.3f" % left[0]]
    d += ["L %.3f %.3f" % p for p in left[1:]]
    d += ["L %.3f %.3f" % p for p in reversed(right)]
    d.append("Z")
    return " ".join(d), pts


# ---------------------------------------------------------------- PCB view
def pcb_svg():
    """Spiral coil as a TOP-LAYER (single-sided) PCB part.

    Layer structure:
      <g id="copper1">            <- top: the sensing spiral ONLY
        ...spiral + end stubs...
        <g id="copper0">          <- nested: the two ends are through-hole
          ...connector pins, each id ONCE...
        </g>
      </g>

    The spiral must live on copper1 only: the layout plan requires the back
    side under the coil (phi20 circle) to be copper-free, otherwise it
    attenuates the 13.56 MHz sensing field.  Only the two END PADS are
    through-hole (copper0 nested inside copper1, each connector id once) so
    Fritzing still drills the two vias that take the coil ends down to the
    bottom-layer circuit.

    The spiral is a chain of STROKED <line> elements (stroke-width = TRACE_W),
    NOT a filled <path>: Fritzing writes one round-aperture stroke per <line>
    at exactly the given width (gerber '%ADDnnC,0.007874*%' = 0.200 mm), while
    a filled path cannot be expressed as an aperture and gets rasterised into
    thousands of 1 mil scan-lines (dirty copper + unusable paste stencil).

    viewBox -12 -12 24 24 (24x24 mm), same as breadboard view.
    """
    pts = spiral_centerline(OUTER_R)
    p_in = pts[0]      # inner end at r=INNER_R -> connector0
    p_out = pts[-1]    # outer end at r=OUTER_R -> connector1
    size = CANVAS_MM or (OUTER_R * 2 + 4)
    # pads sit at the module-level INNER_PAD / OUTER_PAD (away from the
    # neighbouring spiral turns); short copper stubs keep contact with the
    # coil ends.
    ring_r = (PAD_OD + PAD_HOLE) / 4.0     # pad centreline radius
    ring_w = (PAD_OD - PAD_HOLE) / 2.0     # copper ring width
    s = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'width="%dmm" height="%dmm" viewBox="%d %d %d %d">\n'
        % (size, size, -size / 2, -size / 2, size, size)
    )
    # copper1 (top layer) carries the spiral; copper0 nested inside it holds
    # only the two end pads (through-hole).
    s += '  <g id="copper1">\n'
    for i in range(len(pts) - 1):
        s += ('    <line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" '
              'stroke="#f7bf13" stroke-width="%.2f" stroke-linecap="round" '
              'fill="none"/>\n'
              % (pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], TRACE_W))
    # connection stubs from the coil ends to the displaced pads
    # ★ 起点落在**钻孔边缘**（`PAD_HOLE/2`）—— 别从 pad 圆心画起 ✗（那道铜会横在孔里 ✗）
    s0 = lead_out(INNER_PAD, p_in, PAD_HOLE / 2.0 + TRACE_W / 2.0)
    s1 = lead_out(OUTER_PAD, p_out, PAD_HOLE / 2.0 + TRACE_W / 2.0)
    s += ('    <line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" '
          'stroke="#f7bf13" stroke-width="%.2f" stroke-linecap="round" fill="none"/>\n'
          % (s0[0], s0[1], p_in[0], p_in[1], TRACE_W))
    s += ('    <line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" '
          'stroke="#f7bf13" stroke-width="%.2f" stroke-linecap="round" fill="none"/>\n'
          % (p_out[0], p_out[1], s1[0], s1[1], TRACE_W))
    # through-hole pads, each id appears ONCE
    s += '    <g id="copper0">\n'
    s += ('      <circle cx="%.3f" cy="%.3f" r="%g" id="connector0pin" fill="none" '
          'stroke="#f7bf13" stroke-width="%g"/>\n' % (INNER_PAD + (ring_r, ring_w)))
    s += ('      <circle cx="%.3f" cy="%.3f" r="%g" id="connector1pin" fill="none" '
          'stroke="#f7bf13" stroke-width="%g"/>\n' % (OUTER_PAD + (ring_r, ring_w)))
    s += '    </g>\n'
    s += '  </g>\n'
    # silkscreen: dashed outline circle, drawn as a chain of <line> arcs.
    # A stroked <circle stroke-dasharray> is rasterised by Fritzing into 1 mil
    # scan-lines, while <line> elements come out as round-aperture strokes.
    # Same pattern as before: r = OUTER_R + 0.8, dash 1.0 mm / gap 0.6 mm.
    s += '  <g id="silkscreen">\n'
    silk_r = OUTER_R + 0.8
    silk_w = 0.2
    dash, gap = 1.0, 0.6
    period = dash + gap
    circ = 2.0 * math.pi * silk_r
    for k in range(int(circ / period)):
        a0 = 2.0 * math.pi * (k * period) / circ
        a1 = 2.0 * math.pi * (k * period + dash) / circ
        segs = max(2, int(math.ceil(dash / 0.15)))
        for j in range(segs):
            t0 = a0 + (a1 - a0) * j / segs
            t1 = a0 + (a1 - a0) * (j + 1) / segs
            if SILK_GAP_DEG:
                tm = 0.5 * (t0 + t1) % (2.0 * math.pi)
                _d = abs(tm - math.radians(SILK_GAP_AT) % (2.0 * math.pi))
                if min(_d, 2.0 * math.pi - _d) < math.radians(SILK_GAP_DEG):
                    continue          # leave the silk off the pad at SILK_GAP_AT
            s += ('    <line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" '
                  'stroke="#ffffff" stroke-width="%.1f" fill="none"/>\n'
                  % (silk_r * math.cos(t0), silk_r * math.sin(t0),
                     silk_r * math.cos(t1), silk_r * math.sin(t1), silk_w))
    s += '  </g>\n'
    s += "</svg>\n"
    return s


# ---------------------------------------------------------- schematic view
def schematic_svg():
    """Standard inductor / sensing-coil symbol.

    This is the exact SVG used by Fritzing's built-in inductor part
    (svg/core/schematic/inductor.svg): a vertical coil of arcs with a
    pin line + terminal at top (connector0) and bottom (connector1).
    Using the official symbol guarantees a standard, wireable schematic.
    """
    return (
        "<?xml version='1.0' encoding='UTF-8' standalone='no'?>\n"
        "<!-- NFC sensing coil (standard inductor symbol) -->\n"
        "<svg xmlns:svg='http://www.w3.org/2000/svg' xmlns='http://www.w3.org/2000/svg' "
        "version='1.2' baseProfile='tiny' x='0in' y='0in' width='0.06in' height='0.609722in' "
        "viewBox='0 0 1.524 15.4869' >\n"
        "<g id='schematic'>\n"
        "<path class='other' fill='none' d='M0.127,2.66347 A1.27,1.27 0 0 1 1.397,3.93347' stroke-width='0.254' stroke='#000000' />\n"
        "<path class='other' fill='none' d='M0.127,5.20347 A1.27,1.27 0 0 0 1.397,3.93347' stroke-width='0.254' stroke='#000000' />\n"
        "<path class='other' fill='none' d='M0.127,5.20347 A1.27,1.27 0 0 1 1.397,6.47347' stroke-width='0.254' stroke='#000000' />\n"
        "<path class='other' fill='none' d='M0.127,7.74347 A1.27,1.27 0 0 0 1.397,6.47347' stroke-width='0.254' stroke='#000000' />\n"
        "<path class='other' fill='none' d='M0.127,7.74347 A1.27,1.27 0 0 1 1.397,9.01347' stroke-width='0.254' stroke='#000000' />\n"
        "<path class='other' fill='none' d='M0.127,10.2835 A1.27,1.27 0 0 0 1.397,9.01347' stroke-width='0.254' stroke='#000000' />\n"
        "<path class='other' fill='none' d='M0.127,10.2835 A1.27,1.27 0 0 1 1.397,11.5535' stroke-width='0.254' stroke='#000000' />\n"
        "<path class='other' fill='none' d='M0.127,12.8235 A1.27,1.27 0 0 0 1.397,11.5535' stroke-width='0.254' stroke='#000000' />\n"
        "<line class='pin' id='connector0pin' connectorname='1' x1='0.127' y1='0.123472' x2='0.127' y2='2.66347' stroke='#787878' stroke-width='0.246944' stroke-linecap='round'/>\n"
        "<rect class='terminal' id='connector0terminal' x='0.127' y='0.123472' width='0.0001' height='0.0001' stroke='none' stroke-width='0' fill='none'/>\n"
        "<line class='pin' id='connector1pin' connectorname='2' x1='0.127' y1='15.3635' x2='0.127' y2='12.8235' stroke='#787878' stroke-width='0.246944' stroke-linecap='round'/>\n"
        "<rect class='terminal' id='connector1terminal' x='0.127' y='15.3635' width='0.0001' height='0.0001' stroke='none' stroke-width='0' fill='none'/>\n"
        "</g>\n"
        "</svg>\n"
    )


# --------------------------------------------------------- board artwork
# ONE source for the breadboard view AND the icon view (user 2026-11-06:
# "icon 改成与面包板一致") -- the icon is literally the breadboard picture
# scaled onto the 32-unit icon canvas, so the two can never drift apart.
BB_CANVAS_MM = 26.0      # breadboard canvas: 26 x 26 mm, viewBox "-1 -1 26 26"
BB_BOARD_MM = 24.0       # green board square in the breadboard/icon view
INNER_PAD = (3.30, 0.0)      # pad centre, mm, in the coil-centred frame
OUTER_PAD = (10.70, 0.0)     # pitch 7.40 mm (a variant may move the pads)
PAD_OD = 1.6                 # same as the PCB view
PAD_HOLE = 0.6               # same as the PCB view


def board_artwork(pin_ids=True):
    """Content of <g id="breadboard">, in breadboard coordinates.

    Square 24 x 24 mm green board (0..24), phi20 spiral centred at (12,12),
    two through-hole pads on the coil ends (inner r=3.30, outer r=10.70).
    `pin_ids=False` is for the icon view: same picture, but without the
    connector ids (the icon view must not carry unreferenced connectors).
    """
    d, pts = ribbon_path(OUTER_R)          # phi20, same as the PCB view
    ring_r = (PAD_OD + PAD_HOLE) / 4.0     # 0.55 = circle radius ...
    ring_w = (PAD_OD - PAD_HOLE) / 2.0     # 0.50 = stroke width
    hole_r = PAD_HOLE / 2.0

    s = ('    <rect x="0" y="0" width="%g" height="%g" rx="1.5" ry="1.5" fill="#2f7d32" '
         'stroke="#1d4d1f" stroke-width="0.6"/>\n' % (BB_BOARD_MM, BB_BOARD_MM))
    # golden spiral phi20 (OUTER_R), centered, NOT scaled — same as the PCB view
    s += '    <g transform="translate(%g %g)">\n' % (BB_BOARD_MM / 2.0, BB_BOARD_MM / 2.0)
    s += '      <path d="%s" fill="#f7bf13" stroke="none"/>\n' % d
    # copper stubs from the coil ends to the two through-hole pads
    # (zero coordinates keep the historical `y="0"` spelling; ★ 2027-01-02：末端 y
    #  不许再写死 0 —— 变体把螺旋末端挪到外盘极角（SPIRAL_END_DEG）后 y ≠ 0 ✓)
    nz = lambda v: ("%.2f" % v) if v else "0"
    s += ('      <line x1="%s" y1="%s" x2="%.2f" y2="%s" stroke="#f7bf13" '
          'stroke-width="%.1f"/>\n' % (nz(INNER_PAD[0]), nz(INNER_PAD[1]),
                                       pts[0][0], nz(pts[0][1]), TRACE_W))
    s += ('      <line x1="%.2f" y1="%s" x2="%s" y2="%s" stroke="#f7bf13" '
          'stroke-width="%.1f"/>\n' % (pts[-1][0], nz(pts[-1][1]),
                                       nz(OUTER_PAD[0]), nz(OUTER_PAD[1]), TRACE_W))
    # through-hole pads: gold ring + drilled hole (id on the ring only)
    for cid, cxy in (("connector0pin", INNER_PAD),
                     ("connector1pin", OUTER_PAD)):
        pid = (' id="%s"' % cid) if pin_ids else ''
        s += ('      <circle cx="%s" cy="%s" r="%.2f" fill="none" stroke="#f7bf13" '
              'stroke-width="%.2f"%s/>\n' % (nz(cxy[0]), nz(cxy[1]), ring_r, ring_w, pid))
        s += ('      <circle cx="%s" cy="%s" r="%.2f" fill="#1d1d1d"/>\n'
              % (nz(cxy[0]), nz(cxy[1]), hole_r))
    s += '    </g>\n'
    return s


# --------------------------------------------------------- breadboard view
def breadboard_svg():
    """Realistic planar PCB spiral coil for the breadboard view.

    Pin placement follows the REAL board and the PCB view: the two pins
    sit at the coil's two ends, both on the +x axis (12 o'clock = 3 o'clock
    direction of the spiral), so

        connector0 = inner end  (start of the innermost turn)
        connector1 = outer end  (end of the outermost turn)

    The spiral itself is the SAME spiral as the PCB view (OUTER_R = 10.0,
    i.e. the phi20 given by the part properties), not the phi19 array-safe
    radius, so the two views can be overlaid one-to-one.  The two
    through-hole pads are identical too (user 2026-11-06):

        inner r = 3.30, outer r = 10.70  ->  pitch 7.40 mm
        pad OD 1.6 mm, drill 0.6 mm      (r = 0.55, stroke-width = 0.5)

    Board: 24 x 24 mm square (x = 0..24, y = 0..24) inside a 26 x 26 mm
    canvas.  The coil (phi20) spans 2.0..22.0; the outer pad reaches
    x = 23.50, i.e. 0.50 mm inside the board edge.  No board edge lands on
    a breadboard hole line relative to the two pin columns/row, so it does
    not block the holes around it.

    The drawing itself comes from board_artwork(), which the icon view uses
    too (scaled), so both pictures are always the same picture.
    """
    s = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'width="26mm" height="26mm" viewBox="-1 -1 26 26">\n'
    )
    s += '  <g id="breadboard">\n'
    s += board_artwork()
    s += '  </g>\n'
    s += "</svg>\n"
    return s


# ---------------------------------------------------------------- icon view
def icon_svg():
    """32x32 icon: the breadboard picture, scaled 32/26 onto the icon canvas.

    User 2026-11-06: "icon 改成与面包板一致" -- square 24x24 board, phi20
    spiral and the two through-hole pads, identical to the breadboard view,
    only smaller.  The 26 mm breadboard canvas (viewBox -1..25) maps onto
    the 0..32 icon canvas:  x_icon = (x_bb + 1) * 32 / 26.
    """
    k = 32.0 / BB_CANVAS_MM
    s = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n'
    )
    s += '  <g id="breadboard" transform="translate(%.6f %.6f) scale(%.6f)">\n' % (k, k, k)
    s += board_artwork(pin_ids=False)
    s += '  </g>\n'
    s += "</svg>\n"
    return s


# ------------------------------------------------------------------ .fzp
def fzp_xml():
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<module fritzingVersion="0.9.9b" moduleId="%s">\n'
        ' <version>1</version>\n'
        ' <author>Shi Jinghai</author>\n'
        ' <title>%s</title>\n'
        ' <label>L</label>\n'
        ' <date>2026-08-24</date>\n'
        ' <tags><tag>coil</tag><tag>inductor</tag><tag>nfc</tag><tag>sensor</tag></tags>\n'
        ' <properties>\n'
        '  <property name="family">coil</property>\n'
        '  <property name="type">PCB spiral</property>\n'
        '  <property name="part number">%s</property>\n'
        '  <property name="package">PCB</property>\n'
        '  <property name="outer diameter (mm)">%g</property>\n'
        '  <property name="inner diameter (mm)">%g</property>\n'
        '  <property name="turns">%d</property>\n'
        ' </properties>\n'
        ' <description>%s</description>\n'
        ' <views>\n'
        '  <iconView>\n'
        '   <layers image="%s">\n'
        '    <layer layerId="icon"/>\n'
        '   </layers>\n'
        '  </iconView>\n'
        '  <breadboardView fliphorizontal="true" flipvertical="true">\n'
        '   <layers image="%s">\n'
        '    <layer layerId="breadboard"/>\n'
        '   </layers>\n'
        '  </breadboardView>\n'
        '  <schematicView>\n'
        '   <layers image="%s">\n'
        '    <layer layerId="schematic"/>\n'
        '   </layers>\n'
        '  </schematicView>\n'
        '  <pcbView>\n'
        '   <layers image="%s">\n'
        '    <layer layerId="silkscreen"/>\n'
        '    <layer layerId="copper0"/>\n'
        '    <layer layerId="copper1"/>\n'
        '   </layers>\n'
        '  </pcbView>\n'
        ' </views>\n'
        ' <connectors>\n'
        '  <connector id="connector0" name="inner" type="male">\n'
        '   <description>Coil inner end</description>\n'
        '   <views>\n'
        '    <breadboardView><p layer="breadboard" svgId="connector0pin"/></breadboardView>\n'
        '    <schematicView><p layer="schematic" svgId="connector0pin" terminalId="connector0terminal"/></schematicView>\n'
        '    <pcbView>\n'
        '     <p layer="copper0" svgId="connector0pin"/>\n'
        '     <p layer="copper1" svgId="connector0pin"/>\n'
        '    </pcbView>\n'
        '   </views>\n'
        '  </connector>\n'
        '  <connector id="connector1" name="outer" type="male">\n'
        '   <description>Coil outer end</description>\n'
        '   <views>\n'
        '    <breadboardView><p layer="breadboard" svgId="connector1pin"/></breadboardView>\n'
        '    <schematicView><p layer="schematic" svgId="connector1pin" terminalId="connector1terminal"/></schematicView>\n'
        '    <pcbView>\n'
        '     <p layer="copper0" svgId="connector1pin"/>\n'
        '     <p layer="copper1" svgId="connector1pin"/>\n'
        '    </pcbView>\n'
        '   </views>\n'
        '  </connector>\n'
        ' </connectors>\n'
        '</module>\n'
    ) % (PART_ID, TITLE, PART_NUMBER, OUTER_D_MM, INNER_D_MM, TURNS, DESC,
         names()["icon_ref"], names()["bb_ref"], names()["schem_ref"],
         names()["pcb_ref"])


def main():
    nm = names()
    files = {
        nm["pcb"]: pcb_svg(),
        nm["schem"]: schematic_svg(),
        nm["bb"]: breadboard_svg(),
        nm["icon"]: icon_svg(),
        nm["fzp"]: fzp_xml(),
    }
    for name, content in files.items():
        # ★ 2027-01-02：`newline="\n"` —— 不加的话 Windows 上写成 CRLF ✗ ⇒
        #   `run_checks` G4 会说「zip 载荷不是 LF」✗（换平台解出来与 svg/ 不一致）
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("wrote", name)

    # .fzpz goes to the repo-level fzpz/ directory (../fzpz from the part
    # folder), matching where every other packaged part lives.
    fzpz_dir = os.path.abspath(os.path.join(OUT_DIR, "..", "..", "fzpz"))
    os.makedirs(fzpz_dir, exist_ok=True)
    fzpz_path = os.path.join(fzpz_dir, FZPZ)
    with zipfile.ZipFile(fzpz_path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in files:
            zi = zipfile.ZipInfo(name, date_time=(2027, 1, 2, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, files[name].encode("utf-8"))
    print("wrote", fzpz_path)


if __name__ == "__main__":
    main()
