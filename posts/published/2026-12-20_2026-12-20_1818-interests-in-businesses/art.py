"""Ticker noise vs. the business beneath it: faint, jittery candlesticks above a solid,
quietly expanding enterprise. Returns SVG inner markup for a 900x520 viewBox."""
import random

GOLD = "#c9a96a"
MUTED = "#8a8578"

def build():
    rnd = random.Random(17)
    out = []
    ground = 420
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')

    # Faint, restless candlesticks drifting across the top: the ticker.
    price = 150.0
    x = 70
    pts = []
    while x < 830:
        o = price
        price += rnd.uniform(-30, 30)
        price = max(50, min(190, price))
        c = price
        hi = min(o, c) - rnd.uniform(4, 16)
        lo = max(o, c) + rnd.uniform(4, 16)
        a = 0.16 + 0.12 * rnd.random()
        out.append(f'<line x1="{x}" y1="{hi:.1f}" x2="{x}" y2="{lo:.1f}" stroke="{GOLD}" stroke-opacity="{a:.2f}" stroke-width="1"/>')
        top, h = min(o, c), max(abs(o - c), 2)
        fill = f'fill="{GOLD}" fill-opacity="{a*0.8:.2f}"' if c < o else 'fill="none"'
        out.append(f'<rect x="{x-4}" y="{top:.1f}" width="8" height="{h:.1f}" {fill} stroke="{GOLD}" stroke-opacity="{a:.2f}" stroke-width="1"/>')
        pts.append((x, c))
        x += 22
    path = " ".join(f"{'M' if i == 0 else 'L'}{px},{py:.1f}" for i, (px, py) in enumerate(pts))
    out.append(f'<path d="{path}" stroke="{GOLD}" stroke-opacity=".14" stroke-width="1" fill="none" stroke-dasharray="2 5"/>')

    # The business: three buildings, each larger and more solid than the last.
    def building(cx, w, h, alpha, windows):
        left, top = cx - w / 2, ground - h
        out.append(f'<rect x="{left}" y="{top}" width="{w}" height="{h}" fill="none" stroke="{GOLD}" '
                   f'stroke-opacity="{alpha:.2f}" stroke-width="1.6"/>')
        # pediment roof
        out.append(f'<path d="M{left-8},{top} L{cx},{top-h*0.28:.1f} L{left+w+8},{top} Z" fill="none" stroke="{GOLD}" '
                   f'stroke-opacity="{alpha:.2f}" stroke-width="1.6" stroke-linejoin="round"/>')
        # columns
        cols = windows
        for i in range(cols):
            px = left + w * (i + 0.5) / cols
            out.append(f'<line x1="{px:.1f}" y1="{top+10}" x2="{px:.1f}" y2="{ground-4}" stroke="{GOLD}" '
                       f'stroke-opacity="{alpha*0.6:.2f}" stroke-width="1.2"/>')
        # step base
        out.append(f'<line x1="{left-10}" y1="{ground-2}" x2="{left+w+10}" y2="{ground-2}" stroke="{GOLD}" '
                   f'stroke-opacity="{alpha:.2f}" stroke-width="2.2"/>')

    building(250, 70, 60, 0.45, 3)
    building(430, 110, 100, 0.7, 4)
    building(650, 170, 160, 0.95, 6)

    for tx, lab in ((250, "EARNINGS"), (430, "RETAINED"), (650, "COMPOUNDED")):
        out.append(f'<text x="{tx}" y="{ground+38}" text-anchor="middle" font-family="Inter" font-size="12" '
                   f'letter-spacing="3" fill="{MUTED}">{lab}</text>')
    return "".join(out)
