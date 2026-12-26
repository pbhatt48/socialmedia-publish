"""Interlocking gear train: a business turns only as well as its people mesh. SVG inner markup for a 900x520 viewBox."""
import math

GOLD = "#c9a96a"
MODULE = 7.0  # pitch radius per tooth: r = MODULE * N / 2

def gear(cx, cy, n, phase, alpha, width):
    r = MODULE * n / 2
    ro, ri = r + MODULE * 0.9, r - MODULE * 1.1
    pts = []
    step = 2 * math.pi / n
    for i in range(n):
        a = phase + i * step
        for frac, rad in ((0.0, ri), (0.18, ro), (0.47, ro), (0.65, ri)):
            t = a + frac * step
            pts.append(f"{cx + rad * math.cos(t):.1f},{cy + rad * math.sin(t):.1f}")
    out = [f'<polygon points="{" ".join(pts)}" fill="none" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" '
           f'stroke-width="{width}" stroke-linejoin="round"/>']
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.55:.1f}" fill="none" stroke="{GOLD}" stroke-opacity="{alpha*0.45:.2f}" stroke-width=".8"/>')
    spokes = 6 if n > 20 else 4
    for k in range(spokes):
        t = phase + k * 2 * math.pi / spokes
        out.append(f'<line x1="{cx + r*0.14*math.cos(t):.1f}" y1="{cy + r*0.14*math.sin(t):.1f}" '
                   f'x2="{cx + r*0.55*math.cos(t):.1f}" y2="{cy + r*0.55*math.sin(t):.1f}" '
                   f'stroke="{GOLD}" stroke-opacity="{alpha*0.5:.2f}" stroke-width=".8"/>')
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{max(r*0.1,3):.1f}" fill="{GOLD}" fill-opacity="{alpha:.2f}"/>')
    return out, r

def build():
    out = []
    ground = 440
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # chain of gears: (teeth, angle from previous gear in degrees, alpha, stroke)
    spec = [(12, None, .55, 1.0), (18, -20, .7, 1.1), (36, 12, .95, 1.4), (20, -12, .75, 1.1), (14, 18, .6, 1.0), (10, -25, .45, .9)]
    centers = []
    cx, cy = 0, 0
    prev_r = None
    for i, (n, ang, a, w) in enumerate(spec):
        r = MODULE * n / 2
        if prev_r is not None:
            d = prev_r + r
            t = math.radians(ang)
            cx, cy = cx + d * math.cos(t), cy + d * math.sin(t)
        centers.append((cx, cy, n, a, w, r))
        prev_r = r
    xs = [c[0] - c[5] for c in centers] + [c[0] + c[5] for c in centers]
    ys = [c[1] + c[5] for c in centers]
    dx = 450 - (min(xs) + max(xs)) / 2
    dy = (ground - 14) - max(ys) - MODULE
    phase = 0.0
    for i, (x, y, n, a, w, r) in enumerate(centers):
        if i > 0:
            px, py, pn = centers[i-1][0], centers[i-1][1], centers[i-1][2]
            t = math.atan2(y - py, x - px)
            prev_phase = phase
            # align a tooth gap of this gear with a tooth of the previous one
            k = (t - prev_phase) / (2 * math.pi / pn)
            phase = (t + math.pi) - (math.floor(k) - k) * (2 * math.pi / pn) * pn / n * -1 + math.pi / n
        g, _ = gear(x + dx, y + dy, n, phase, a, w)
        out += g
    big = centers[2]
    out.insert(1, f'<circle cx="{big[0]+dx:.1f}" cy="{big[1]+dy:.1f}" r="{big[5]*1.5:.1f}" fill="url(#glow)"/>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".22"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
