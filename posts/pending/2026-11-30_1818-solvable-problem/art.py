"""A marvelous business (classical temple) under a single passing storm, with the
price trace dipping once and recovering. Returns SVG inner markup for a 900x520 viewBox."""
import math

GOLD = "#c9a96a"


def line(x1, y1, x2, y2, op=0.9, w=1.2):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD}" '
            f'stroke-opacity="{op:.2f}" stroke-width="{w:.2f}" stroke-linecap="round"/>')


def temple(out, cx, ground):
    w = 300
    left, right = cx - w / 2, cx + w / 2
    # stepped base (stylobate)
    for i, (inset, h) in enumerate([(0, 10), (12, 10), (24, 10)]):
        y = ground - (i + 1) * h
        out.append(f'<rect x="{left+inset-24:.1f}" y="{y:.1f}" width="{w-2*inset+48:.1f}" height="{h}" '
                   f'fill="none" stroke="{GOLD}" stroke-opacity="{0.75-0.1*i:.2f}" stroke-width="1.1"/>')
    base_top = ground - 30
    col_h = 150
    n = 7
    for i in range(n):
        x = left + 18 + i * (w - 36) / (n - 1)
        out.append(f'<rect x="{x-9:.1f}" y="{base_top-col_h:.1f}" width="18" height="{col_h}" fill="none" '
                   f'stroke="{GOLD}" stroke-opacity=".85" stroke-width="1.1"/>')
        for f in (-4, 0, 4):
            out.append(line(x + f, base_top - col_h + 6, x + f, base_top - 6, 0.28, 0.6))
        out.append(f'<rect x="{x-13:.1f}" y="{base_top-col_h-6:.1f}" width="26" height="6" fill="{GOLD}" fill-opacity=".55"/>')
    top = base_top - col_h - 6
    # entablature
    out.append(f'<rect x="{left-6:.1f}" y="{top-22:.1f}" width="{w+12:.1f}" height="22" fill="none" '
               f'stroke="{GOLD}" stroke-opacity=".85" stroke-width="1.1"/>')
    out.append(line(left - 6, top - 11, right + 6, top - 11, 0.35, 0.7))
    # pediment
    peak = top - 22 - 62
    out.append(f'<path d="M{left-16:.1f},{top-22:.1f} L{cx:.1f},{peak:.1f} L{right+16:.1f},{top-22:.1f} Z" '
               f'fill="{GOLD}" fill-opacity=".06" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.3"/>')
    out.append(f'<path d="M{left+14:.1f},{top-29:.1f} L{cx:.1f},{peak+14:.1f} L{right-14:.1f},{top-29:.1f}" '
               f'fill="none" stroke="{GOLD}" stroke-opacity=".35" stroke-width=".8"/>')
    return peak


def cloud(out, cx, cy, s=1.0):
    bumps = [(-70, 8, 30), (-34, -12, 36), (6, -22, 42), (48, -8, 34), (80, 10, 24)]
    d = ""
    for bx, by, r in bumps:
        d += (f'M{cx+(bx-r)*s:.1f},{cy+by*s:.1f} a{r*s:.1f},{r*s:.1f} 0 0,1 {2*r*s:.1f},0 ')
    out.append(f'<path d="{d}" fill="none" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.2"/>')
    out.append(line(cx - 100 * s, cy + 18 * s, cx + 104 * s, cy + 18 * s, 0.7, 1.2))
    # rain
    for i in range(11):
        x = cx - 86 * s + i * 17 * s
        y0 = cy + 30 * s + (i % 3) * 6
        out.append(line(x, y0, x - 7, y0 + 26 + (i % 2) * 8, 0.32, 0.9))
    # one bolt
    bx, by = cx + 18 * s, cy + 24 * s
    out.append(f'<path d="M{bx:.1f},{by:.1f} l-12,30 l11,-2 l-14,34" fill="none" stroke="{GOLD}" '
               f'stroke-opacity=".9" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>')


def build():
    out = []
    ground = 430
    cx = 450
    # price trace: steady, one sharp dip, full recovery and beyond
    pts = []
    for i in range(0, 181):
        x = 40 + i * 4.6
        t = i / 180
        base = 300 - 150 * t
        dip = 120 * math.exp(-((t - 0.52) / 0.06) ** 2)
        wob = 5 * math.sin(i * 0.9) + 3 * math.sin(i * 0.37)
        pts.append((x, base + dip + wob))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<path d="{d}" fill="none" stroke="{GOLD}" stroke-opacity=".22" stroke-width="1.2" '
               f'stroke-dasharray="2 5" stroke-linecap="round"/>')
    out.append(line(20, ground, 880, ground, 0.45, 1))
    temple(out, cx, ground)
    cloud(out, cx + 10, 70, 0.95)
    # marker at the trough of the dip
    tx, ty = max(pts, key=lambda p: p[1])
    out.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="3.2" fill="{GOLD}"/>')
    out.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="14" fill="url(#glow)"/>')
    for x, lab in [(150, "SOUND"), (450, "ONE-TIME SHOCK"), (750, "SOLVED")]:
        out.append(line(x, ground + 6, x, ground + 14, 0.5, 1))
        out.append(f'<text x="{x}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="#8a8578">{lab}</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".5"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
