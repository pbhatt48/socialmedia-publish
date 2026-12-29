"""Inversion of reliability: a long chain of interlocking links, with one link left open."""
import math
GOLD = "#c9a96a"
MUTED = "#8a8578"

def build():
    out = []
    ground = 430
    out.append(f'<line x1="60" y1="{ground}" x2="840" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    for px in (110, 790):
        out.append(f'<line x1="{px}" y1="{ground}" x2="{px}" y2="140" stroke="{GOLD}" stroke-opacity=".7" stroke-width="2"/>')
        out.append(f'<line x1="{px-14}" y1="140" x2="{px+14}" y2="140" stroke="{GOLD}" stroke-opacity=".7" stroke-width="2"/>')
    n = 15
    x0, x1 = 160, 740
    step = (x1 - x0) / (n - 1)
    def y_at(x):
        t = (x - x0) / (x1 - x0)
        return 160 + 80 * (1 - (2 * t - 1) ** 2)
    broken = 10
    L, H = 58, 26          # link length along chain, thickness
    for i in range(n):
        x = x0 + i * step
        y = y_at(x)
        dydx = (y_at(x + 1) - y_at(x - 1)) / 2
        ang = math.degrees(math.atan(dydx))
        op = 0.5 + 0.45 * math.sin(math.pi * i / (n - 1))
        side = i % 2 == 1   # odd links seen edge-on
        if i == broken:
            out.append(f'<circle cx="{x}" cy="{y}" r="50" fill="url(#glow)"/>')
            r = H / 2
            a, b = -L/2 + r, L/2 - r
            # open link: a gap cut in its top run
            d = (f'M{-3},{-r} L{a},{-r} A{r},{r} 0 0 0 {a},{r} L{b},{r} A{r},{r} 0 0 0 {b},{-r} L{9},{-r-5}')
            out.append(f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})"><path d="{d}" stroke="{GOLD}" '
                       f'stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
        elif side:
            out.append(f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})"><rect x="{-L/2}" y="-4" width="{L}" height="8" rx="4" '
                       f'stroke="{GOLD}" stroke-opacity="{op:.2f}" stroke-width="2" fill="none"/></g>')
        else:
            out.append(f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})"><rect x="{-L/2}" y="{-H/2}" width="{L}" height="{H}" rx="{H/2}" '
                       f'stroke="{GOLD}" stroke-opacity="{op:.2f}" stroke-width="2" fill="none"/></g>')
    out.append(f'<line x1="110" y1="158" x2="{x0-L/2+4}" y2="{y_at(x0)}" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1.5"/>')
    out.append(f'<line x1="790" y1="158" x2="{x1+L/2-4}" y2="{y_at(x1)}" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1.5"/>')
    bx = x0 + broken * step; by = y_at(bx)
    mx = x0 + 4 * step; my = y_at(mx)
    for tx, ty, lab, o in ((mx, my, "EVERY OTHER VIRTUE", .25), (bx, by, "ONE BROKEN PROMISE", .4)):
        out.append(f'<line x1="{tx}" y1="{ty+30}" x2="{tx}" y2="{ground-52}" stroke="{GOLD}" stroke-opacity="{o}" stroke-width="1" stroke-dasharray="2 6" stroke-linecap="round"/>')
        out.append(f'<text x="{tx}" y="{ground-30}" text-anchor="middle" font-family="Inter" font-size="12" letter-spacing="3" fill="{MUTED}">{lab}</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
