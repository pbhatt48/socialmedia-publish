"""A path that stumbles but climbs: mistakes along the way vs. the flat line of never starting.
Returns SVG inner markup for a 900x520 viewBox."""
GOLD = "#c9a96a"

def build():
    out = []
    ground = 420
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # the flat line of never investing: dashed, faint, stays on the ground
    out.append(f'<line x1="110" y1="{ground-4}" x2="800" y2="{ground-4}" stroke="{GOLD}" stroke-opacity=".28" '
               f'stroke-width="1.2" stroke-dasharray="3 8" stroke-linecap="round"/>')
    # stumbling-but-rising path
    pts = [(110, 404), (180, 372), (215, 392), (290, 330), (330, 356), (400, 290), (450, 318),
           (520, 236), (565, 262), (640, 182), (690, 200), (760, 118), (800, 96)]
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.8" fill="none" '
               f'stroke-linejoin="round" stroke-linecap="round"/>')
    # soft echo of the path
    d2 = "M" + " L".join(f"{x},{y+10}" for x, y in pts)
    out.append(f'<path d="{d2}" stroke="{GOLD}" stroke-opacity=".18" stroke-width="1" fill="none" stroke-linejoin="round"/>')
    # mark each stumble (local lows) with a small open ring: the mistakes
    for x, y in [pts[2], pts[4], pts[6], pts[8], pts[10]]:
        out.append(f'<circle cx="{x}" cy="{y}" r="5" fill="none" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1.1"/>')
    # thin verticals down to the ground from the stumbles
    for x, y in [pts[2], pts[4], pts[6], pts[8], pts[10]]:
        out.append(f'<line x1="{x}" y1="{y+6}" x2="{x}" y2="{ground}" stroke="{GOLD}" stroke-opacity=".12" stroke-width="1"/>')
    # start point and summit
    out.append(f'<circle cx="110" cy="404" r="4" fill="{GOLD}"/>')
    out.append(f'<circle cx="800" cy="96" r="30" fill="url(#glow)"/><circle cx="800" cy="96" r="5" fill="{GOLD}"/>')
    # labels
    for x, y, t in [(800, 54, "INVESTED"), (800, ground+40, "NEVER STARTED")]:
        out.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="#8a8578">{t}</text>')
    out.append(f'<text x="390" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
               f'letter-spacing="3" fill="#8a8578">MISTAKES</text>')
    out.append(f'<line x1="390" y1="{ground+22}" x2="390" y2="{ground+8}" stroke="{GOLD}" stroke-opacity=".4"/>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
