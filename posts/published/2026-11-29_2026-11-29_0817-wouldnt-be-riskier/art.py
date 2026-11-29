"""Marks's risk/return picture: as risk rises, the expected return rises but the range of outcomes widens,
and the left tail reaches below zero. Returns SVG inner markup for a 900x520 viewBox."""
import math

GOLD = "#c9a96a"
GREY = "#8a8578"

def bell(cx, cy, sigma, height, alpha, width):
    # Horizontal-lying distribution: outcomes spread vertically around cy, density extends to the right of cx.
    pts = []
    n = 60
    span = 3.0 * sigma
    for i in range(n + 1):
        y = cy - span + 2 * span * i / n
        d = math.exp(-0.5 * ((y - cy) / sigma) ** 2)
        pts.append((cx + height * d, y))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return (f'<path d="{d}" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" stroke-width="{width:.2f}" fill="none" '
            f'stroke-linejoin="round" stroke-linecap="round"/>'
            f'<line x1="{cx}" y1="{cy-span:.1f}" x2="{cx}" y2="{cy+span:.1f}" stroke="{GOLD}" stroke-opacity="{alpha*0.45:.2f}" stroke-width="0.8"/>')

def build():
    out = []
    zero = 320          # the "zero return" line / horizon
    x0, y0 = 90, 300    # low risk, low return
    x1, y1 = 770, 205   # high risk, high expected return
    def line_y(x):
        return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    # ground / zero line
    out.append(f'<line x1="40" y1="{zero}" x2="860" y2="{zero}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # below-zero shading hint: faint hatch
    for i in range(0, 0):
        x = 60 + i * 20
        out.append(f'<line x1="{x}" y1="{zero+4}" x2="{x-10}" y2="{zero+14}" stroke="{GOLD}" stroke-opacity=".10" stroke-width="0.8"/>')
    # expected-return line (dashed)
    out.append(f'<path d="M{x0},{y0} L{x1},{y1}" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1.2" '
               f'stroke-dasharray="2 7" stroke-linecap="round" fill="none"/>')
    out.append(f'<circle cx="{x0}" cy="{y0}" r="3.2" fill="{GOLD}"/>')
    # distributions widening with risk
    specs = [(150, 6, 70, 0.95, 1.5), (330, 19, 62, 0.85, 1.35), (520, 35, 56, 0.72, 1.2), (710, 50, 50, 0.6, 1.1)]
    for cx, sigma, h, a, w in specs:
        cy = line_y(cx)
        out.append(bell(cx, cy, sigma, h, a, w))
        out.append(f'<circle cx="{cx}" cy="{cy:.1f}" r="2.6" fill="{GOLD}"/>')
    # the worst outcomes of the riskiest bets fall below zero: small faint dots in the left tail
    for cx, sigma, _, _, _ in specs[2:]:
        cy = line_y(cx)
        lo = cy + 3 * sigma
        if lo > zero:
            out.append(f'<line x1="{cx-5}" y1="{lo:.1f}" x2="{cx+5}" y2="{lo:.1f}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1"/>')
    # tiny labels
    out.append(f'<text x="90" y="{zero+112}" font-family="Inter" font-size="13" letter-spacing="3" fill="{GREY}">LOWER RISK</text>')
    out.append(f'<text x="810" y="{zero+112}" text-anchor="end" font-family="Inter" font-size="13" letter-spacing="3" fill="{GREY}">HIGHER RISK</text>')
    out.append(f'<path d="M250,{zero+107} L650,{zero+107}" stroke="{GOLD}" stroke-opacity=".3" stroke-width="0.8"/>'
               f'<path d="M644,{zero+103} L650,{zero+107} L644,{zero+111}" stroke="{GOLD}" stroke-opacity=".4" stroke-width="0.8" fill="none"/>')
    out.append(f'<text x="852" y="{zero-8}" text-anchor="end" font-family="Inter" font-size="11" letter-spacing="2" fill="{GREY}">0%</text>')
    return "".join(out)
