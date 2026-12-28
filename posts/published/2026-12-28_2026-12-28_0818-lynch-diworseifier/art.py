"""Diworseification: a tight, well-understood core inside a dashed circle of competence,
with costly lines reaching out to mismatched, price-tagged acquisitions that fade the further they go.
Returns SVG inner markup for a 900x520 viewBox."""
import math

GOLD = "#c9a96a"

def poly(cx, cy, r, n, rot, alpha, width=1.2, fill=0.0):
    pts = []
    for i in range(n):
        a = rot + 2 * math.pi * i / n
        pts.append(f"{cx + r*math.cos(a):.1f},{cy + r*math.sin(a):.1f}")
    return (f'<polygon points="{" ".join(pts)}" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" '
            f'stroke-width="{width}" fill="{GOLD}" fill-opacity="{fill:.2f}" stroke-linejoin="round"/>')

def tag(x, y, alpha):
    # small price tag with a hole and string
    return (f'<path d="M{x},{y} l14,0 l7,7 l-7,7 l-14,0 Z" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" '
            f'stroke-width="1" fill="none" stroke-linejoin="round"/>'
            f'<circle cx="{x+14}" cy="{y+7}" r="1.6" fill="{GOLD}" fill-opacity="{alpha:.2f}"/>')

def build():
    out = []
    ground = 430
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".4" stroke-width="1"/>')
    cx, cy = 450, 285
    # circle of competence
    out.append(f'<circle cx="{cx}" cy="{cy}" r="112" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1.1" '
               f'stroke-dasharray="3 7" fill="none" stroke-linecap="round"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="150" fill="url(#glow)"/>')
    # core: honeycomb of hexagons, solid and coherent
    hr = 22
    cells = [(0, 0)] + [(math.cos(math.pi/6 + k*math.pi/3), math.sin(math.pi/6 + k*math.pi/3)) for k in range(6)]
    for dx, dy in cells:
        d = hr * math.sqrt(3) + 2
        out.append(poly(cx + dx*d, cy + dy*d, hr, 6, 0, 0.95, 1.5, 0.14 if (dx, dy) == (0, 0) else 0.06))
    # acquisitions: mismatched shapes far outside, fading with distance
    acq = [
        (165, 150, 26, 3, 0.3, 0.70),
        (120, 330, 20, 5, 0.9, 0.55),
        (270, 95, 16, 4, 0.2, 0.45),
        (735, 140, 28, 8, 0.1, 0.65),
        (800, 320, 18, 3, 1.4, 0.45),
        (640, 80, 14, 7, 0.5, 0.35),
    ]
    for ax, ay, r, n, rot, a in acq:
        # line from core edge to acquisition, dashed and thinning
        ang = math.atan2(ay - cy, ax - cx)
        sx, sy = cx + 112*math.cos(ang), cy + 112*math.sin(ang)
        ex, ey = ax - (r + 6)*math.cos(ang), ay - (r + 6)*math.sin(ang)
        out.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{a*0.6:.2f}" stroke-width=".9" stroke-dasharray="1 5" stroke-linecap="round"/>')
        out.append(poly(ax, ay, r, n, rot, a, 1.1))
        # a second, misaligned outline: these pieces never quite fit
        out.append(poly(ax + 3, ay - 2, r * 0.9, n, rot + 0.35, a * 0.4, 0.7))
        out.append(tag(ax + r * 0.6, ay + r + 4, a * 0.9))
    # labels
    out.append(f'<text x="{cx}" y="{ground+38}" text-anchor="middle" font-family="Inter" font-size="12" '
               f'letter-spacing="4" fill="#8a8578">WHAT YOU UNDERSTAND</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".18"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
