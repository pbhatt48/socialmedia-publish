"""Price vs. business value: a wandering price line that drifts away from steadily
compounding business value, then converges onto it. Returns SVG inner markup for 900x520."""
import math, random

GOLD = "#c9a96a"

def value_y(x):
    # steadily compounding business value, rising left to right
    t = (x - 70) / 760
    return 360 - 230 * (math.exp(1.6 * t) - 1) / (math.exp(1.6) - 1)

def build():
    out = []
    ground = 420
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # business value: smooth solid curve
    pts = [(x, value_y(x)) for x in range(70, 831, 5)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".95" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
    # quarterly earnings bars beneath (the business doing its work)
    for i, x in enumerate(range(90, 831, 40)):
        h = (ground - value_y(x)) * 0.32
        out.append(f'<line x1="{x}" y1="{ground}" x2="{x}" y2="{ground - h:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{0.12 + 0.18 * i / 18:.2f}" stroke-width="5"/>')
    # price: noisy line, wide deviation early, converging later
    rnd = random.Random(1987)
    ppts = []
    drift = 0.0
    for x in range(70, 831, 6):
        t = (x - 70) / 760
        lag = 30 * math.exp(-((t / 0.42) ** 2.2))          # early on, price ignores progress
        swing = 38 * math.exp(-2.2 * t) * math.sin(t * 15 - 0.4)  # then overshoots and settles
        drift = 0.55 * drift + rnd.uniform(-1, 1) * (9 * (1 - t) ** 1.3 + 1.2)
        y = value_y(x) + lag + swing + drift
        ppts.append((x, min(y, ground - 14)))
    pd = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in ppts)
    out.append(f'<path d="{pd}" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1.2" fill="none" '
               f'stroke-linejoin="round" stroke-linecap="round"/>')
    # convergence point
    cx, cy = 830, value_y(830)
    out.append(f'<circle cx="{cx}" cy="{cy:.1f}" r="22" fill="url(#glow)"/>')
    out.append(f'<circle cx="{cx}" cy="{cy:.1f}" r="4" fill="{GOLD}"/>')
    # labels
    lab = 'font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578"'
    out.append(f'<text x="560" y="{value_y(560) - 22:.1f}" text-anchor="end" {lab}>BUSINESS VALUE</text>')
    out.append(f'<text x="70" y="{ground + 36}" {lab}>PRICE</text>')
    out.append(f'<line x1="130" y1="{ground + 31}" x2="168" y2="{ground + 31}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1.1"/>')
    out.append(f'<text x="830" y="{ground + 36}" text-anchor="end" {lab}>EVENTUALLY</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".5"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
