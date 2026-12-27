"""Four unglamorous industries on one ground line: brick, carpet, insulation, paint. SVG inner markup, 900x520."""
GOLD = "#c9a96a"

def L(x1, y1, x2, y2, a=0.8, w=1.2):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD}" '
            f'stroke-opacity="{a:.2f}" stroke-width="{w}" stroke-linecap="round"/>')

def P(d, a=0.8, w=1.2, fill="none", fa=0):
    return (f'<path d="{d}" stroke="{GOLD}" stroke-opacity="{a:.2f}" stroke-width="{w}" fill="{fill}" '
            f'fill-opacity="{fa}" stroke-linejoin="round" stroke-linecap="round"/>')

def bricks(cx, g):
    out, bw, bh = [], 40, 20
    rows = [4, 3, 2, 1]
    for r, n in enumerate(rows):
        y = g - (r + 1) * bh
        x0 = cx - n * bw / 2
        for i in range(n):
            a = 0.85 - r * 0.12
            out.append(f'<rect x="{x0+i*bw+1.5:.1f}" y="{y+1.5:.1f}" width="{bw-3}" height="{bh-3}" rx="1.5" '
                       f'stroke="{GOLD}" stroke-opacity="{a:.2f}" stroke-width="1.2" fill="{GOLD}" fill-opacity="{0.05+0.03*((i+r)%2)}"/>')
    return "".join(out)

def carpet(cx, g):
    out, r = [], 34
    cy = g - r
    for k, rr in enumerate([34, 27, 20, 13, 6]):
        out.append(f'<circle cx="{cx-30}" cy="{cy}" r="{rr}" stroke="{GOLD}" stroke-opacity="{0.85-k*0.13:.2f}" stroke-width="1.2" fill="none"/>')
    # unrolled carpet lying on the ground
    out.append(P(f"M{cx-30},{g} L{cx+62},{g} L{cx+62},{g-4} L{cx+4},{g-4}", 0.7, 1.1))
    for i in range(4):
        x = cx + 8 + i * 13
        out.append(L(x, g - 4, x + 4, g, 0.3, 0.8))
    return "".join(out)

def insulation(cx, g):
    out, w, h = [], 120, 26
    for k in range(3):
        y = g - (k + 1) * h
        x0 = cx - w / 2
        a = 0.85 - k * 0.15
        out.append(f'<rect x="{x0}" y="{y}" width="{w}" height="{h-3}" rx="3" stroke="{GOLD}" stroke-opacity="{a:.2f}" stroke-width="1.2" fill="none"/>')
        pts, n = [], 12
        for i in range(n + 1):
            pts.append(f"{x0+6+i*(w-12)/n:.1f},{y+4 if i%2==0 else y+h-7:.1f}")
        out.append(P("M" + " L".join(pts), a * 0.55, 0.9))
    return "".join(out)

def paint(cx, g):
    out, w, h = [], 78, 92
    x0, top = cx - w / 2, g - h
    out.append(P(f"M{x0},{top+8} L{x0},{g-4} Q{x0},{g} {x0+4},{g} L{x0+w-4},{g} Q{x0+w},{g} {x0+w},{g-4} L{x0+w},{top+8}", 0.85, 1.3))
    out.append(f'<ellipse cx="{cx}" cy="{top+8}" rx="{w/2}" ry="7" stroke="{GOLD}" stroke-opacity=".85" stroke-width="1.3" fill="{GOLD}" fill-opacity=".12"/>')
    out.append(L(x0, top + 30, x0 + w, top + 30, 0.35, 1))
    out.append(L(x0, top + 66, x0 + w, top + 66, 0.35, 1))
    out.append(P(f"M{x0+2},{top+10} Q{cx},{top-48} {x0+w-2},{top+10}", 0.5, 1.1))
    # a single drip
    out.append(P(f"M{x0+w-14},{top+14} L{x0+w-14},{top+40} q0,5 -3,5 q-3,0 -3,-5 L{x0+w-20},{top+14}", 0.7, 1.0, GOLD, 0.35))
    return "".join(out)

def build():
    G = 410
    out = [L(30, G, 870, G, 0.45, 1)]
    xs = [150, 360, 575, 775]
    for x, fn in zip(xs, [bricks, carpet, insulation, paint]):
        out.append(f'<g transform="translate({x},{G}) scale(1.4)">' + fn(0, 0) + '</g>')
    for x, lab in zip(xs, ["BRICK", "CARPET", "INSULATION", "PAINT"]):
        out.append(L(x, G + 8, x, G + 16, 0.5, 1))
        out.append(f'<text x="{x}" y="{G+44}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="#8a8578">{lab}</text>')
    return "".join(out)
