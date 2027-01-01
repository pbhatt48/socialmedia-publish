"""A known past line reaching 'today', then a fan of possible futures diverging and fading: investing is dealing with the future."""
import math, random

GOLD = "#c9a96a"


def build():
    rnd = random.Random(42)
    out = []
    ground = 430
    x0, xt, xe = 90, 330, 810
    yt = 255
    # thin horizon / ground line
    out.append(f'<line x1="60" y1="{ground}" x2="840" y2="{ground}" stroke="{GOLD}" stroke-opacity=".35" stroke-width="1"/>')
    # the known past: one slightly wandering, solid path
    pts = []
    for i in range(0, 25):
        x = x0 + (xt - x0) * i / 24
        y = yt + 28 * math.sin(i / 3.1) * (1 - i / 24) + 18 * (1 - i / 24)
        pts.append((x, y))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    # cone of possibility (dashed)
    for sgn in (-1, 1):
        out.append(f'<path d="M{xt},{yt} Q{(xt+xe)/2:.0f},{yt + sgn*45} {xe},{yt + sgn*165}" stroke="{GOLD}" '
                   f'stroke-opacity=".3" stroke-width="1" stroke-dasharray="2 7" fill="none" stroke-linecap="round"/>')
    # fan of possible futures, fading with distance
    n = 17
    for k in range(n):
        t = k / (n - 1) * 2 - 1  # -1..1
        end_y = yt + t * 145 + rnd.uniform(-10, 10)
        segs = 40
        prev = (xt, yt)
        phase = rnd.uniform(0, 6.28)
        for i in range(1, segs + 1):
            u = i / segs
            x = xt + (xe - 20 - xt) * u
            y = yt + (end_y - yt) * (u ** 1.5) + 9 * u * math.sin(phase + u * 9)
            alpha = (0.75 - 0.6 * u) * (1 - 0.35 * abs(t))
            w = 1.3 - 0.8 * u
            out.append(f'<line x1="{prev[0]:.1f}" y1="{prev[1]:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{GOLD}" '
                       f'stroke-opacity="{alpha:.2f}" stroke-width="{w:.2f}" stroke-linecap="round"/>')
            prev = (x, y)
        out.append(f'<circle cx="{prev[0]:.1f}" cy="{prev[1]:.1f}" r="1.6" fill="{GOLD}" fill-opacity="{0.18*(1-0.4*abs(t)):.2f}"/>')
    # 'today' marker with glow
    out.append(f'<circle cx="{xt}" cy="{yt}" r="34" fill="url(#glow)"/>')
    out.append(f'<circle cx="{xt}" cy="{yt}" r="5" fill="{GOLD}"/>')
    out.append(f'<line x1="{xt}" y1="{yt+14}" x2="{xt}" y2="{ground}" stroke="{GOLD}" stroke-opacity=".35" stroke-dasharray="2 5"/>')
    for tx, lab in [(x0 + 30, "KNOWN"), (xt, "TODAY"), (700, "UNKNOWABLE")]:
        out.append(f'<line x1="{tx}" y1="{ground+6}" x2="{tx}" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
        out.append(f'<text x="{tx}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="#8a8578">{lab}</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
