"""Glamorous towers vs. one plain, sturdy factory: the perfectly boring business.
Returns SVG inner markup for a 900x520 viewBox."""

GOLD = "#c9a96a"
GREY = "#8a8578"


def line(x1, y1, x2, y2, op, w=1.0):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{GOLD}" '
            f'stroke-opacity="{op}" stroke-width="{w}" stroke-linecap="round"/>')


def tower(x, w, h, ground, op, spire=0, floors=8):
    top = ground - h
    out = [f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="none" stroke="{GOLD}" '
           f'stroke-opacity="{op}" stroke-width="1"/>']
    if spire:
        cx = x + w / 2
        out.append(f'<path d="M{x + w*0.25},{top} L{cx},{top - spire} L{x + w*0.75},{top}" fill="none" '
                   f'stroke="{GOLD}" stroke-opacity="{op}" stroke-width="1"/>')
        out.append(line(cx, top - spire, cx, top - spire - 18, op, 0.8))
    step = h / floors
    for i in range(1, floors):
        out.append(line(x + 4, top + i * step, x + w - 4, top + i * step, op * 0.45, 0.6))
    return "".join(out)


def build():
    ground = 420
    out = [line(30, ground, 870, ground, 0.45)]

    # Left: crowded, glamorous skyline drawn faintly (the exciting, crowded trade)
    out.append(tower(70, 42, 250, ground, 0.28, spire=40, floors=14))
    out.append(tower(122, 34, 320, ground, 0.34, spire=55, floors=18))
    out.append(tower(166, 48, 210, ground, 0.24, floors=10))
    out.append(tower(224, 30, 285, ground, 0.30, spire=30, floors=16))
    out.append(tower(264, 44, 180, ground, 0.22, floors=9))
    # faint price spikes above the towers
    out.append(f'<path d="M70,110 L110,70 L140,95 L180,40 L215,85 L250,60 L300,120" fill="none" '
               f'stroke="{GOLD}" stroke-opacity=".22" stroke-width="1" stroke-dasharray="3 5"/>')

    # Right: one plain, sturdy factory, drawn in full gold
    fx, fw, fh = 520, 280, 120
    top = ground - fh
    # sawtooth roof
    teeth = 5
    tw = fw / teeth
    d = f"M{fx},{top}"
    for i in range(teeth):
        x0 = fx + i * tw
        d += f" L{x0},{top - 34} L{x0 + tw},{top}"
    out.append(f'<path d="{d}" fill="none" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.4" stroke-linejoin="round"/>')
    for i in range(teeth):
        x0 = fx + i * tw
        out.append(line(x0 + 3, top - 28, x0 + 3, top - 4, 0.45, 0.8))
    out.append(f'<rect x="{fx}" y="{top}" width="{fw}" height="{fh}" fill="{GOLD}" fill-opacity=".05" '
               f'stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.4"/>')
    # chimney with a thin, steady wisp
    cx = fx + fw - 40
    out.append(f'<rect x="{cx}" y="{top - 90}" width="18" height="{90 - 20}" fill="none" stroke="{GOLD}" '
               f'stroke-opacity=".85" stroke-width="1.2"/>')
    out.append(f'<path d="M{cx + 9},{top - 98} C{cx + 18},{top - 112} {cx},{top - 122} {cx + 10},{top - 136} '
               f'S{cx + 22},{top - 150} {cx + 14},{top - 160}" fill="none" stroke="{GOLD}" '
               f'stroke-opacity=".35" stroke-width="1"/>')
    # windows
    for r in range(2):
        for c in range(6):
            wx = fx + 22 + c * 40
            wy = top + 22 + r * 34
            if c == 2 and r == 1:
                continue
            out.append(f'<rect x="{wx}" y="{wy}" width="22" height="18" fill="none" stroke="{GOLD}" '
                       f'stroke-opacity=".55" stroke-width="0.9"/>')
    # door
    out.append(f'<rect x="{fx + 100}" y="{ground - 44}" width="34" height="44" fill="none" stroke="{GOLD}" '
               f'stroke-opacity=".75" stroke-width="1.1"/>')
    # steady upward line above the factory: slow, compounding
    out.append(f'<path d="M500,150 C600,140 700,110 830,60" fill="none" stroke="{GOLD}" '
               f'stroke-opacity=".6" stroke-width="1.3" stroke-linecap="round"/>')
    out.append(f'<circle cx="830" cy="60" r="3" fill="{GOLD}"/>')
    out.append(f'<circle cx="830" cy="60" r="18" fill="url(#glow)"/>')

    # labels
    for x, lab in ((190, "EXCITING"), (660, "BORING")):
        out.append(line(x, ground + 6, x, ground + 14, 0.5))
        out.append(f'<text x="{x}" y="{ground + 40}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="{GREY}">{lab}</text>')

    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
