"""A lifetime of patient waiting, punctuated by a few moments of acting in scale. SVG inner markup, 900x520 viewBox."""
import random

GOLD = "#c9a96a"

def build():
    rnd = random.Random(5)
    out = []
    ground = 400
    x0, x1 = 60, 840
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".40"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    out.append(f'<line x1="30" y1="{ground}" x2="870" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    moments = {220: 150, 480: 250, 700: 330}  # x -> height of the bet
    # the many small, ordinary days of waiting
    x = x0
    while x <= x1:
        if all(abs(x - m) > 9 for m in moments):
            h = rnd.uniform(5, 16)
            out.append(f'<line x1="{x:.1f}" y1="{ground}" x2="{x:.1f}" y2="{ground-h:.1f}" stroke="{GOLD}" '
                       f'stroke-opacity="{rnd.uniform(.18,.38):.2f}" stroke-width="1"/>')
        x += 9
    # cumulative wealth line: drifts slowly, steps up after each decisive act
    pts, level, x = [], ground - 40, x0
    while x <= x1:
        for m, h in moments.items():
            if m <= x < m + 9:
                level -= h * 0.42
        level -= 0.25
        pts.append(f'{x:.1f},{level:.1f}')
        x += 9
    out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{GOLD}" stroke-opacity=".55" '
               f'stroke-width="1.3" stroke-dasharray="2 6" stroke-linecap="round"/>')
    # the few occasions, acted on in scale
    for i, (m, h) in enumerate(moments.items()):
        out.append(f'<circle cx="{m}" cy="{ground-h}" r="34" fill="url(#glow)"/>')
        out.append(f'<rect x="{m-5}" y="{ground-h}" width="10" height="{h}" fill="{GOLD}" fill-opacity="{.55+.15*i:.2f}"/>')
        out.append(f'<line x1="{m-14}" y1="{ground-h}" x2="{m+14}" y2="{ground-h}" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.2"/>')
        out.append(f'<line x1="{m}" y1="{ground+6}" x2="{m}" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
    for tx, lab in [(x0, "WAIT"), (220, "ACT"), (480, "ACT"), (700, "ACT"), (x1, "WAIT")]:
        out.append(f'<text x="{tx}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="#8a8578">{lab}</text>')
    return defs + "".join(out)
