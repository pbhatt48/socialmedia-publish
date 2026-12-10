GOLD = "#c9a96a"


def build():
    ground = 440
    out = []
    # horizon / ground line
    out.append(f'<line x1="70" y1="{ground}" x2="830" y2="{ground}" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1.2"/>')
    # mountain silhouette
    out.append(f'<path d="M300,{ground} L470,170 L520,215 L590,110 L760,{ground}" stroke="{GOLD}" '
               f'stroke-opacity=".75" stroke-width="1.6" fill="none" stroke-linejoin="round"/>')
    # faint distant ridge
    out.append(f'<path d="M520,{ground} L660,280 L720,320 L820,{ground}" stroke="{GOLD}" stroke-opacity=".22" '
               f'stroke-width="1" fill="none"/>')
    # switchback path up the face
    pts = [(360, 425), (560, 380), (430, 320), (560, 270), (480, 215), (575, 160), (590, 118)]
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1.1" stroke-dasharray="2 6" '
               f'fill="none" stroke-linecap="round"/>')
    # anchors + safety line along path
    for x, y in pts[1:-1]:
        out.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+10}" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.2"/>')
        out.append(f'<circle cx="{x}" cy="{y+12}" r="3" fill="none" stroke="{GOLD}" stroke-width="1.2"/>')
    # summit glow + flag
    out.append(f'<circle cx="590" cy="110" r="34" fill="url(#glow)"/>')
    out.append(f'<line x1="590" y1="110" x2="590" y2="78" stroke="{GOLD}" stroke-width="1.4"/>'
               f'<path d="M590,78 L612,85 L590,92Z" fill="{GOLD}" fill-opacity=".85"/>')
    # avoidance: a figure-less flat stone and stillness at the base, far left
    out.append(f'<path d="M120,{ground} q30,-16 60,0" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1.2" fill="none"/>')
    labels = [(150, "AVOIDANCE"), (530, "CONTROL")]
    for tx, lab in labels:
        out.append(f'<line x1="{tx}" y1="{ground+6}" x2="{tx}" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
        out.append(f'<text x="{tx}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="#8a8578">{lab}</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
