"""An investment lifetime: hundreds of faint, small choices along the horizon,
and only a few tall, decisive commitments that carry the result.
Returns SVG inner markup for a 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"

def build():
    rnd = random.Random(1993)
    out = []
    ground = 400
    x0, x1 = 70, 830
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # hundreds of small, faint decisions
    n = 220
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1) + rnd.uniform(-1.2, 1.2)
        h = rnd.uniform(4, 22)
        a = rnd.uniform(0.10, 0.32)
        out.append(f'<line x1="{x:.1f}" y1="{ground}" x2="{x:.1f}" y2="{ground-h:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{a:.2f}" stroke-width=".8" stroke-linecap="round"/>')
    # a very few decisive commitments
    few = [(225, 140), (420, 200), (600, 255), (770, 310)]
    for x, h in few:
        top = ground - h
        out.append(f'<circle cx="{x}" cy="{top}" r="34" fill="url(#glow)"/>')
        out.append(f'<line x1="{x}" y1="{ground}" x2="{x}" y2="{top+9}" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round"/>')
        out.append(f'<path d="M{x},{top-8} L{x+7},{top} L{x},{top+8} L{x-7},{top} Z" fill="{GOLD}"/>')
        out.append(f'<line x1="{x-16}" y1="{ground+8}" x2="{x+16}" y2="{ground+8}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1"/>')
    # faint compounding line linking the few
    pts = [(x0, ground - 10)] + [(x, ground - h) for x, h in few]
    d = f"M{pts[0][0]},{pts[0][1]}"
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        mx = (ax + bx) / 2
        d += f" C{mx},{ay} {mx},{by} {bx},{by}"
    out.insert(1, f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".3" stroke-width="1.1" stroke-dasharray="2 7" fill="none" stroke-linecap="round"/>')
    for tx, lab in [(x0, "HUNDREDS OF CHOICES"), (x1, "A FEW THAT MATTER")]:
        anchor = "start" if tx == x0 else "end"
        out.append(f'<text x="{tx}" y="{ground+42}" text-anchor="{anchor}" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="#8a8578">{lab}</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".4"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
