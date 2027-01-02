# -*- coding: utf-8 -*-
"""MSK12C02 -- SHOUHAN miniature SPDT slide switch (SMD, 7 pads, 8.0 x 2.85 x 1.4 mm).

Source: SHOUHAN MSK12C02 datasheet (LCSC C431540 / C431541).
  * 3 signal pins (SPDT: 1 / 2(common) / 3) + 4 shell tabs (all one metal frame).
  * Pitch: pin3 = -2.25 mm, pin2 = -0.75 mm, pin1 = +2.25 mm (1.5 / 3.0 mm gaps).
  * Signal pads 0.60 x 1.30 mm, row centre +1.889 mm from body centre.
  * Shell tabs: 1.05 x 0.70 mm at x = +-3.672 mm, y = +-1.068 mm.
  * 2 locating pegs: dia 0.85 mm at (+-1.5 mm, 0).
  * The PCB footprint needs two dia 0.9 mm non-plated holes at those peg spots;
    the board generator adds them as HoleModuleID holes (H3/H4).

Only one of the 4 shell pads is exposed as connector3 ("4") in the schematic and
breadboard views -- the frame ties all four together, so wiring that one pin
grounds the whole shell.  Since 2027-01-02 the other three pads are connectors
too (connector4..6, PCB view only) and all four sit in one `<bus id="SHELL">`
(user: "the four corner pads are one bus"), so the PCB knows they are the same
net and only one of them needs copper.
"""
import os
import zipfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_ID = "MSK12C02"
FZPZ = "MSK12C02.fzpz"

CONN = [
    (0, "1", "throw A (pin 1, right signal pad)"),
    (1, "2", "common (pin 2, middle signal pad)"),
    (2, "3", "throw B (pin 3, left signal pad)"),
    (3, "4", "shell / shield tabs (4 pads, tied together)"),
]

# ★ 2027-01-02（用户：「那四个角的脚，是一个 bus 的」）：4 只壳脚 = 同一块导电金属壳
#   ⇒ 4 只都建成 connector ＋ 同一 `<bus id="SHELL">`；**只有 connector3 带原理图/面包板视图**
#   （原理图仍然只有 1 只壳脚，接它一只就等于接了整片壳 ✓），另外 3 只只在 PCB 上，
#   靠 bus 继承同一个网名（同 `ThermalPad-QFN20` 的 EPAD_VIA2..9 那套 ✓）。
SHELL_CONNS = [3, 4, 5, 6]

ICON_LABEL = "SW"
TITLE = "MSK12C02 Slide Switch (SPDT, 7-pad SMD, 8.0x2.85x1.4 mm)"
LABEL = "SW"
PACKAGE = "SMD 8.0x2.85x1.4 mm (SPDT + 4 shell tabs)"
FAMILY = "Slide Switch"

# ---- footprint geometry (mm; canvas 12 x 12, centre 6,6) -------------------
CX = CY = 6.0
BODY_W, BODY_H = 8.0, 2.85
SIG = [("3", -2.25), ("2", -0.75), ("1", 2.25)]
SIG_W, SIG_H = 0.60, 1.30
SIG_Y = 1.889
TAB_X, TAB_Y = 3.672, 1.068
TAB_W, TAB_H = 1.05, 0.70
PEG_X, PEG_D = 1.5, 0.85

SVG_HDR = '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n<!-- MSK12C02 -->\n'


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ----------------------------------------------------------------------- icon
def gen_icon_svg():
    w, h = 12.0, 6.0
    x0, y0 = -w / 2, -h / 2
    L = [SVG_HDR,
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="%.2f %.2f %.2f %.2f">\n' % (w, h, x0, y0, w, h),
         '  <g id="icon">\n',
         '    <rect x="%.3f" y="%.3f" width="%.2f" height="%.2f" fill="#2b2b2b" stroke="none"/>\n'
         % (-BODY_W / 2, -BODY_H / 2, BODY_W, BODY_H),
         '    <rect x="-1.3" y="-0.7" width="2.6" height="1.4" fill="none" stroke="#7a7a7a" stroke-width="0.12"/>\n',
         '    <rect x="-0.65" y="-0.55" width="1.3" height="1.1" fill="#e8e8e8" stroke="none"/>\n',
         '    <text x="0" y="-1.55" font-size="0.85" fill="#d0d0d0" text-anchor="middle" font-family="DroidSans">ON</text>\n',
         '  </g>\n</svg>\n']
    return "".join(L)


# ---------------------------------------------------------------- breadboard
def gen_breadboard_svg():
    """Simple green carrier with a 4-pin 2.54 mm header (1,2,3,4=shell)."""
    U = 39.37                                  # 100 units = 2.54 mm
    bw, bh = 500, 260
    cx, cy = bw / 2.0, 120.0
    pad_r, hole_r = 1.0 * U, 0.485 * U
    L = ['<?xml version="1.0" encoding="utf-8"?>\n',
         '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" '
         'viewBox="0 0 %d %d">\n' % (bw / 100 * 2.54, bh / 100 * 2.54, bw, bh),
         ' <g id="breadboard">\n',
         '  <rect x="15" y="15" width="%d" height="%d" fill="#00aa44" stroke="#00772f" stroke-width="5"/>\n'
         % (bw - 30, bh - 30)]
    L.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#2b2b2b" stroke="none"/>\n'
             % (cx - BODY_W * U / 2, cy - BODY_H * U / 2 - 55, BODY_W * U, BODY_H * U))
    L.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e8e8e8" stroke="none"/>\n'
             % (cx - 0.65 * U, cy - 0.55 * U - 55, 1.3 * U, 1.1 * U))
    xs = [100, 200, 300, 400]
    for cn, x in zip((3, 1, 0, 2), xs):
        y = 215
        L.append('  <circle id="connector%dpin" connectorname="%s" cx="%d" cy="%d" r="%.1f" '
                 'fill="#d4af37" stroke="#8a6d00" stroke-width="4"/>\n'
                 % (cn, esc(CONN[cn][1]), x, y, pad_r))
        L.append('  <circle cx="%d" cy="%d" r="%.1f" fill="#2b2b2b"/>\n' % (x, y, hole_r))
        L.append('  <text x="%d" y="%d" font-size="60" fill="#ffffff" text-anchor="middle" '
                 'font-family="DroidSans">%s</text>\n' % (x, y - 80, esc(CONN[cn][1])))
    L.append(' </g>\n</svg>\n')
    return "".join(L)


# ------------------------------------------------------------------ schematic
def gen_schematic_svg():
    """SPDT switch symbol; same pin geometry as the old SK-12D02VG3 symbol."""
    FN = 35
    L = ['<?xml version="1.0" encoding="utf-8"?>\n',
         '<svg xmlns="http://www.w3.org/2000/svg" width="0.700000in" height="0.370000in" '
         'viewBox="150 180 700 370">\n',
         ' <g id="schematic">\n',
         '  <rect class="interior rect" x="300" y="200" width="400" height="200" '
         'fill="#FFFFFF" stroke="#787878" stroke-width="5"/>\n']
    sig = [(2, "3", 400), (1, "2", 500), (0, "1", 600)]
    for cn, num, x in sig:
        L.append('  <line class="pin" id="connector%dpin" connectorname="%s" '
                 'x1="%d" y1="300" x2="%d" y2="530" stroke="#000000" stroke-width="5"/>\n'
                 % (cn, esc(num), x, x))
        L.append('  <rect class="terminal" id="connector%dterminal" x="%d" y="519" '
                 'width="22" height="22" fill="none" stroke="none"/>\n' % (cn, x - 11))
        L.append('  <text x="%d" y="452" font-size="%d" fill="#000000" '
                 'font-family="DroidSans">%s</text>\n' % (x - 35, FN, esc(num)))
        L.append('  <circle cx="%d" cy="280" r="20" fill="none" stroke="#000000" stroke-width="4"/>\n' % x)
    L.append('  <line class="pin" id="connector3pin" connectorname="4" x1="700" y1="280" '
             'x2="830" y2="280" stroke="#000000" stroke-width="5"/>\n')
    L.append('  <rect class="terminal" id="connector3terminal" x="819" y="269" '
             'width="22" height="22" fill="none" stroke="none"/>\n')
    L.append('  <text x="765" y="268" font-size="%d" fill="#000000" text-anchor="middle" '
             'font-family="DroidSans">4</text>\n' % FN)
    L.append('  <line x1="400" y1="315" x2="500" y2="315" stroke="#000000" stroke-width="5" '
             'stroke-dasharray="14 10"/>\n')
    L.append('  <line x1="500" y1="315" x2="600" y2="315" stroke="#000000" stroke-width="5"/>\n')
    L.append(' </g>\n</svg>\n')
    return "".join(L)


# ------------------------------------------------------------------------ pcb
def gen_pcb_svg():
    """Footprint from the MSK12C02 datasheet recommended PCB layout (mm)."""
    pads, silk = [], []
    for k, (sx, sy) in enumerate([(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]):
        x = CX + sx * TAB_X - TAB_W / 2
        y = CY + sy * TAB_Y - TAB_H / 2
        pads.append('<rect id="connector%dpin" connectorname="4" x="%.3f" y="%.3f" '
                    'width="%.2f" height="%.2f" fill="#F7BD13" stroke="none"/>'
                    % (SHELL_CONNS[k], x, y, TAB_W, TAB_H))
    for num, dx in SIG:
        cn = {"1": 0, "2": 1, "3": 2}[num]
        x = CX + dx - SIG_W / 2
        y = CY + SIG_Y - SIG_H / 2
        pads.append('<rect id="connector%dpin" connectorname="%s" x="%.3f" y="%.3f" '
                    'width="%.2f" height="%.2f" fill="#F7BD13" stroke="none"/>'
                    % (cn, num, x, y, SIG_W, SIG_H))
    hw, hh = BODY_W / 2, BODY_H / 2
    silk.append('<rect x="%.3f" y="%.3f" width="%.2f" height="%.2f" fill="none" '
                'stroke="#f0f0f0" stroke-width="0.1524"/>'
                % (CX - hw, CY - hh, BODY_W, BODY_H))
    silk.append('<rect x="%.3f" y="%.3f" width="2.60" height="1.40" fill="none" '
                'stroke="#f0f0f0" stroke-width="0.1524"/>' % (CX - 1.30, CY - 0.70))
    silk.append('<rect x="%.3f" y="%.3f" width="1.30" height="1.10" fill="none" '
                'stroke="#f0f0f0" stroke-width="0.1524"/>' % (CX - 0.65, CY - 0.55))
    for sx in (-1, 1):
        silk.append('<circle cx="%.3f" cy="%.3f" r="%.3f" fill="none" '
                    'stroke="#f0f0f0" stroke-width="0.12"/>'
                    % (CX + sx * PEG_X, CY, PEG_D / 2.0))
    return (SVG_HDR +
            '<svg xmlns="http://www.w3.org/2000/svg" width="12.0mm" height="12.0mm" '
            'viewBox="0 0 12.0 12.0">\n'
            '  <g id="copper1">\n    <g id="copper0"/>\n'
            '    ' + "\n    ".join(pads) + '\n'
            '  </g>\n'
            '  <g id="silkscreen">\n    ' + "\n    ".join(silk) + '\n  </g>\n'
            '</svg>\n')


# ----------------------------------------------------------------------- .fzp
def gen_fzp():
    conns = []
    for cn, num, desc in CONN:
        conns.append(
            '  <connector id="connector%d" name="%s" type="male">\n'
            '   <description>pin %s = %s</description>\n'
            '   <views>\n'
            '    <breadboardView>\n     <p layer="breadboard" svgId="connector%dpin"/>\n    </breadboardView>\n'
            '    <schematicView>\n     <p layer="schematic" svgId="connector%dpin" terminalId="connector%dterminal"/>\n    </schematicView>\n'
            '    <pcbView>\n     <p layer="copper1" svgId="connector%dpin"/>\n    </pcbView>\n'
            '   </views>\n'
            '  </connector>'
            % (cn, esc(num), esc(num), esc(desc), cn, cn, cn, cn))
    # ★ 2027-01-02：壳的另一半（3 只）—— 只在 PCB 上出现，与 connector3 同一条 <bus id="SHELL">
    for cn in SHELL_CONNS[1:]:
        conns.append(
            '  <connector id="connector%d" name="4" type="male">\n'
            '   <description>shell / shield tab (same metal frame as connector3)</description>\n'
            '   <views>\n'
            '    <pcbView>\n     <p layer="copper1" svgId="connector%dpin"/>\n    </pcbView>\n'
            '   </views>\n'
            '  </connector>' % (cn, cn))
    shell_members = "".join('   <nodeMember connectorId="connector%d"/>\n' % k
                            for k in SHELL_CONNS)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<module fritzingVersion="1.0.3" moduleId="%s">\n'
            ' <version>1</version>\n <date>2026-12-28</date>\n'
            ' <label>%s</label>\n <author>Shi Jinghai</author>\n'
            ' <title>%s</title>\n <tags>\n  <tag>MSK12C02</tag>\n  <tag>slide switch</tag>\n'
            '  <tag>switch</tag>\n  <tag>SMD</tag>\n  <tag>SPDT</tag>\n  <tag>SHOUHAN</tag>\n </tags>\n'
            ' <properties>\n  <property name="package">%s</property>\n'
            '  <property name="family">%s</property>\n'
            '  <property name="pins">7</property>\n'
            '  <property name="ratings">50mA / 12V DC</property>\n </properties>\n'
            ' <views>\n'
            '  <breadboardView>\n   <layers image="breadboard/%s_breadboard.svg">\n'
            '    <layer layerId="breadboard"/>\n   </layers>\n  </breadboardView>\n'
            '  <schematicView>\n   <layers image="schematic/%s_schematic.svg">\n'
            '    <layer layerId="schematic"/>\n   </layers>\n  </schematicView>\n'
            '  <pcbView>\n   <layers image="pcb/%s_pcb.svg">\n'
            '    <layer layerId="copper1"/>\n    <layer layerId="silkscreen"/>\n   </layers>\n  </pcbView>\n'
            '  <iconView>\n   <layers image="icon/%s_icon.svg">\n'
            '    <layer layerId="icon"/>\n   </layers>\n  </iconView>\n'
            ' </views>\n <buses>\n  <bus id="SHELL">\n%s  </bus>\n </buses>\n'
            ' <connectors>\n%s\n </connectors>\n</module>\n'
            % (PART_ID, LABEL, TITLE, PACKAGE, FAMILY, PART_ID, PART_ID, PART_ID, PART_ID,
               shell_members, "\n".join(conns)))


def main():
    files = {
        "icon": gen_icon_svg(),
        "breadboard": gen_breadboard_svg(),
        "schematic": gen_schematic_svg(),
        "pcb": gen_pcb_svg(),
    }
    for view, content in files.items():
        name = "svg.%s.%s_%s.svg" % (view, PART_ID, view)
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("wrote", name)
    fzp_name = "part.%s.fzp" % PART_ID
    with open(os.path.join(OUT_DIR, fzp_name), "w", encoding="utf-8", newline="\n") as f:
        f.write(gen_fzp())
    print("wrote", fzp_name)
    fzpz_dir = os.path.abspath(os.path.join(OUT_DIR, "..", "..", "fzpz"))
    os.makedirs(fzpz_dir, exist_ok=True)
    fzpz_path = os.path.join(fzpz_dir, FZPZ)
    with zipfile.ZipFile(fzpz_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(os.path.join(OUT_DIR, fzp_name), arcname=fzp_name)
        for view in ("icon", "breadboard", "schematic", "pcb"):
            name = "svg.%s.%s_%s.svg" % (view, PART_ID, view)
            z.write(os.path.join(OUT_DIR, name), arcname=name)
    print("wrote", fzpz_path)


if __name__ == "__main__":
    main()
