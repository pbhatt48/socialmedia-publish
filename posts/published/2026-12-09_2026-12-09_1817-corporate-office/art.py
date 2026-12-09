"""Three headquarters of rising grandeur beside shrinking shareholder coin stacks. 900x520 viewBox."""
GOLD = "#c9a96a"
G = 410

def ln(x1, y1, x2, y2, o=0.8, w=1.2):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD}" '
            f'stroke-opacity="{o:.2f}" stroke-width="{w:.2f}" stroke-linecap="round"/>')

def rect(x, y, w, h, o=0.8, sw=1.2):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="none" stroke="{GOLD}" '
            f'stroke-opacity="{o:.2f}" stroke-width="{sw:.2f}"/>')

def coins(cx, n):
    out = []
    for i in range(n):
        y = G - 7 - i * 9
        out.append(f'<ellipse cx="{cx}" cy="{y:.1f}" rx="17" ry="4.5" fill="#0f0f10" stroke="{GOLD}" '
                   f'stroke-opacity="{0.55 + 0.4 * (i == n - 1):.2f}" stroke-width="1.1"/>')
    return out

def modest(cx):
    w, h = 64, 46
    x, y = cx - w / 2, G - h
    out = [rect(x, y, w, h, 0.7),
           f'<path d="M{x-6},{y} L{cx},{y-22} L{x+w+6},{y}" fill="none" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.2"/>',
           rect(cx - 7, G - 20, 14, 20, 0.5, 1)]
    for wx in (x + 9, x + w - 21):
        out.append(rect(wx, y + 12, 12, 10, 0.45, 0.9))
    return out

def office(cx):
    w, h = 110, 150
    x, y = cx - w / 2, G - h
    out = [rect(x, y, w, h, 0.75)]
    for r in range(8):
        for c in range(5):
            out.append(rect(x + 10 + c * 19.5, y + 10 + r * 16.5, 10, 9, 0.28 + 0.1 * ((r + c) % 2), 0.8))
    out.append(rect(cx - 12, G - 18, 24, 18, 0.6, 1))
    out.append(ln(cx, y, cx, y - 26, 0.6, 1))
    out.append(f'<path d="M{cx},{y-26} l14,4 l-14,4 Z" fill="{GOLD}" fill-opacity=".55"/>')
    return out

def palace(cx):
    out = []
    w = 250
    x = cx - w / 2
    # stepped plinth
    for i, inset in enumerate((0, 8, 16)):
        out.append(ln(x + inset, G - i * 6, x + w - inset, G - i * 6, 0.7, 1.1))
    base = G - 12
    top = base - 130
    # colonnade
    for i in range(9):
        px = x + 30 + i * 23.75
        out.append(ln(px, base, px, top + 8, 0.75, 2.4))
        out.append(ln(px - 5, top + 8, px + 5, top + 8, 0.6, 1))
        out.append(ln(px - 5, base - 2, px + 5, base - 2, 0.5, 1))
    out.append(ln(x + 18, top, x + w - 18, top, 0.85, 1.4))
    out.append(ln(x + 18, top + 6, x + w - 18, top + 6, 0.5, 1))
    # pediment
    out.append(f'<path d="M{x+12},{top} L{cx},{top-52} L{x+w-12},{top} Z" fill="none" stroke="{GOLD}" stroke-opacity=".85" stroke-width="1.4"/>')
    out.append(f'<path d="M{x+34},{top-6} L{cx},{top-40} L{x+w-34},{top-6} Z" fill="none" stroke="{GOLD}" stroke-opacity=".35" stroke-width="1"/>')
    # dome
    dt = top - 52
    out.append(rect(cx - 34, dt - 22, 68, 22, 0.6, 1.1))
    out.append(f'<path d="M{cx-34},{dt-22} A34,34 0 0 1 {cx+34},{dt-22}" fill="none" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.3"/>')
    for k in (-18, 0, 18):
        out.append(f'<path d="M{cx+k},{dt-22} Q{cx+k*0.5},{dt-48} {cx},{dt-56}" fill="none" stroke="{GOLD}" stroke-opacity=".3" stroke-width=".9"/>')
    out.append(ln(cx, dt - 56, cx, dt - 84, 0.7, 1.1))
    out.append(f'<path d="M{cx},{dt-84} l18,5 l-18,5 Z" fill="{GOLD}" fill-opacity=".7"/>')
    out.append(f'<circle cx="{cx}" cy="{top-60}" r="120" fill="url(#glow)"/>')
    return out

def label(x, t):
    return (f'<text x="{x}" y="{G+38}" text-anchor="middle" font-family="Inter" font-size="12" '
            f'letter-spacing="3" fill="#8a8578">{t}</text>')

def build():
    out = [ln(30, G, 870, G, 0.45, 1)]
    out += modest(110) + coins(178, 12)
    out += office(370) + coins(450, 5)
    out += palace(700) + coins(845, 1)
    for tx in (140, 410, 735):
        out.append(ln(tx, G + 6, tx, G + 14, 0.5, 1))
    out += [label(140, "MODEST"), label(410, "COMFORTABLE"), label(735, "EXTRAVAGANT")]
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".12"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
