"""Voting vs weighing: a noisy price line that settles into a balance scale. SVG inner markup, 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"

def build():
    out = []
    ground = 430
    out.append(f'<line x1="70" y1="{ground}" x2="830" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # value line (steady, faint dashed) rising gently left to right
    def value(x):
        return 300 - (x - 90) * 0.06
    out.append(f'<path d="M90,{value(90):.1f} L470,{value(470):.1f}" stroke="{GOLD}" stroke-opacity=".35" '
               f'stroke-width="1.2" stroke-dasharray="2 7" stroke-linecap="round" fill="none"/>')
    # noisy price line: large swings early, damping toward value
    rnd = random.Random(7)
    pts = []
    x = 90
    while x <= 470:
        t = (x - 90) / 380
        amp = 95 * (1 - t) ** 1.6 + 2
        y = value(x) + amp * math.sin(x * 0.11) * rnd.uniform(0.55, 1.0) + rnd.uniform(-amp, amp) * 0.35
        pts.append((x, y))
        x += 9
    d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.6" stroke-linejoin="round" fill="none"/>')
    # small ballot-like ticks scattered above the noisy early section
    rnd2 = random.Random(3)
    for i in range(18):
        bx = 100 + i * 14 + rnd2.uniform(-4, 4)
        by = 150 + rnd2.uniform(-25, 25)
        a = rnd2.uniform(.12, .4)
        out.append(f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{bx+rnd2.uniform(-3,3):.1f}" y2="{by+14:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{a:.2f}" stroke-width="1.2" stroke-linecap="round"/>')
    # balance scale at right, level and steady
    cx, top = 670, 150
    out.append(f'<line x1="{cx}" y1="{top}" x2="{cx}" y2="{ground}" stroke="{GOLD}" stroke-width="2.2"/>')
    out.append(f'<path d="M{cx-46},{ground} Q{cx},{ground-26} {cx+46},{ground} Z" fill="{GOLD}" fill-opacity=".85"/>')
    out.append(f'<circle cx="{cx}" cy="{top}" r="5" fill="{GOLD}"/>')
    beam = 115
    out.append(f'<line x1="{cx-beam}" y1="{top+6}" x2="{cx+beam}" y2="{top+6}" stroke="{GOLD}" stroke-width="2"/>')
    for sx in (cx - beam, cx + beam):
        out.append(f'<circle cx="{sx}" cy="{top+6}" r="2.6" fill="{GOLD}"/>')
        for dx in (-34, 34):
            out.append(f'<line x1="{sx}" y1="{top+6}" x2="{sx+dx}" y2="{top+120}" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1"/>')
        out.append(f'<path d="M{sx-40},{top+120} Q{sx},{top+150} {sx+40},{top+120} Z" fill="{GOLD}" fill-opacity=".18" '
                   f'stroke="{GOLD}" stroke-width="1.4"/>')
    # weights in pans: left a single solid block, right stacked small ones of equal total
    lx, rx, py = cx - beam, cx + beam, top + 122
    out.append(f'<rect x="{lx-14}" y="{py-26}" width="28" height="24" fill="{GOLD}" fill-opacity=".8"/>')
    for i, w in enumerate((22, 16, 10)):
        out.append(f'<rect x="{rx-w/2}" y="{py-10-i*9}" width="{w}" height="8" fill="{GOLD}" fill-opacity="{.85-i*.15:.2f}"/>')
    # glow behind pivot
    out.insert(0, f'<circle cx="{cx}" cy="{top}" r="60" fill="url(#glow)"/>')
    labels = [(160, "SHORT RUN"), (470, ""), (670, "LONG RUN")]
    for tx, lab in labels:
        if lab:
            out.append(f'<text x="{tx}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
                       f'letter-spacing="3" fill="#8a8578">{lab}</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
