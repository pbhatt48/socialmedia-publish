"""Temperament over lore: a small sailboat held upright by a deep keel while choppy water
heaves around it. SVG inner markup, 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"


def wave(y, amp, freq, phase, x0=70, x1=830, step=6):
    pts = []
    x = x0
    while x <= x1:
        pts.append((x, y + amp * math.sin(freq * x + phase) + amp * .4 * math.sin(freq * 2.3 * x + phase * 1.7)))
        x += step
    return "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)


def build():
    out = []
    cx, water = 450, 330
    # glow behind the boat
    out.append(f'<circle cx="{cx}" cy="{water-70}" r="190" fill="url(#glow)"/>')
    # choppy sea: layered wave lines, rougher toward the edges via larger amplitudes
    rnd = random.Random(7)
    for i in range(7):
        y = water - 6 + i * 22
        amp = 9 - i * .9
        op = .55 - i * .065
        out.append(f'<path d="{wave(y, amp, .045 + i*.004, rnd.uniform(0, 6))}" stroke="{GOLD}" '
                   f'stroke-opacity="{op:.2f}" stroke-width="{1.3 - i*.1:.2f}" fill="none" stroke-linecap="round"/>')
    # wind streaks
    for (x, y, l) in [(120, 120, 90), (160, 150, 60), (690, 110, 100), (720, 145, 55)]:
        out.append(f'<line x1="{x}" y1="{y}" x2="{x+l}" y2="{y}" stroke="{GOLD}" stroke-opacity=".3" '
                   f'stroke-width="1" stroke-dasharray="2 6" stroke-linecap="round"/>')
    # hull
    hull = f"M{cx-95},{water-14} L{cx+95},{water-14} Q{cx+80},{water+12} {cx+55},{water+14} L{cx-55},{water+14} Q{cx-80},{water+12} {cx-95},{water-14}Z"
    out.append(f'<path d="{hull}" fill="#0d0f12" fill-opacity=".9" stroke="{GOLD}" stroke-width="1.8" stroke-linejoin="round"/>')
    # deep keel and ballast bulb below the waterline
    out.append(f'<path d="M{cx-10},{water+14} L{cx-6},{water+120} L{cx+6},{water+120} L{cx+10},{water+14}" '
               f'fill="{GOLD}" fill-opacity=".14" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.3"/>')
    out.append(f'<ellipse cx="{cx}" cy="{water+126}" rx="30" ry="9" fill="{GOLD}" fill-opacity=".55" stroke="{GOLD}" stroke-width="1.3"/>')
    # plumb line showing it stays upright
    out.append(f'<line x1="{cx}" y1="{water-250}" x2="{cx}" y2="{water+150}" stroke="{GOLD}" stroke-opacity=".22" '
               f'stroke-width="1" stroke-dasharray="1 5" stroke-linecap="round"/>')
    # mast and sails
    top = water - 230
    out.append(f'<line x1="{cx}" y1="{water-14}" x2="{cx}" y2="{top}" stroke="{GOLD}" stroke-width="2"/>')
    out.append(f'<path d="M{cx+6},{top+10} Q{cx+70},{water-110} {cx+82},{water-30} L{cx+6},{water-30}Z" '
               f'fill="{GOLD}" fill-opacity=".1" stroke="{GOLD}" stroke-opacity=".85" stroke-width="1.4" stroke-linejoin="round"/>')
    out.append(f'<path d="M{cx-6},{top+40} L{cx-6},{water-30} L{cx-62},{water-30}Z" '
               f'fill="{GOLD}" fill-opacity=".06" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1.2" stroke-linejoin="round"/>')
    out.append(f'<circle cx="{cx}" cy="{top}" r="2.4" fill="{GOLD}"/>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
