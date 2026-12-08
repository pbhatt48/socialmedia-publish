"""Two paths from one origin: a short-range spike that fades vs. a long-range curve that dips (investment) and compounds. 900x520 viewBox."""
import math

GOLD = "#c9a96a"

def build():
    out = []
    ground = 400
    x0, x1 = 70, 830
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # quarterly ticks
    n = 40
    for i in range(n + 1):
        tx = x0 + (x1 - x0) * i / n
        h = 10 if i % 4 == 0 else 4
        out.append(f'<line x1="{tx:.1f}" y1="{ground+4}" x2="{tx:.1f}" y2="{ground+4+h}" stroke="{GOLD}" '
                   f'stroke-opacity="{.5 if i % 4 == 0 else .22}" stroke-width="1"/>')
    base = 330
    # short-range path: quick jagged spike, then decay
    pts = []
    for i in range(0, 121):
        t = i / 120
        x = x0 + (x1 - x0) * t
        bump = 120 * math.exp(-((t - 0.13) / 0.07) ** 2)
        decay = -40 * (1 / (1 + math.exp(-(t - 0.45) * 9)))
        jitter = 5 * math.sin(i * 1.7) * math.exp(-t * 2)
        pts.append((x, base - bump - decay * -1 * -1 - jitter))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".38" stroke-width="1.3" fill="none" '
               f'stroke-dasharray="3 5" stroke-linecap="round" stroke-linejoin="round"/>')
    # long-range path: modest dip (investment), then compounding
    lp = []
    for i in range(0, 161):
        t = i / 160
        x = x0 + (x1 - x0) * t
        dip = 24 * math.sin(math.pi * t / 0.3) ** 2 if t < 0.3 else 0
        grow = 280 * (math.exp(2.6 * t) - 1) / (math.exp(2.6) - 1)
        lp.append((x, base + dip - grow))
    d2 = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in lp)
    # soft fill under the long curve
    out.append(f'<path d="{d2} L{x1},{ground} L{x0},{ground} Z" fill="url(#fade)"/>')
    out.append(f'<path d="{d2}" stroke="{GOLD}" stroke-opacity=".95" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
    # origin marker
    out.append(f'<circle cx="{x0}" cy="{base}" r="22" fill="url(#glow)"/>')
    out.append(f'<circle cx="{x0}" cy="{base}" r="4.5" fill="{GOLD}"/>')
    # end marker on long path
    ex, ey = lp[-1]
    out.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="4" fill="{GOLD}"/>')
    # labels
    sx, sy = x0 + (x1 - x0) * 0.13, base - 135
    out.append(f'<text x="{sx:.1f}" y="{sy:.1f}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">THIS QUARTER</text>')
    out.append(f'<text x="{ex-14:.1f}" y="{ey+4:.1f}" text-anchor="end" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">THIS DECADE</text>')
    out.append(f'<text x="{x0}" y="{ground+44}" text-anchor="start" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">YEAR 0</text>')
    out.append(f'<text x="{x1}" y="{ground+44}" text-anchor="end" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">10</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity=".10"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient></defs>')
    return defs + "".join(out)
