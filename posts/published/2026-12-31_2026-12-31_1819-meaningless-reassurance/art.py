"""Gloom and cheer: the same business bought under storm clouds vs. under sunshine.
The price paid (dashed drop to the ground) is far higher when the commentary is upbeat."""
import math

GOLD = "#c9a96a"
MUTED = "#8a8578"


def build():
    out = []
    ground = 420
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')

    # price path: falls into a trough of gloom, climbs to a peak of cheer
    pts = [(70, 250), (150, 270), (210, 320), (260, 352), (300, 362), (340, 350),
           (400, 300), (470, 240), (540, 190), (600, 160), (640, 152), (680, 160), (760, 200), (830, 215)]
    d = f"M{pts[0][0]},{pts[0][1]}"
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        cx = (x0 + x1) / 2
        d += f" C{cx},{y0} {cx},{y1} {x1},{y1}"
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.8" fill="none" stroke-linecap="round"/>')
    # faint echo of the path below
    out.append(f'<path d="{d}" transform="translate(0,14)" stroke="{GOLD}" stroke-opacity=".18" stroke-width="1" fill="none"/>')

    # storm cloud over the trough
    tx, ty = 300, 362
    cy = 120
    b = cy + 30
    cloud = (f'M{tx-90},{b} C{tx-120},{b} {tx-118},{b-34} {tx-86},{b-34} '
             f'C{tx-84},{b-62} {tx-40},{b-70} {tx-24},{b-50} '
             f'C{tx-10},{b-82} {tx+46},{b-80} {tx+52},{b-44} '
             f'C{tx+86},{b-52} {tx+112},{b-20} {tx+88},{b} Z')
    out.append(f'<path d="{cloud}" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1.3" fill="none" stroke-linejoin="round"/>')
    for i, x in enumerate(range(tx - 86, tx + 90, 16)):
        y0 = cy + 44 + (i % 3) * 8
        ln = 26 + (i % 2) * 14
        out.append(f'<line x1="{x}" y1="{y0}" x2="{x-8}" y2="{y0+ln}" stroke="{GOLD}" '
                   f'stroke-opacity="{.22 + (i % 3) * .08:.2f}" stroke-width="1"/>')

    # sun over the peak
    px, py = 640, 152
    sx, sy = 640, 62
    out.append(f'<circle cx="{sx}" cy="{sy}" r="60" fill="url(#glow)"/>')
    out.append(f'<circle cx="{sx}" cy="{sy}" r="20" stroke="{GOLD}" stroke-width="1.4" fill="{GOLD}" fill-opacity=".18"/>')
    for k in range(12):
        a = k * math.pi / 6
        r1, r2 = 28, 40 if k % 2 == 0 else 34
        out.append(f'<line x1="{sx + r1*math.cos(a):.1f}" y1="{sy + r1*math.sin(a):.1f}" '
                   f'x2="{sx + r2*math.cos(a):.1f}" y2="{sy + r2*math.sin(a):.1f}" stroke="{GOLD}" '
                   f'stroke-opacity=".6" stroke-width="1.1" stroke-linecap="round"/>')

    # price paid: dashed drops to the ground, with markers
    for x, y, lab, op in ((tx, ty, "GLOOM", .5), (px, py, "CHEER", .5)):
        out.append(f'<line x1="{x}" y1="{y+6}" x2="{x}" y2="{ground}" stroke="{GOLD}" stroke-opacity="{op}" '
                   f'stroke-width="1" stroke-dasharray="2 6"/>')
        out.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{GOLD}"/>')
        out.append(f'<circle cx="{x}" cy="{y}" r="11" stroke="{GOLD}" stroke-opacity=".35" fill="none"/>')
        out.append(f'<line x1="{x}" y1="{ground+6}" x2="{x}" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
        out.append(f'<text x="{x}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="{MUTED}">{lab}</text>')

    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".4"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
