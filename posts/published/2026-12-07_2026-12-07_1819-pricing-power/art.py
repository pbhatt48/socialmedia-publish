"""Pricing power: price steps upward while the line of customers holds steady.
Returns SVG inner markup for a 900x520 viewBox."""
import math

GOLD = "#c9a96a"
MUTED = "#8a8578"


def build():
    out = []
    ground = 420
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')

    # Price staircase: five raises, each step a little higher.
    x0, x1 = 90, 810
    steps = 6
    w = (x1 - x0) / steps
    y = 320
    d = f"M{x0},{y}"
    tops = []
    for i in range(steps):
        xa = x0 + i * w
        xb = xa + w
        d += f" L{xb:.1f},{y:.1f}"
        tops.append((xa, xb, y))
        if i < steps - 1:
            y -= 48
            d += f" L{xb:.1f},{y:.1f}"
    # faint risers to the ground, like columns of value
    for i, (xa, xb, yy) in enumerate(tops):
        op = 0.08 + 0.05 * i
        out.append(f'<rect x="{xa+6:.1f}" y="{yy:.1f}" width="{w-12:.1f}" height="{ground-yy:.1f}" '
                   f'fill="{GOLD}" fill-opacity="{op*0.35:.3f}"/>')
        out.append(f'<line x1="{xa+6:.1f}" y1="{yy+8:.1f}" x2="{xa+6:.1f}" y2="{ground:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{op:.2f}" stroke-width=".8"/>')
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".95" stroke-width="2.2" fill="none" '
               f'stroke-linejoin="round" stroke-linecap="round"/>')
    # small markers at each raise
    for i, (xa, xb, yy) in enumerate(tops[1:], 1):
        out.append(f'<circle cx="{xa:.1f}" cy="{yy:.1f}" r="3.2" fill="{GOLD}"/>')

    # The customers: a steady procession that does not thin out as price rises.
    cy = ground - 34
    n = 20
    for k in range(n):
        cx = x0 + 12 + k * (x1 - x0 - 24) / (n - 1)
        op = 0.55 + 0.25 * math.sin(k * 1.7) ** 2
        out.append(f'<circle cx="{cx:.1f}" cy="{cy - 11:.1f}" r="4.6" fill="none" stroke="{GOLD}" '
                   f'stroke-opacity="{op:.2f}" stroke-width="1.1"/>')
        out.append(f'<path d="M{cx-7:.1f},{cy+10:.1f} Q{cx:.1f},{cy-7:.1f} {cx+7:.1f},{cy+10:.1f}" fill="none" '
                   f'stroke="{GOLD}" stroke-opacity="{op:.2f}" stroke-width="1.3" stroke-linecap="round"/>')

    labels = [(x0, 320 - 18, "PRICE", "start"), (x1, ground + 32, "CUSTOMERS HOLD", "end")]
    for tx, ty, lab, anc in labels:
        out.append(f'<text x="{tx}" y="{ty}" text-anchor="{anc}" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="{MUTED}">{lab}</text>')
    return "".join(out)
