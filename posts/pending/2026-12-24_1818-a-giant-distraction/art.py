"""Price noise vs. business value: a jagged, restless price line wanders around a calm, steadily
compounding line of business value. Returns SVG inner markup for a 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"

def value(x):
    # smooth compounding curve from x=80 to x=820
    t = (x - 80) / 740
    return 380 - 250 * (math.exp(1.6 * t) - 1) / (math.exp(1.6) - 1)

def build():
    rnd = random.Random(42)
    out = []
    ground = 420
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # faint vertical year ticks
    for i in range(11):
        x = 80 + i * 74
        out.append(f'<line x1="{x}" y1="{ground+5}" x2="{x}" y2="{ground+12}" stroke="{GOLD}" stroke-opacity=".4"/>')
    # price: random walk mean-reverting to value, several faint echoes
    for layer, (alpha, width, amp) in enumerate([(0.18, 0.8, 1.25), (0.55, 1.1, 1.0)]):
        pts = []
        dev = 0.0
        for i in range(0, 371):
            x = 80 + i * 2
            dev = dev * 0.94 + rnd.gauss(0, 7.5) * amp
            y = value(x) + dev
            pts.append(f"{x:.1f},{y:.1f}")
        out.append(f'<polyline points="{" ".join(pts)}" stroke="{GOLD}" stroke-opacity="{alpha}" '
                   f'stroke-width="{width}" fill="none" stroke-linejoin="round"/>')
    # business value: calm, strong line
    vpts = " ".join(f"{x},{value(x):.1f}" for x in range(80, 821, 4))
    out.append(f'<polyline points="{vpts}" stroke="{GOLD}" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
    out.append(f'<circle cx="820" cy="{value(820):.1f}" r="22" fill="url(#glow)"/>')
    out.append(f'<circle cx="820" cy="{value(820):.1f}" r="4.5" fill="{GOLD}"/>')
    out.append(f'<circle cx="80" cy="{value(80):.1f}" r="3" fill="{GOLD}" fill-opacity=".8"/>')
    # labels
    out.append(f'<text x="80" y="{ground+42}" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">PRICE: NOISE</text>')
    out.append(f'<text x="820" y="{ground+42}" text-anchor="end" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">BUSINESS: VALUE</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
