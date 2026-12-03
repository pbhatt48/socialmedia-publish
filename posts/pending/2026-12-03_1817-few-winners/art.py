"""Weeds and flowers: a low field of small, withered stems with a few tall stalks in full bloom. Returns SVG inner markup for a 900x520 viewBox."""
import math
import random

GOLD = "#c9a96a"


def flower(cx, cy, r, petals, op):
    out = []
    for k in range(petals):
        a = 2 * math.pi * k / petals
        px, py = cx + r * math.cos(a), cy + r * math.sin(a)
        out.append(f'<ellipse cx="{(cx+px)/2:.1f}" cy="{(cy+py)/2:.1f}" rx="{r*0.55:.1f}" ry="{r*0.2:.1f}" '
                   f'transform="rotate({math.degrees(a):.1f} {(cx+px)/2:.1f} {(cy+py)/2:.1f})" '
                   f'fill="none" stroke="{GOLD}" stroke-opacity="{op:.2f}" stroke-width="1"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.9:.1f}" fill="url(#glow)"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.18:.1f}" fill="{GOLD}"/>')
    return out


def build():
    rnd = random.Random(2022)
    out = []
    ground = 470
    out.append(f'<line x1="60" y1="{ground}" x2="840" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    winners = [(270, 170, 46), (450, 90, 58), (640, 200, 40)]  # (x, bloom y, radius)
    # weeds: short, drooping, faded
    for _ in range(70):
        x = rnd.uniform(90, 810)
        if any(abs(x - wx) < 18 for wx, _, _ in winners):
            continue
        h = rnd.uniform(18, 60)
        lean = rnd.choice([-1, 1]) * rnd.uniform(8, 22)
        tip_x, tip_y = x + lean, ground - h + rnd.uniform(6, 16)
        op = rnd.uniform(.12, .32)
        out.append(f'<path d="M{x:.1f},{ground} Q{x + lean*0.2:.1f},{ground - h:.1f} {tip_x:.1f},{tip_y:.1f}" '
                   f'fill="none" stroke="{GOLD}" stroke-opacity="{op:.2f}" stroke-width=".9" stroke-linecap="round"/>')
    # winners: tall stems, leaves, blooms
    for i, (x, by, r) in enumerate(winners):
        sway = (-1) ** i * 10
        out.append(f'<path d="M{x},{ground} C{x + sway},{ground - 120} {x - sway},{by + 120} {x},{by + r*0.25:.1f}" '
                   f'fill="none" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.4" stroke-linecap="round"/>')
        for j, ly in enumerate([ground - 70, ground - 150]):
            if ly < by + 60:
                continue
            d = 1 if j % 2 == 0 else -1
            out.append(f'<path d="M{x},{ly} q{d*20},-14 {d*38},-6 q{-d*18},10 {-d*38},6 z" fill="none" '
                       f'stroke="{GOLD}" stroke-opacity=".55" stroke-width="1"/>')
        out.extend(flower(x, by, r, 10 if i == 1 else 8, .85))
    return "\n".join(out)
