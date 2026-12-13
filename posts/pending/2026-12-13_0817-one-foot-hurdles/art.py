"""One-foot hurdles stepped over in sequence vs. an untouched seven-foot bar. 900x520 viewBox."""

GOLD = "#c9a96a"
GROUND = 420
FT = 40  # pixels per foot


def hurdle(x, alpha):
    h = FT
    w = 34
    return (f'<line x1="{x-w/2}" y1="{GROUND}" x2="{x-w/2}" y2="{GROUND-h}" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<line x1="{x+w/2}" y1="{GROUND}" x2="{x+w/2}" y2="{GROUND-h}" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<rect x="{x-w/2-3}" y="{GROUND-h-4}" width="{w+6}" height="5" rx="1" fill="{GOLD}" fill-opacity="{alpha:.2f}"/>'
            f'<line x1="{x-w/2-6}" y1="{GROUND}" x2="{x-w/2+6}" y2="{GROUND}" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" stroke-width="2"/>'
            f'<line x1="{x+w/2-6}" y1="{GROUND}" x2="{x+w/2+6}" y2="{GROUND}" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" stroke-width="2"/>')


def build():
    out = []
    out.append(f'<line x1="20" y1="{GROUND}" x2="880" y2="{GROUND}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')

    # Hurdles, stepped over one by one
    xs = [110, 210, 310, 410, 510]
    for i, x in enumerate(xs):
        out.append(hurdle(x, 0.55 + 0.08 * i))
    # dotted stepping path: one easy arc over each hurdle
    path = f"M60,{GROUND-6}"
    for x in xs:
        path += f" Q{x},{GROUND-FT*3.2} {x+50},{GROUND-6}"
    path += f" Q585,{GROUND-28} 600,{GROUND-6}"
    out.append(f'<path d="{path}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1.2" stroke-dasharray="2 6" fill="none" stroke-linecap="round"/>')
    # footprints at each landing
    for x in [160, 260, 360, 460, 560]:
        out.append(f'<circle cx="{x}" cy="{GROUND-6}" r="2.4" fill="{GOLD}" fill-opacity=".85"/>')
    out.append(f'<circle cx="600" cy="{GROUND-6}" r="22" fill="url(#glow)"/>'
               f'<circle cx="600" cy="{GROUND-6}" r="4" fill="{GOLD}"/>')

    # Seven-foot high-jump standards, bar untouched
    lx, rx = 700, 840
    top = GROUND - 7 * FT
    for px in (lx, rx):
        out.append(f'<line x1="{px}" y1="{GROUND}" x2="{px}" y2="{top-26}" stroke="{GOLD}" stroke-opacity=".38" stroke-width="1.6"/>'
                   f'<line x1="{px-12}" y1="{GROUND}" x2="{px+12}" y2="{GROUND}" stroke="{GOLD}" stroke-opacity=".38" stroke-width="2"/>')
        for k in range(1, 8):
            out.append(f'<line x1="{px-4}" y1="{GROUND-k*FT}" x2="{px+4}" y2="{GROUND-k*FT}" stroke="{GOLD}" stroke-opacity=".28" stroke-width="1"/>')
    out.append(f'<line x1="{lx}" y1="{top}" x2="{rx}" y2="{top}" stroke="{GOLD}" stroke-opacity=".32" stroke-width="2.2" stroke-linecap="round"/>')

    # height labels
    out.append(f'<text x="110" y="{GROUND+40}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">1 FT</text>')
    out.append(f'<text x="{(lx+rx)/2}" y="{GROUND+40}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">7 FT</text>')

    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
