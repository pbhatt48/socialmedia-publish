"""Sustained growth vs. a spurt: a long, steadily rising sales curve across many years,
beside a faint one-time boom that flattens out. Returns SVG inner markup for a 900x520 viewBox."""
import math
GOLD = "#c9a96a"

def build():
    out = []
    ground = 420
    x0, x1 = 110, 790
    out.append(f'<line x1="50" y1="{ground}" x2="850" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # year ticks along the ground
    for i in range(11):
        x = x0 + i * (x1 - x0) / 10
        out.append(f'<line x1="{x:.1f}" y1="{ground}" x2="{x:.1f}" y2="{ground+8}" stroke="{GOLD}" stroke-opacity=".35" stroke-width="1"/>')
    # sales bars: rising year after year (the runway)
    for i in range(11):
        x = x0 + i * (x1 - x0) / 10
        h = 30 * math.exp(0.2 * i)
        out.append(f'<line x1="{x:.1f}" y1="{ground}" x2="{x:.1f}" y2="{ground-h:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{0.12 + 0.03*i:.2f}" stroke-width="7" stroke-linecap="butt"/>')
    # the sustained-growth curve
    pts = []
    for k in range(101):
        t = k / 100
        x = x0 + t * (x1 - x0)
        y = ground - 30 * math.exp(0.2 * 10 * t)
        pts.append((x, y))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.8" fill="none" stroke-linecap="round"/>')
    # the one-time spurt: jumps early, then flattens
    sp = []
    for k in range(101):
        t = k / 100
        x = x0 + t * (x1 - x0)
        y = ground - 30 - 120 * (1 - math.exp(-t * 9))
        sp.append((x, y))
    d2 = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in sp)
    out.append(f'<path d="{d2}" stroke="{GOLD}" stroke-opacity=".35" stroke-width="1.2" fill="none" '
               f'stroke-dasharray="3 7" stroke-linecap="round"/>')
    # endpoints
    ex, ey = pts[-1]
    out.append(f'<circle cx="{x0}" cy="{ground-30}" r="4" fill="{GOLD}"/>')
    out.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="30" fill="url(#glow)"/><circle cx="{ex:.1f}" cy="{ey:.1f}" r="5" fill="{GOLD}"/>')
    # labels
    lab = 'text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578"'
    out.append(f'<text x="{ex:.1f}" y="{ey-34:.1f}" {lab}>RUNWAY</text>')
    out.append(f'<text x="330" y="{sp[30][1]-20:.1f}" {lab}>ONE-TIME SPURT</text>')
    out.append(f'<text x="450" y="{ground+44}" {lab}>SEVERAL YEARS</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
