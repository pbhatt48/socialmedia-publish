"""Delegation: a business on the horizon, watched through a lens (supervision) and held by a key (trust)."""
import math

GOLD = "#c9a96a"

def line(x1, y1, x2, y2, a=0.8, w=1.2):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD}" '
            f'stroke-opacity="{a:.2f}" stroke-width="{w:.2f}" stroke-linecap="round"/>')

def build():
    out = []
    g = 400
    out.append(line(40, g, 860, g, .45, 1))
    # the business: a small works with sawtooth roof and chimney
    bx, bw, bh = 370, 160, 90
    out.append(f'<path d="M{bx},{g} V{g-bh} l26,-26 v26 l26,-26 v26 l26,-26 v26 l26,-26 v26 l26,-26 v26 l30,0 V{g}" '
               f'stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.6" fill="none" stroke-linejoin="round"/>')
    out.append(f'<rect x="{bx+bw-28}" y="{g-bh-70}" width="14" height="44" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.3" fill="none"/>')
    for i, (dx, dy, r) in enumerate([(4, -84, 7), (14, -100, 10), (30, -120, 13)]):
        out.append(f'<circle cx="{bx+bw-21+dx}" cy="{g-bh+dy-6}" r="{r}" stroke="{GOLD}" stroke-opacity="{.4-i*.1:.2f}" stroke-width="1" fill="none"/>')
    for i in range(4):
        wx = bx + 16 + i * 34
        out.append(f'<rect x="{wx}" y="{g-58}" width="18" height="22" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1" fill="{GOLD}" fill-opacity="{.08+i*.05:.2f}"/>')
    out.append(f'<rect x="{bx+66}" y="{g-30}" width="26" height="30" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.2" fill="none"/>')
    # supervision: magnifying lens on the left, aimed at the works
    lx, ly, lr = 230, 230, 62
    out.append(f'<circle cx="{lx}" cy="{ly}" r="{lr+40}" fill="url(#glow)"/>')
    out.append(f'<circle cx="{lx}" cy="{ly}" r="{lr}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="2.2" fill="none"/>')
    out.append(f'<circle cx="{lx}" cy="{ly}" r="{lr-8}" stroke="{GOLD}" stroke-opacity=".3" stroke-width="1" fill="none"/>')
    out.append(f'<path d="M{lx-34},{ly-22} A40,40 0 0 1 {lx-6},{ly-42}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1.4" fill="none" stroke-linecap="round"/>')
    a = math.radians(225)
    hx1, hy1 = lx + (lr + 2) * math.cos(a), ly - (lr + 2) * math.sin(a)
    out.append(line(hx1, hy1, hx1 - 52, hy1 + 52, .9, 7))
    # sight lines from lens to the works
    out.append(f'<path d="M{lx+lr},{ly+10} L{bx},{g-bh}" stroke="{GOLD}" stroke-opacity=".3" stroke-dasharray="2 6" stroke-width="1.1" fill="none"/>')
    out.append(f'<path d="M{lx+lr-14},{ly+38} L{bx},{g-20}" stroke="{GOLD}" stroke-opacity=".22" stroke-dasharray="2 6" stroke-width="1.1" fill="none"/>')
    # trust: a key on the right
    kx, ky = 690, 200
    out.append(f'<circle cx="{kx}" cy="{ky}" r="90" fill="url(#glow)"/>')
    out.append(f'<circle cx="{kx}" cy="{ky}" r="30" stroke="{GOLD}" stroke-opacity=".9" stroke-width="2.2" fill="none"/>')
    out.append(f'<circle cx="{kx}" cy="{ky}" r="11" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1.2" fill="none"/>')
    out.append(line(kx, ky + 30, kx, ky + 140, .9, 3))
    for dy, ln in [(112, 20), (128, 14), (140, 22)]:
        out.append(line(kx, ky + dy, kx + ln, ky + dy, .8, 3))
    out.append(f'<path d="M{kx-40},{ky+20} Q{kx-120},{ky+110} {bx+bw+6},{g-bh+10}" stroke="{GOLD}" stroke-opacity=".28" stroke-dasharray="2 6" stroke-width="1.1" fill="none"/>')
    # labels
    for tx, lab in [(lx, "(1) SUPERVISE"), (kx, "(2) TRUST")]:
        out.append(f'<text x="{tx}" y="{g+44}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">{lab}</text>')
        out.append(line(tx, g + 8, tx, g + 18, .5, 1))
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
