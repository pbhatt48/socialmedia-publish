"""A quiet farm under a frantic ticker: the land never quotes a price. SVG inner markup for a 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"

def build():
    rnd = random.Random(1986)
    out = []
    ground = 330
    # horizon
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # furrows converging to a vanishing point
    vx, vy = 450, ground
    for i in range(-11, 12):
        bx = 450 + i * 70
        x0 = vx + (bx - vx) * 0.0
        op = 0.10 + 0.22 * (1 - abs(i) / 12)
        # clip bottom at y=470, keep within x 60..840
        t = 1.0
        ex, ey = bx, 470
        if ex < 60:
            t = (60 - vx) / (bx - vx); ex, ey = 60, vy + (470 - vy) * t
        if ex > 840:
            t = (840 - vx) / (bx - vx); ex, ey = 840, vy + (470 - vy) * t
        out.append(f'<line x1="{vx}" y1="{vy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{op:.2f}" stroke-width=".9"/>')
    # horizontal field rows (perspective spacing)
    for k in range(1, 8):
        y = ground + 140 * (k / 7) ** 1.8
        out.append(f'<line x1="60" y1="{y:.1f}" x2="840" y2="{y:.1f}" stroke="{GOLD}" stroke-opacity="{0.06 + 0.03*k:.2f}" stroke-width=".8"/>')
    # barn on the left
    bx, bw, bh = 170, 70, 46
    out.append(f'<path d="M{bx},{ground} L{bx},{ground-bh} L{bx+bw/2},{ground-bh-28} L{bx+bw},{ground-bh} L{bx+bw},{ground} Z" '
               f'fill="none" stroke="{GOLD}" stroke-width="1.4" stroke-opacity=".85" stroke-linejoin="round"/>')
    out.append(f'<path d="M{bx+bw/2-12},{ground} L{bx+bw/2-12},{ground-26} L{bx+bw/2+12},{ground-26} L{bx+bw/2+12},{ground} '
               f'M{bx+bw/2-12},{ground-26} L{bx+bw/2+12},{ground} M{bx+bw/2+12},{ground-26} L{bx+bw/2-12},{ground}" '
               f'fill="none" stroke="{GOLD}" stroke-width="1" stroke-opacity=".6"/>')
    # silo
    sx = bx + bw + 14
    out.append(f'<path d="M{sx},{ground} L{sx},{ground-70} A11,11 0 0 1 {sx+22},{ground-70} L{sx+22},{ground}" '
               f'fill="none" stroke="{GOLD}" stroke-width="1.3" stroke-opacity=".75"/>')
    for yy in range(ground - 60, ground, 12):
        out.append(f'<line x1="{sx}" y1="{yy}" x2="{sx+22}" y2="{yy}" stroke="{GOLD}" stroke-opacity=".25" stroke-width=".7"/>')
    # fence on the right
    for i in range(9):
        fx = 560 + i * 30
        out.append(f'<line x1="{fx}" y1="{ground}" x2="{fx}" y2="{ground-20}" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1.2"/>')
    for fy in (ground - 15, ground - 7):
        out.append(f'<line x1="556" y1="{fy}" x2="804" y2="{fy}" stroke="{GOLD}" stroke-opacity=".4" stroke-width=".8"/>')
    # lone tree
    tx = 470
    out.append(f'<path d="M{tx-3},{ground} L{tx-1.5},{ground-34} L{tx+1.5},{ground-34} L{tx+3},{ground} Z" fill="{GOLD}" fill-opacity=".8"/>')
    out.append(f'<circle cx="{tx}" cy="{ground-50}" r="22" fill="none" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1"/>')
    out.append(f'<circle cx="{tx}" cy="{ground-50}" r="14" fill="none" stroke="{GOLD}" stroke-opacity=".25" stroke-width=".8"/>')
    # calm sun, low
    out.append(f'<circle cx="700" cy="230" r="34" fill="url(#glow)"/>')
    out.append(f'<circle cx="700" cy="230" r="16" fill="none" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1"/>')
    # frantic ticker in the sky
    pts = []
    y = 120
    x = 60
    while x <= 840:
        y += rnd.uniform(-22, 22)
        y = max(55, min(185, y))
        pts.append((x, y))
        x += rnd.uniform(5, 11)
    d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".38" stroke-width=".9" fill="none" stroke-linejoin="round"/>')
    lx, ly = pts[-1]
    out.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="2.6" fill="{GOLD}"/>')
    # labels
    out.append(f'<text x="60" y="40" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">QUOTED EVERY SECOND</text>')
    out.append(f'<text x="450" y="500" text-anchor="middle" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">NEVER QUOTED</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
