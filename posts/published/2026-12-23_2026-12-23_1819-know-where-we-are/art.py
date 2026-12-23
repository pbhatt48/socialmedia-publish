"""Market cycle: the past drawn firm, the future dissolving into dashes, with a 'you are here' marker."""
import math

GOLD = "#c9a96a"

def build():
    out = []
    ground = 430
    x0, x1, xnow = 70, 830, 470
    def y(x):
        t = (x - x0) / (x1 - x0)
        return 285 - 105 * math.sin(t * 2 * math.pi * 1.6 + 0.4) * (0.85 + 0.15 * t)
    # horizon / ground line
    out.append(f'<line x1="50" y1="{ground}" x2="850" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # faint fill under the past
    pts = " ".join(f"{x},{y(x):.1f}" for x in range(x0, xnow + 1, 4))
    out.append(f'<polygon points="{x0},{ground} {pts} {xnow},{ground}" fill="url(#fade)"/>')
    # past: solid, getting brighter toward the present
    for x in range(x0, xnow, 4):
        a = 0.25 + 0.75 * (x - x0) / (xnow - x0)
        out.append(f'<line x1="{x}" y1="{y(x):.1f}" x2="{x+4}" y2="{y(x+4):.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{a:.2f}" stroke-width="2" stroke-linecap="round"/>')
    # future: several faint possible paths fanning out
    for k, amp in enumerate([-0.9, -0.45, 0, 0.5, 1.0]):
        d = []
        for x in range(xnow, x1 + 1, 6):
            s = (x - xnow) / (x1 - xnow)
            d.append(f"{x},{min(y(x) + amp * 85 * s * s, ground - 22):.1f}")
        op = 0.5 if amp == 0 else 0.22
        out.append(f'<polyline points="{" ".join(d)}" fill="none" stroke="{GOLD}" stroke-opacity="{op}" '
                   f'stroke-width="1.2" stroke-dasharray="2 7" stroke-linecap="round"/>')
    # present marker
    yn = y(xnow)
    out.append(f'<circle cx="{xnow}" cy="{yn:.1f}" r="34" fill="url(#glow)"/>')
    out.append(f'<circle cx="{xnow}" cy="{yn:.1f}" r="13" fill="none" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1"/>')
    out.append(f'<circle cx="{xnow}" cy="{yn:.1f}" r="5" fill="{GOLD}"/>')
    out.append(f'<line x1="{xnow}" y1="{yn+18:.1f}" x2="{xnow}" y2="{ground}" stroke="{GOLD}" stroke-opacity=".5" '
               f'stroke-width="1" stroke-dasharray="3 5"/>')
    # ticks and labels
    for tx, lab in [(x0 + 10, "BEHIND"), (xnow, "HERE"), (x1 - 10, "AHEAD ?")]:
        out.append(f'<line x1="{tx}" y1="{ground+6}" x2="{tx}" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
        out.append(f'<text x="{tx}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="#8a8578">{lab}</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{GOLD}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity=".08"/></linearGradient></defs>')
    return defs + "".join(out)
