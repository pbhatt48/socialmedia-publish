"""Book value as a starting point: a solid foundation, with the full enterprise estimated above it."""
GOLD = "#c9a96a"
MUTED = "#8a8578"

def build():
    out = []
    ground = 430
    out.append(f'<line x1="60" y1="{ground}" x2="840" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    L, R = 300, 600
    ftop = ground - 70
    # foundation: solid stone courses (book value)
    out.append(f'<rect x="{L}" y="{ftop}" width="{R-L}" height="70" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.6" fill="{GOLD}" fill-opacity=".06"/>')
    for i, y in enumerate((ftop + 23, ftop + 46)):
        out.append(f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1"/>')
    for row in range(3):
        y0 = ftop + row * 23
        off = 0 if row % 2 == 0 else 30
        for x in range(L + 60 - off, R, 60):
            if L < x < R:
                out.append(f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{min(y0+23, ground)}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # the enterprise above: dashed, estimated structure
    top = 120
    dash = 'stroke-dasharray="3 6" stroke-linecap="round"'
    out.append(f'<path d="M{L+20},{ftop} L{L+20},{top+60} L450,{top} L{R-20},{top+60} L{R-20},{ftop}" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1.3" fill="none" {dash}/>')
    for y in range(ftop - 50, top + 70, -50):
        out.append(f'<line x1="{L+20}" y1="{y}" x2="{R-20}" y2="{y}" stroke="{GOLD}" stroke-opacity=".22" stroke-width="1" {dash}/>')
    for x in (L + 95, 450, R - 95):
        out.append(f'<line x1="{x}" y1="{ftop}" x2="{x}" y2="{top + 60 + (0 if x != 450 else -40)}" stroke="{GOLD}" stroke-opacity=".18" stroke-width="1" {dash}/>')
    # measuring scale on the right
    sx = R + 70
    out.append(f'<line x1="{sx}" y1="{ground}" x2="{sx}" y2="{top}" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1"/>')
    for i, y in enumerate(range(ground, top - 1, -31)):
        w = 10 if i % 2 == 0 else 5
        out.append(f'<line x1="{sx-w}" y1="{y}" x2="{sx}" y2="{y}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1"/>')
    out.append(f'<path d="M{sx},{ftop} L{sx+14},{ftop-6} L{sx+14},{ftop+6}Z" fill="{GOLD}" fill-opacity=".85"/>')
    out.append(f'<path d="M{sx},{top} L{sx+14},{top-6} L{sx+14},{top+6}Z" fill="{GOLD}" fill-opacity=".45"/>')
    out.append(f'<text x="{sx+22}" y="{ftop+5}" font-family="Inter" font-size="12" letter-spacing="3" fill="{MUTED}">START</text>')
    out.append(f'<text x="{sx+22}" y="{top+5}" font-family="Inter" font-size="12" letter-spacing="3" fill="{MUTED}">VALUE?</text>')
    out.append(f'<circle cx="450" cy="{top}" r="40" fill="url(#glow)"/>')
    out.append(f'<text x="450" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="3" fill="{MUTED}">BOOK VALUE</text>')
    out.append(f'<line x1="450" y1="{ground+6}" x2="450" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
