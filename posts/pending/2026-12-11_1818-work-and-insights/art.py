"""Four prospecting shafts dug through layered strata; only the deepest reaches a seam of gold.
Work, work, work, work — and a few insights. Returns SVG inner markup for a 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"

def build():
    rnd = random.Random(7)
    out = []
    ground = 150
    # horizon / surface line
    out.append(f'<line x1="70" y1="{ground}" x2="830" y2="{ground}" stroke="{GOLD}" stroke-width="1.6" stroke-opacity=".9"/>')
    # strata: gently undulating layers, fading with depth
    for i, y0 in enumerate(range(190, 470, 34)):
        a = 0.42 - i * 0.035
        amp = rnd.uniform(4, 9)
        ph = rnd.uniform(0, 6.28)
        pts = " ".join(f"{x},{y0 + amp*math.sin(x/95 + ph):.1f}" for x in range(90, 811, 20))
        out.append(f'<polyline points="{pts}" stroke="{GOLD}" stroke-opacity="{a:.2f}" stroke-width=".8" fill="none" stroke-dasharray="{rnd.choice(["1 0", "6 5", "2 6"])}"/>')
    # small pebbles in strata
    for _ in range(46):
        x, y = rnd.uniform(100, 800), rnd.uniform(175, 455)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(.8,2):.1f}" fill="{GOLD}" fill-opacity="{rnd.uniform(.15,.35):.2f}"/>')
    shafts = [(210, 250), (370, 300), (530, 340), (690, 405)]
    for k, (x, depth) in enumerate(shafts):
        w = 12
        # shaft walls
        out.append(f'<path d="M{x-w},{ground} L{x-w},{depth} M{x+w},{ground} L{x+w},{depth}" stroke="{GOLD}" stroke-width="1.3" stroke-opacity=".8" fill="none"/>')
        out.append(f'<path d="M{x-w},{depth} Q{x},{depth+9} {x+w},{depth}" stroke="{GOLD}" stroke-width="1.3" stroke-opacity=".8" fill="none"/>')
        # ladder rungs
        for y in range(ground + 16, depth - 4, 18):
            out.append(f'<line x1="{x-w+3}" y1="{y}" x2="{x+w-3}" y2="{y}" stroke="{GOLD}" stroke-opacity=".35" stroke-width=".9"/>')
        # spoil heap beside the shaft at the surface, sized by work done
        h = 10 + (depth - ground) * 0.09
        out.append(f'<path d="M{x+w+6},{ground} Q{x+w+20},{ground-h*1.6} {x+w+40+h*0.6},{ground}" fill="{GOLD}" fill-opacity=".18" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1"/>')
        # headframe: simple A-frame over shaft
        out.append(f'<path d="M{x-w-6},{ground} L{x},{ground-46} L{x+w+6},{ground} M{x-w+1},{ground-20} L{x+w-1},{ground-20}" stroke="{GOLD}" stroke-width="1.2" stroke-opacity=".75" fill="none"/>')
        out.append(f'<circle cx="{x}" cy="{ground-46}" r="3" fill="none" stroke="{GOLD}" stroke-opacity=".8"/>')
        out.append(f'<line x1="{x}" y1="{ground-43}" x2="{x}" y2="{ground+8}" stroke="{GOLD}" stroke-opacity=".4" stroke-width=".7"/>')
        out.append(f'<text x="{x}" y="{ground-64}" text-anchor="middle" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">WORK</text>')
    # the seam of gold beneath the deepest shaft
    gx, gy = 690, 432
    out.append(f'<circle cx="{gx}" cy="{gy}" r="46" fill="url(#glow)"/>')
    facets = [(gx-22, gy), (gx-10, gy-14), (gx+12, gy-12), (gx+24, gy+2), (gx+8, gy+14), (gx-14, gy+12)]
    d = "M" + " L".join(f"{a},{b}" for a, b in facets) + " Z"
    out.append(f'<path d="{d}" fill="{GOLD}" fill-opacity=".9" stroke="{GOLD}" stroke-width="1"/>')
    out.append(f'<path d="M{gx-10},{gy-14} L{gx+2},{gy+2} L{gx+12},{gy-12} M{gx+2},{gy+2} L{gx+8},{gy+14} M{gx+2},{gy+2} L{gx-22},{gy}" stroke="#14130f" stroke-opacity=".45" stroke-width=".8" fill="none"/>')
    # faint vein trailing off
    out.append(f'<path d="M{gx-28},{gy+3} C{gx-80},{gy+12} {gx-130},{gy-4} {gx-190},{gy+8}" stroke="{GOLD}" stroke-opacity=".3" stroke-width="1" stroke-dasharray="2 5" fill="none" stroke-linecap="round"/>')
    out.append(f'<text x="{gx-60}" y="{gy+44}" text-anchor="middle" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">INSIGHT</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".5"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
