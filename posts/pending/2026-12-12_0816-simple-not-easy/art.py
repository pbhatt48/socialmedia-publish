"""A single straight path up a steep mountain: simple route, hard climb. SVG inner markup for 900x520."""
import math

GOLD = "#c9a96a"

def ridge(points, op, w):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<path d="{d}" stroke="{GOLD}" stroke-opacity="{op}" stroke-width="{w}" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'

def build():
    out = []
    ground = 430
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # distant ranges
    out.append(ridge([(60, ground), (170, 330), (230, 360), (300, 290), (360, ground)], .18, 1))
    out.append(ridge([(560, ground), (640, 320), (700, 350), (760, 280), (840, ground)], .18, 1))
    # main peak
    peak = (450, 80)
    left = [(250, ground), (310, 330), (345, 300), (380, 210), (410, 170), peak]
    right = [peak, (490, 150), (520, 200), (560, 240), (600, 320), (650, ground)]
    pts = left + right[1:]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
    out.append(f'<path d="{d}" fill="#15171b"/>')
    out.append(ridge(pts, .9, 1.6))
    # contour hatching
    for i, frac in enumerate([0.2, 0.36, 0.52, 0.68, 0.84]):
        y = peak[1] + (ground - peak[1]) * frac
        hw = (ground - peak[1]) * frac * 0.52
        op = .12 + i * .04
        out.append(f'<path d="M{450-hw:.1f},{y:.1f} Q450,{y+14:.1f} {450+hw:.1f},{y:.1f}" stroke="{GOLD}" stroke-opacity="{op:.2f}" stroke-width=".8" fill="none"/>')
    # snow cap
    out.append(f'<path d="M410,170 L450,80 L490,150 L470,160 L452,145 L432,168 Z" fill="{GOLD}" fill-opacity=".14"/>')
    # the straight path: base to summit
    out.append(f'<line x1="450" y1="{ground}" x2="450" y2="96" stroke="{GOLD}" stroke-opacity=".85" stroke-width="1.3" stroke-dasharray="3 7" stroke-linecap="round"/>')
    # small steps/climber markers along path
    for y in (380, 300, 220):
        out.append(f'<circle cx="450" cy="{y}" r="2.4" fill="{GOLD}" fill-opacity=".7"/>')
    # summit flag
    out.append(f'<line x1="450" y1="80" x2="450" y2="44" stroke="{GOLD}" stroke-width="1.4"/>'
               f'<path d="M450,44 L474,51 L450,58 Z" fill="{GOLD}"/>')
    out.append(f'<circle cx="450" cy="62" r="34" fill="url(#glow)"/>')
    # labels
    out.append(f'<text x="470" y="{ground-18}" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">SIMPLE</text>')
    out.append(f'<text x="496" y="118" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">NOT EASY</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
