"""Sales columns with the retained profit share filled in, widening year by year: a worthwhile, improving margin. SVG inner markup for a 900x520 viewBox."""

GOLD = "#c9a96a"

def build():
    out = []
    ground = 430
    out.append(f'<line x1="60" y1="{ground}" x2="840" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # (sales height, profit share)
    cols = [(120, .06), (160, .08), (205, .11), (250, .14), (300, .17), (345, .20)]
    w, gap = 64, 52
    total = len(cols) * w + (len(cols) - 1) * gap
    x0 = 450 - total / 2
    tops = []
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".2"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
            f'<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="6" stroke="{GOLD}" stroke-opacity=".18" stroke-width="1"/></pattern></defs>')
    for i, (h, m) in enumerate(cols):
        x = x0 + i * (w + gap)
        a = .45 + .5 * i / (len(cols) - 1)
        out.append(f'<rect x="{x:.1f}" y="{ground-h}" width="{w}" height="{h}" fill="url(#hatch)" '
                   f'stroke="{GOLD}" stroke-opacity="{a*.7:.2f}" stroke-width="1"/>')
        ph = h * m
        out.append(f'<rect x="{x:.1f}" y="{ground-h:.1f}" width="{w}" height="{ph:.1f}" fill="{GOLD}" fill-opacity="{a*.85:.2f}"/>')
        out.append(f'<line x1="{x-6:.1f}" y1="{ground-h+ph:.1f}" x2="{x+w+6:.1f}" y2="{ground-h+ph:.1f}" '
                   f'stroke="{GOLD}" stroke-opacity="{a*.5:.2f}" stroke-width=".7"/>')
        tops.append((x + w / 2, ground - h - 18))
    lx, ly = tops[-1][0], tops[-1][1] + 18 + 345 * .2 / 2
    out.insert(1, f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="110" fill="url(#glow)"/>')
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in tops)
    out.append(f'<polyline points="{pts}" fill="none" stroke="{GOLD}" stroke-opacity=".4" stroke-width="1.2" '
               f'stroke-dasharray="2 7" stroke-linecap="round"/>')
    for x, y in tops:
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="{GOLD}" fill-opacity=".7"/>')
    xl = x0 + 5 * (w + gap) + w + 14
    font = 'font-family="Inter" font-size="11" letter-spacing="2" fill="#c9a96a"'
    out.append(f'<text x="{xl:.1f}" y="{ground-345+345*.1+4:.1f}" {font} fill-opacity=".85">PROFIT</text>')
    out.append(f'<text x="{xl:.1f}" y="{ground-150:.1f}" {font} fill-opacity=".55">SALES</text>')
    return defs + "".join(out)
