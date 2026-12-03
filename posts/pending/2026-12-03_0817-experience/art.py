"""Tree-ring cross-section: the tight rings of hard years are where the wood gets strong.
Returns SVG inner markup for a 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"
CX, CY = 450, 238


def ring_path(r, rnd_phase, wob):
    pts = []
    for i in range(0, 361, 4):
        a = math.radians(i)
        rr = r * (1 + wob * math.sin(3 * a + rnd_phase) + wob * 0.6 * math.sin(5 * a + rnd_phase * 1.7))
        pts.append((CX + rr * math.cos(a), CY + rr * 0.92 * math.sin(a)))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"
    return d


def build():
    rnd = random.Random(5)
    out = []
    ground = 452
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".4" stroke-width="1"/>')
    # soft shadow of the disc on the ground
    out.append(f'<ellipse cx="{CX}" cy="{ground}" rx="150" ry="5" fill="{GOLD}" fill-opacity=".08"/>')
    # ring widths: mostly generous, with clusters of tight "lean" years
    widths = []
    hard = {9: "1974", 17: "2000", 21: "2008"}
    for i in range(26):
        if i in hard or i - 1 in hard:
            widths.append(2.2)
        else:
            widths.append(rnd.uniform(6.0, 8.5))
    r = 6.0
    phase = rnd.uniform(0, 6)
    radii = []
    for i, w in enumerate(widths):
        r += w
        radii.append(r)
        tight = i in hard or i - 1 in hard
        op = 0.95 if tight else rnd.uniform(0.28, 0.5)
        sw = 1.5 if tight else 0.9
        wob = 0.012 + 0.0004 * i
        out.append(f'<path d="{ring_path(r, phase + i * 0.05, wob)}" stroke="{GOLD}" stroke-opacity="{op:.2f}" '
                   f'stroke-width="{sw}" fill="none" stroke-linejoin="round"/>')
    # bark edge
    out.append(f'<path d="{ring_path(r + 7, phase + 1.3, 0.02)}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="2.4" fill="none"/>')
    # pith
    out.append(f'<circle cx="{CX}" cy="{CY}" r="2.6" fill="{GOLD}"/>')
    # a seasoning crack from the bark inward
    out.append(f'<path d="M{CX+4},{CY-r*0.92-6} L{CX+1},{CY-r*0.75} L{CX+5},{CY-r*0.6} L{CX+2},{CY-r*0.48}" '
               f'stroke="{GOLD}" stroke-opacity=".55" stroke-width="1" fill="none"/>')
    # labels for the hard years, leader lines to the right
    ys = {9: 0.30, 17: 0.0, 21: -0.30}
    for i, lab in hard.items():
        rr = radii[i]
        a = ys[i]
        px = CX + rr * math.cos(a)
        py = CY - rr * 0.92 * math.sin(a)
        lx = CX + 255
        ly = CY - 120 * math.sin(a) * 2.2
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.2" fill="{GOLD}"/>')
        out.append(f'<path d="M{px:.1f},{py:.1f} L{lx-40:.1f},{ly:.1f} L{lx-8:.1f},{ly:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity=".45" stroke-width="0.8" fill="none"/>')
        out.append(f'<text x="{lx}" y="{ly+4.5:.1f}" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">{lab}</text>')
    out.append(f'<text x="{CX-255}" y="{CY+4.5}" text-anchor="end" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">LEAN YEARS</text>')
    out.append(f'<line x1="{CX-245}" y1="{CY}" x2="{CX-r-18:.1f}" y2="{CY}" stroke="{GOLD}" stroke-opacity=".3" stroke-width="0.8" stroke-dasharray="2 5"/>')
    return "".join(out)
