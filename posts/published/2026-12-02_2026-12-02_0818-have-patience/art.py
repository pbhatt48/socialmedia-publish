"""Value rises steadily; price lingers, wanders, then catches up. Returns SVG inner markup for a 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"

def build():
    out = []
    ground = 420
    x0, x1 = 90, 810
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # value: smooth steady compounding curve
    def value(x):
        t = (x - x0) / (x1 - x0)
        return ground - 40 - 290 * (math.exp(1.6 * t) - 1) / (math.exp(1.6) - 1)
    pts = " ".join(f"{x:.1f},{value(x):.1f}" for x in range(x0, x1 + 1, 6))
    out.append(f'<polyline points="{pts}" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1.3" '
               f'stroke-dasharray="2 7" stroke-linecap="round" fill="none"/>')
    # price: flat and restless for most of the span, then converges
    rnd = random.Random(5)
    ppts = []
    for x in range(x0, x1 + 1, 6):
        t = (x - x0) / (x1 - x0)
        start = ground - 40
        catch = 1 / (1 + math.exp(-14 * (t - 0.78)))
        base = start + (value(x) - start) * catch
        noise = rnd.uniform(-9, 9) * (1 - 0.8 * catch) + 6 * math.sin(t * 22)* (1 - catch)
        ppts.append((x, base + noise))
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in ppts)
    out.append(f'<polyline points="{d}" stroke="{GOLD}" stroke-opacity=".95" stroke-width="1.8" '
               f'stroke-linejoin="round" stroke-linecap="round" fill="none"/>')
    # gap shading lines between price and value (the waiting)
    for x, y in ppts[::4]:
        v = value(x)
        if v < y - 8:
            out.append(f'<line x1="{x:.1f}" y1="{y-4:.1f}" x2="{x:.1f}" y2="{v+4:.1f}" stroke="{GOLD}" stroke-opacity=".14" stroke-width="1"/>')
    ex, ey = ppts[-1]
    out.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="22" fill="url(#glow)"/>')
    out.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="4" fill="{GOLD}"/>')
    out.append(f'<circle cx="{x0}" cy="{ground-40}" r="3" fill="{GOLD}" fill-opacity=".8"/>')
    # small hourglass near the start
    hx, hy = 150, 250
    out.append(f'<path d="M{hx-16},{hy-26} L{hx+16},{hy-26} L{hx},{hy} L{hx+16},{hy+26} L{hx-16},{hy+26} L{hx},{hy} Z" '
               f'stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.2" fill="none" stroke-linejoin="round"/>')
    out.append(f'<path d="M{hx-7},{hy-11} L{hx+7},{hy-11} L{hx},{hy-2} Z M{hx-11},{hy+24} L{hx+11},{hy+24} L{hx},{hy+14} Z" fill="{GOLD}" fill-opacity=".55"/>')
    out.append(f'<line x1="{hx}" y1="{hy}" x2="{hx}" y2="{hy+14}" stroke="{GOLD}" stroke-opacity=".55" stroke-width=".8" stroke-dasharray="1 2"/>')
    for x, lab in ((x0, "BUY"), (x1, "LATER")):
        out.append(f'<line x1="{x}" y1="{ground+6}" x2="{x}" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
        out.append(f'<text x="{x}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">{lab}</text>')
    lx = 520
    out.append(f'<text x="{lx}" y="{value(lx)-14:.0f}" text-anchor="end" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">VALUE</text>')
    out.append(f'<text x="{lx}" y="{ground-14}" text-anchor="middle" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">PRICE</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
