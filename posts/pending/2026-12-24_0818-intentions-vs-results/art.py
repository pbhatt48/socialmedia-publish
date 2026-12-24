"""Intentions vs results: a dashed intended path, a realized path, and periodic checkpoints measuring the gap."""
import math

GOLD = "#c9a96a"

def intent(x):
    t = (x - 90) / 720
    return 400 - 300 * t ** 1.35

def result(x):
    t = (x - 90) / 720
    wob = 18 * math.sin(t * 9.5) * (0.4 + t) + 22 * t
    return intent(x) + 14 + wob

def build():
    out = []
    ground = 420
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    out.append(f'<line x1="30" y1="{ground}" x2="870" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # intended path (dashed)
    pts = " ".join(f"{x},{intent(x):.1f}" for x in range(90, 811, 6))
    out.append(f'<polyline points="{pts}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1.3" '
               f'stroke-dasharray="2 7" fill="none" stroke-linecap="round"/>')
    # realized path (solid) with faint echo lines
    for off, op, w in ((6, .10, .8), (3, .2, .9), (0, .9, 1.8)):
        pts = " ".join(f"{x},{result(x)+off:.1f}" for x in range(90, 811, 4))
        out.append(f'<polyline points="{pts}" stroke="{GOLD}" stroke-opacity="{op}" stroke-width="{w}" fill="none" stroke-linecap="round"/>')
    # start point
    out.append(f'<circle cx="90" cy="{result(90):.1f}" r="22" fill="url(#glow)"/>')
    out.append(f'<circle cx="90" cy="{result(90):.1f}" r="4" fill="{GOLD}"/>')
    # checkpoints
    for i, x in enumerate((234, 378, 522, 666, 810)):
        yi, yr = intent(x), result(x)
        out.append(f'<line x1="{x}" y1="{min(yi,yr)-14:.1f}" x2="{x}" y2="{ground}" stroke="{GOLD}" stroke-opacity=".16" stroke-width="1"/>')
        top, bot = min(yi, yr), max(yi, yr)
        out.append(f'<path d="M{x-7},{top:.1f} H{x+7} M{x-7},{bot:.1f} H{x+7} M{x},{top:.1f} V{bot:.1f}" '
                   f'stroke="{GOLD}" stroke-opacity=".75" stroke-width="1.2" fill="none"/>')
        out.append(f'<circle cx="{x}" cy="{yi:.1f}" r="3.2" fill="none" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1"/>')
        out.append(f'<circle cx="{x}" cy="{yr:.1f}" r="3.4" fill="{GOLD}"/>')
        out.append(f'<line x1="{x}" y1="{ground+6}" x2="{x}" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
        out.append(f'<text x="{x}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="#8a8578">{"CHECK " if i == 0 else ""}{i+1}</text>')
    # legend
    lx, ly = 110, 92
    out.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+34}" y2="{ly}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1.3" stroke-dasharray="2 7" stroke-linecap="round"/>')
    out.append(f'<text x="{lx+46}" y="{ly+4}" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">INTENTIONS</text>')
    out.append(f'<line x1="{lx}" y1="{ly+26}" x2="{lx+34}" y2="{ly+26}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.8"/>')
    out.append(f'<text x="{lx+46}" y="{ly+30}" font-family="Inter" font-size="12" letter-spacing="3" fill="#8a8578">RESULTS</text>')
    return defs + "".join(out)
