"""A long climb punctuated by sharp falls, each one recovered: fear is frequent, decline is not permanent.
SVG inner markup for a 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"

def build():
    out = []
    ground = 440
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # faint horizontal guides
    for i, y in enumerate((360, 280, 200, 120)):
        out.append(f'<line x1="70" y1="{y}" x2="830" y2="{y}" stroke="{GOLD}" stroke-opacity="{.07 + i*0.01:.2f}" '
                   f'stroke-width="1" stroke-dasharray="2 8"/>')
    # path: exponential-ish trend with periodic crashes and recoveries
    rnd = random.Random(16)
    crashes = {0.18: 0.30, 0.38: 0.22, 0.55: 0.42, 0.74: 0.25, 0.88: 0.33}
    pts = []
    x0, x1 = 80, 800
    n = 240
    drag = 0.0
    for i in range(n + 1):
        t = i / n
        trend = 30 * (math.exp(2.6 * t) - 1) / (math.exp(2.6) - 1) * 10  # 0..300
        for c, depth in crashes.items():
            if t >= c:
                dt = t - c
                # sharp fall, slower recovery
                if dt < 0.012:
                    f = dt / 0.012
                else:
                    f = max(0.0, 1 - (dt - 0.012) / 0.07)
                trend -= depth * (40 + 260 * c) * f
        noise = rnd.uniform(-3, 3)
        x = x0 + (x1 - x0) * t
        y = ground - 22 - trend + noise
        pts.append((x, y))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    # soft fill under the line
    out.append(f'<path d="{d} L{x1},{ground} L{x0},{ground} Z" fill="url(#fade)"/>')
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".95" stroke-width="1.8" fill="none" '
               f'stroke-linejoin="round" stroke-linecap="round"/>')
    # trend line (the long view)
    out.append(f'<path d="M{x0},{ground-22} C380,{ground-40} 620,{ground-140} {x1},{ground-322}" stroke="{GOLD}" '
               f'stroke-opacity=".3" stroke-width="1.1" stroke-dasharray="2 7" fill="none" stroke-linecap="round"/>')
    # mark each fall with a tiny tick and a small storm-cloud glyph above it
    for c in crashes:
        i = int(c * n)
        x, y = pts[i]
        out.append(f'<line x1="{x:.1f}" y1="{ground+6}" x2="{x:.1f}" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
        cy = y - 34
        out.append(f'<path d="M{x-11:.1f},{cy:.1f} a6,6 0 0 1 5,-8 a8,8 0 0 1 14,1 a5,5 0 0 1 3,7 Z" '
                   f'stroke="{GOLD}" stroke-opacity=".45" stroke-width="1" fill="none"/>')
    # rising sun at the end of the horizon
    sx, sy = 800, pts[-1][1]
    out.append(f'<circle cx="{sx}" cy="{sy:.1f}" r="40" fill="url(#glow)"/>')
    out.append(f'<circle cx="{sx}" cy="{sy:.1f}" r="5" fill="{GOLD}"/>')
    for k in range(12):
        a = k * math.pi / 6
        out.append(f'<line x1="{sx+11*math.cos(a):.1f}" y1="{sy+11*math.sin(a):.1f}" x2="{sx+19*math.cos(a):.1f}" '
                   f'y2="{sy+19*math.sin(a):.1f}" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1"/>')
    out.append(f'<text x="{x0}" y="{ground+40}" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">FEAR IS FREQUENT</text>')
    out.append(f'<text x="{x1}" y="{ground+40}" text-anchor="end" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">PROGRESS PERSISTS</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".5"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity=".10"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient></defs>')
    return defs + "".join(out)
