"""Colonnade that stays level with one column removed: depth of management. 900x520 viewBox."""
GOLD = "#c9a96a"

def column(out, x, top, base, w, alpha, dashed=False):
    dash = ' stroke-dasharray="3 7"' if dashed else ''
    s = f'stroke="{GOLD}" stroke-opacity="{alpha:.2f}" fill="none"{dash}'
    # capital and base blocks
    out.append(f'<rect x="{x-w/2-7}" y="{top}" width="{w+14}" height="9" {s} stroke-width="1.2"/>')
    out.append(f'<rect x="{x-w/2-7}" y="{base-9}" width="{w+14}" height="9" {s} stroke-width="1.2"/>')
    # shaft with flutes
    out.append(f'<line x1="{x-w/2}" y1="{top+9}" x2="{x-w/2}" y2="{base-9}" {s} stroke-width="1.4"/>')
    out.append(f'<line x1="{x+w/2}" y1="{top+9}" x2="{x+w/2}" y2="{base-9}" {s} stroke-width="1.4"/>')
    for f in (-0.25, 0, 0.25):
        out.append(f'<line x1="{x+f*w:.1f}" y1="{top+16}" x2="{x+f*w:.1f}" y2="{base-16}" {s} '
                   f'stroke-opacity="{alpha*0.45:.2f}" stroke-width="0.8"/>')

def build():
    out = []
    ground = 430
    left, right = 190, 710
    top = 190
    # ground / horizon
    out.append(f'<line x1="70" y1="{ground}" x2="830" y2="{ground}" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1"/>')
    # stylobate steps
    for i, (pad, a) in enumerate([(0, .8), (16, .65), (32, .5)]):
        y = ground - 12 * (i + 1)
        out.append(f'<rect x="{left-40+pad}" y="{y}" width="{right-left+80-2*pad}" height="12" '
                   f'stroke="{GOLD}" stroke-opacity="{a}" stroke-width="1.1" fill="none"/>')
    base = ground - 36
    # entablature
    out.append(f'<rect x="{left-40}" y="{top-34}" width="{right-left+80}" height="34" stroke="{GOLD}" '
               f'stroke-opacity=".85" stroke-width="1.4" fill="none"/>')
    out.append(f'<line x1="{left-40}" y1="{top-17}" x2="{right+40}" y2="{top-17}" stroke="{GOLD}" stroke-opacity=".35" stroke-width=".9"/>')
    # pediment
    out.append(f'<path d="M{left-52},{top-34} L450,{top-118} L{right+52},{top-34} Z" stroke="{GOLD}" '
               f'stroke-opacity=".9" stroke-width="1.5" fill="none" stroke-linejoin="round"/>')
    out.append(f'<path d="M{left-14},{top-44} L450,{top-104} L{right+14},{top-44} Z" stroke="{GOLD}" '
               f'stroke-opacity=".3" stroke-width=".9" fill="none"/>')
    # level line indicator under roof (still level)
    n = 7
    xs = [left + i * (right - left) / (n - 1) for i in range(n)]
    for i, x in enumerate(xs):
        if i == 3:
            column(out, x, top, base, 30, 0.38, dashed=True)
            out.append(f'<circle cx="{x}" cy="{(top+base)/2}" r="70" fill="url(#glow)"/>')
        else:
            column(out, x, top, base, 30, 0.9 if i in (0, 6) else 0.75)
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
