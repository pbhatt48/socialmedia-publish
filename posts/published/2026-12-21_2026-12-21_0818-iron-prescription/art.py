"""Balance scale: weigh the other side's case as carefully as your own. SVG inner markup, 900x520 viewBox."""
import math

GOLD = "#c9a96a"

def L(x1, y1, x2, y2, a=0.9, w=1.4):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD}" '
            f'stroke-opacity="{a:.2f}" stroke-width="{w:.2f}" stroke-linecap="round"/>')

def pan(out, cx, top, label):
    # three suspension cords to a shallow bowl
    by = top + 150
    for dx, a in ((-78, .7), (0, .35), (78, .7)):
        out.append(L(cx, top, cx + dx, by, a, 1))
    out.append(f'<path d="M{cx-92},{by} Q{cx},{by+44} {cx+92},{by}" stroke="{GOLD}" stroke-width="1.6" '
               f'fill="{GOLD}" fill-opacity=".05" stroke-opacity=".9"/>')
    out.append(L(cx - 92, by, cx + 92, by, .55, 1))
    out.append(f'<text x="{cx}" y="{by+70}" text-anchor="middle" font-family="Inter" font-size="12" '
               f'letter-spacing="3" fill="#8a8578">{label}</text>')
    return by

def stack(out, cx, base, rows, alpha):
    # small stacked blocks: arguments, laid out with care
    h, w = 14, 22
    for r, n in enumerate(rows):
        x0 = cx - n * w / 2
        y = base - (r + 1) * h
        for i in range(n):
            out.append(f'<rect x="{x0 + i*w + 1.5:.1f}" y="{y+1.5:.1f}" width="{w-3}" height="{h-3}" '
                       f'stroke="{GOLD}" stroke-opacity="{alpha:.2f}" stroke-width="1" fill="{GOLD}" '
                       f'fill-opacity="{alpha*0.12:.2f}"/>')

def build():
    out = []
    ground = 470
    cx = 450
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # base and column
    out.append(f'<path d="M{cx-70},{ground} Q{cx},{ground-26} {cx+70},{ground} Z" fill="{GOLD}" fill-opacity=".12" '
               f'stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.2"/>')
    out.append(L(cx - 4, ground - 14, cx - 3, 92, .85, 1.6))
    out.append(L(cx + 4, ground - 14, cx + 3, 92, .85, 1.6))
    for y in range(140, ground - 20, 46):
        out.append(L(cx - 4, y, cx + 4, y, .4, 1))
    # fulcrum and finial
    out.append(f'<path d="M{cx-14},96 L{cx},72 L{cx+14},96 Z" fill="{GOLD}" fill-opacity=".85"/>')
    out.append(f'<circle cx="{cx}" cy="58" r="7" stroke="{GOLD}" stroke-width="1.4" fill="none"/>')
    out.append(f'<circle cx="{cx}" cy="58" r="40" fill="url(#glow)"/>')
    # level beam
    bl, br, by = cx - 260, cx + 260, 90
    out.append(L(bl, by, br, by, .95, 2.2))
    out.append(L(bl + 30, by + 6, br - 30, by + 6, .3, .8))
    for x in (bl, br):
        out.append(f'<circle cx="{x}" cy="{by}" r="4" fill="{GOLD}"/>')
    # pointer at true vertical
    out.append(L(cx, by + 6, cx, by + 46, .9, 1.2))
    for i, dx in enumerate(range(-24, 25, 8)):
        out.append(L(cx + dx, by + 52, cx + dx, by + (60 if dx == 0 else 56), .5 if dx else .9, 1))
    # pans
    lb = pan(out, bl, by, "MY CASE")
    rb = pan(out, br, by, "THE CASE AGAINST")
    stack(out, bl, lb, [5, 4, 3], .85)
    stack(out, br, rb, [5, 4, 3], .85)
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
