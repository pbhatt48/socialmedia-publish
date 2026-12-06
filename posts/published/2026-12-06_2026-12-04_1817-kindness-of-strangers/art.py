"""A self-standing tower over a deep reserve, beside structures propped up by borrowed supports.
Financial independence: never depend on the kindness of strangers. SVG inner markup for 900x520."""
GOLD = "#c9a96a"

def line(x1, y1, x2, y2, a, w=1.0, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD}" '
            f'stroke-opacity="{a:.2f}" stroke-width="{w}" stroke-linecap="round"{d}/>')

def propped(out, x, ground, w, h, lean, a):
    # a thin, leaning frame held up by external braces
    top_l, top_r = x + lean, x + w + lean
    out.append(f'<path d="M{x},{ground} L{top_l},{ground-h} L{top_r},{ground-h} L{x+w},{ground}" '
               f'stroke="{GOLD}" stroke-opacity="{a:.2f}" stroke-width="1" fill="none" stroke-linejoin="round"/>')
    for i in range(1, 4):
        yy = ground - h * i / 4
        out.append(line(x + lean * i / 4, yy, x + w + lean * i / 4, yy, a * 0.6, 0.7))
    # braces from outside
    bx = top_r + 40 if lean > 0 else top_l - 40
    out.append(line(top_r if lean > 0 else top_l, ground - h * 0.7, bx + (20 if lean > 0 else -20), ground, a * 0.9, 0.9, "3 4"))
    out.append(line(top_r if lean > 0 else top_l, ground - h * 0.35, bx, ground, a * 0.7, 0.8, "3 4"))

def build():
    out = []
    ground = 330
    cx = 450
    # ground line
    out.append(line(40, ground, 860, ground, 0.45))
    # deep reserve below the tower: a cistern of calm water lines
    rw, rd = 150, 120
    out.append(f'<path d="M{cx-rw},{ground+8} L{cx-rw},{ground+rd} Q{cx-rw},{ground+rd+14} {cx-rw+14},{ground+rd+14} '
               f'L{cx+rw-14},{ground+rd+14} Q{cx+rw},{ground+rd+14} {cx+rw},{ground+rd} L{cx+rw},{ground+8}" '
               f'stroke="{GOLD}" stroke-opacity=".5" stroke-width="1.1" fill="none"/>')
    for i in range(9):
        y = ground + 30 + i * 11
        inset = 10 + (i % 2) * 18
        out.append(line(cx - rw + inset, y, cx + rw - inset, y, 0.18 + 0.05 * i, 0.9))
    out.append(f'<text x="{cx}" y="{ground+rd+44}" text-anchor="middle" font-family="Inter" font-size="12" '
               f'letter-spacing="4" fill="#8a8578">RESERVES</text>')
    # foundation piers into the reserve walls
    out.append(line(cx - 70, ground, cx - 70, ground + 8, 0.7, 1.2))
    out.append(line(cx + 70, ground, cx + 70, ground + 8, 0.7, 1.2))
    # the tower: solid, plumb, self-supporting
    tw_b, tw_t, th = 70, 46, 250
    top = ground - th
    out.append(f'<path d="M{cx-tw_b},{ground} L{cx-tw_t},{top} L{cx+tw_t},{top} L{cx+tw_b},{ground} Z" '
               f'fill="{GOLD}" fill-opacity=".07" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.6" stroke-linejoin="round"/>')
    # coursed masonry
    for i in range(1, 14):
        y = ground - th * i / 14
        half = tw_b - (tw_b - tw_t) * i / 14
        out.append(line(cx - half, y, cx + half, y, 0.22 + 0.02 * (i % 3), 0.7))
    # battlements
    for k in range(-2, 3):
        x = cx + k * 19
        out.append(f'<rect x="{x-6}" y="{top-14}" width="12" height="14" fill="none" stroke="{GOLD}" stroke-opacity=".85" stroke-width="1.2"/>')
    # doorway and a single lit window
    out.append(f'<path d="M{cx-12},{ground} L{cx-12},{ground-30} Q{cx},{ground-44} {cx+12},{ground-30} L{cx+12},{ground}" '
               f'stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.2" fill="none"/>')
    out.append(f'<circle cx="{cx}" cy="{top+60}" r="30" fill="url(#glow)"/>')
    out.append(f'<rect x="{cx-5}" y="{top+48}" width="10" height="22" rx="5" fill="{GOLD}" fill-opacity=".85"/>')
    # plumb line beside the tower: it stands true on its own
    out.append(line(cx + tw_b + 26, top + 10, cx + tw_b + 26, ground - 24, 0.35, 0.8))
    out.append(f'<path d="M{cx+tw_b+26},{ground-24} l-4,8 l4,8 l4,-8 Z" fill="{GOLD}" fill-opacity=".55"/>')
    # propped, leaning structures in the distance
    propped(out, 110, ground, 46, 150, 14, 0.30)
    propped(out, 215, ground, 34, 105, -10, 0.22)
    propped(out, 710, ground, 50, 170, -16, 0.30)
    propped(out, 625, ground, 30, 95, 9, 0.20)
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".5"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
