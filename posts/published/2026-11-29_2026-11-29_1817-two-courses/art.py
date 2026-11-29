"""Two courses: a business's steady value line vs. the market's restless price line."""
import math, random

GOLD = "#c9a96a"

def build():
    out = []
    ground = 420
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # Course I: the business — a small factory/building, drawn in fine line
    bx, bw = 110, 200
    roof_y = 300
    out.append(f'<path d="M{bx},{ground} L{bx},{roof_y} L{bx+50},{roof_y-30} L{bx+50},{roof_y} L{bx+100},{roof_y-30} '
               f'L{bx+100},{roof_y} L{bx+150},{roof_y-30} L{bx+150},{roof_y} L{bx+bw},{roof_y-30} L{bx+bw},{ground}" '
               f'stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.6" fill="none" stroke-linejoin="round"/>')
    out.append(f'<rect x="{bx+165}" y="{roof_y-110}" width="16" height="96" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.2" fill="none"/>')
    for i in range(4):
        wx = bx + 18 + i * 46
        out.append(f'<rect x="{wx}" y="{roof_y+30}" width="22" height="30" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1" fill="none"/>')
    out.append(f'<rect x="{bx+88}" y="{ground-46}" width="24" height="46" stroke="{GOLD}" stroke-opacity=".65" stroke-width="1.2" fill="none"/>')
    # Course II: price vs value
    x0, x1 = 400, 840
    rnd = random.Random(5)
    value = [(x, 260 - (x - x0) * 0.22) for x in range(x0, x1 + 1, 4)]
    vd = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in value)
    out.append(f'<path d="{vd}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.6" fill="none" stroke-linecap="round"/>')
    pts, drift = [], 0.0
    for x, y in value:
        t = (x - x0) / (x1 - x0)
        drift = drift * 0.9 + rnd.uniform(-9, 9)
        dev = 55 * math.sin(t * 9.5) * (0.6 + 0.4 * math.sin(t * 3.1 + 1)) + drift
        pts.append((x, y + dev))
    pd = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<path d="{pd}" stroke="{GOLD}" stroke-opacity=".38" stroke-width="1" fill="none" stroke-linejoin="round"/>')
    # buy marks where price falls well below value
    for (x, y), (_, v) in zip(pts, value):
        pass
    lows = sorted(((y - v, x, y) for (x, y), (_, v) in zip(pts, value)), reverse=True)
    picked = []
    for d, x, y in lows:
        if d > 35 and all(abs(x - px) > 90 for px, _ in picked):
            picked.append((x, y))
    for x, y in picked[:3]:
        out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{GOLD}" fill-opacity=".9"/>')
        out.append(f'<circle cx="{x}" cy="{y}" r="14" fill="url(#glow)"/>')
    lab = 'font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578"'
    out.append(f'<text x="{bx+bw/2}" y="{ground+40}" text-anchor="middle" {lab}>I · VALUE A BUSINESS</text>')
    out.append(f'<text x="{(x0+x1)/2}" y="{ground+40}" text-anchor="middle" {lab}>II · THINK ABOUT PRICES</text>')
    out.append(f'<text x="{x1}" y="{value[-1][1]-26:.0f}" text-anchor="end" font-family="Inter" font-size="11" letter-spacing="2" fill="#8a8578">VALUE</text>')
    out.append(f'<line x1="360" y1="140" x2="360" y2="{ground-20}" stroke="{GOLD}" stroke-opacity=".18" stroke-width="1" stroke-dasharray="2 6"/>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
