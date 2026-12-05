"""Holding a course: one steady path to a guiding star while wandering paths drift away. 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"

def build():
    out = []
    ground = 420
    sx, sy = 450, 96  # guiding star
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".5"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # wandering paths: start at the walker and drift off
    rnd = random.Random(5)
    x0, y0 = 450, ground
    for i, (tx, alpha) in enumerate([(120, .26), (230, .32), (690, .32), (800, .26), (330, .2), (590, .2)]):
        pts = [(x0, y0)]
        n = 7
        for k in range(1, n + 1):
            t = k / n
            x = x0 + (tx - x0) * t + rnd.uniform(-34, 34) * math.sin(t * math.pi)
            y = y0 - (y0 - 150 - rnd.uniform(0, 90)) * t * (0.9 + 0.1 * t)
            pts.append((x, y))
        d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f} " + " ".join(
            f"Q{pts[k][0]:.1f},{pts[k][1]:.1f} {(pts[k][0]+pts[k+1][0])/2:.1f},{(pts[k][1]+pts[k+1][1])/2:.1f}"
            for k in range(1, len(pts) - 1))
        out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity="{alpha}" stroke-width="1" '
                   f'stroke-dasharray="2 6" fill="none" stroke-linecap="round"/>')
    # the steady path
    out.append(f'<line x1="{x0}" y1="{ground}" x2="{sx}" y2="{sy+26}" stroke="{GOLD}" stroke-opacity=".85" '
               f'stroke-width="1.6" stroke-linecap="round"/>')
    # milestones along the steady path
    for k in range(1, 6):
        y = ground - (ground - sy - 26) * k / 6
        out.append(f'<line x1="{x0-7}" y1="{y:.1f}" x2="{x0+7}" y2="{y:.1f}" stroke="{GOLD}" stroke-opacity="{.25+.1*k:.2f}" stroke-width="1"/>')
    # walker marker at the base
    out.append(f'<circle cx="{x0}" cy="{ground}" r="5" fill="{GOLD}"/>')
    # star
    out.append(f'<circle cx="{sx}" cy="{sy}" r="60" fill="url(#glow)"/>')
    r1, r2 = 26, 4.5
    pts = []
    for k in range(8):
        a = -math.pi / 2 + k * math.pi / 4
        r = r1 if k % 2 == 0 else r2
        pts.append(f"{sx + r*math.cos(a):.1f},{sy + r*math.sin(a):.1f}")
    out.append(f'<polygon points="{" ".join(pts)}" fill="{GOLD}"/>')
    out.append(f'<circle cx="{sx}" cy="{sy}" r="38" stroke="{GOLD}" stroke-opacity=".25" fill="none"/>')
    # faint background stars
    for x, y, r, a in [(150, 70, 1.4, .35), (260, 140, 1, .25), (700, 60, 1.6, .35), (780, 160, 1, .25), (590, 190, 1.1, .2), (90, 210, 1, .2), (330, 50, 1.2, .3), (840, 100, 1.1, .25)]:
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{GOLD}" fill-opacity="{a}"/>')
    out.append(f'<text x="450" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
               f'letter-spacing="3" fill="#8a8578">HOLD THE COURSE</text>')
    return defs + "".join(out)
