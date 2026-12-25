"""A century-long rising price path with three ~50% drawdowns; a calm level line beneath. Returns SVG inner markup for 900x520."""
import math, random

GOLD = "#c9a96a"

def path_points():
    rnd = random.Random(42)
    # anchor (x, log-ish height) with three crashes of ~50%
    anchors = [(60, 1.0), (180, 2.2), (230, 1.1), (330, 2.6), (420, 4.4), (470, 2.2),
               (560, 4.0), (680, 7.2), (730, 3.6), (800, 5.6), (840, 7.0)]
    pts = []
    for (x0, v0), (x1, v1) in zip(anchors, anchors[1:]):
        steps = int((x1 - x0) / 4)
        for i in range(steps):
            t = i / steps
            v = v0 * (v1 / v0) ** t
            v *= math.exp(rnd.gauss(0, 0.035))
            pts.append((x0 + (x1 - x0) * t, v))
    pts.append(anchors[-1])
    return pts, anchors

def y_of(v, ground=400, top=70):
    lo, hi = math.log(0.8), math.log(7.6)
    return ground - (math.log(v) - lo) / (hi - lo) * (ground - top)

def build():
    out = []
    ground = 430
    out.append(f'<line x1="30" y1="{ground}" x2="870" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    pts, anchors = path_points()
    # faint trend line
    out.append(f'<line x1="60" y1="{y_of(1.0)+6:.1f}" x2="840" y2="{y_of(6.0)-6:.1f}" stroke="{GOLD}" stroke-opacity=".28" '
               f'stroke-width="1.2" stroke-dasharray="2 7" stroke-linecap="round"/>')
    # area wash
    d = "M" + " L".join(f"{x:.1f},{y_of(v):.1f}" for x, v in pts)
    out.append(f'<path d="{d} L840,{ground} L60,{ground} Z" fill="url(#wash)"/>')
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".92" stroke-width="1.8" fill="none" stroke-linejoin="round" stroke-linecap="round"/>')
    # drawdown brackets for the three crashes
    for (xa, va), (xb, vb) in [(anchors[1], anchors[2]), (anchors[4], anchors[5]), (anchors[7], anchors[8])]:
        ya, yb = y_of(va), y_of(vb)
        out.append(f'<line x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{ya:.1f}" stroke="{GOLD}" stroke-opacity=".4" stroke-width=".9" stroke-dasharray="1 4"/>')
        out.append(f'<line x1="{xb:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{yb-6:.1f}" stroke="{GOLD}" stroke-opacity=".4" stroke-width=".9" stroke-dasharray="1 4"/>')
        out.append(f'<text x="{xb:.1f}" y="{yb+30:.1f}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="2" fill="#8a8578">−50%</text>')
        out.append(f'<circle cx="{xb:.1f}" cy="{yb:.1f}" r="3" fill="{GOLD}"/>')
        out.append(f'<circle cx="{xb:.1f}" cy="{yb:.1f}" r="16" fill="url(#glow)"/>')
    # endpoint
    ex, ev = anchors[-1]
    out.append(f'<circle cx="{ex}" cy="{y_of(ev):.1f}" r="4" fill="{GOLD}"/>')
    out.append(f'<circle cx="{ex}" cy="{y_of(ev):.1f}" r="28" fill="url(#glow)"/>')
    # century ticks
    for i in range(11):
        tx = 60 + i * 78
        h = 10 if i % 5 == 0 else 5
        out.append(f'<line x1="{tx}" y1="{ground+4}" x2="{tx}" y2="{ground+4+h}" stroke="{GOLD}" stroke-opacity=".5"/>')
    out.append(f'<text x="450" y="{ground+44}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="4" fill="#8a8578">ONE CENTURY</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="wash" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity=".10"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient></defs>')
    return defs + "".join(out)
