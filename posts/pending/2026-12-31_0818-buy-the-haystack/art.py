"""Haystack of fine strands with a single hidden needle: owning the whole instead of hunting for the one. SVG inner markup for 900x520."""
import math, random

GOLD = "#c9a96a"

def build():
    rnd = random.Random(42)
    out = []
    ground = 420
    cx, w, h = 450, 300, 290  # half-width, height of the stack
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    out.append(f'<ellipse cx="{cx}" cy="{ground-110}" rx="260" ry="170" fill="url(#glow)"/>')

    def top(x):
        t = (x - cx) / w
        if abs(t) >= 1:
            return ground
        return ground - h * (1 - t * t) ** 0.62

    # strands: short curved strokes filling the dome
    for _ in range(1500):
        x = cx + rnd.uniform(-w, w)
        yt = top(x)
        if ground - yt < 6:
            continue
        y = rnd.uniform(yt + 3, ground - 2)
        ang = rnd.uniform(-0.9, 0.9) + (0.25 if x > cx else -0.25)
        L = rnd.uniform(12, 34)
        x2 = x + L * math.cos(ang); y2 = y - L * math.sin(ang) * 0.6
        if y2 < top(x2) + 2 or y2 > ground - 1 or abs(x2 - cx) > w - 2:
            continue
        mx = (x + x2) / 2 + rnd.uniform(-4, 4); my = (y + y2) / 2 + rnd.uniform(-4, 4)
        a = rnd.uniform(0.18, 0.6)
        out.append(f'<path d="M{x:.1f},{y:.1f} Q{mx:.1f},{my:.1f} {x2:.1f},{y2:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{a:.2f}" stroke-width="{rnd.uniform(0.5,1.1):.2f}" fill="none" stroke-linecap="round"/>')
    # outline
    pts = " ".join(f"{cx + w*i/60:.1f},{top(cx + w*i/60):.1f}" for i in range(-60, 61))
    out.append(f'<polyline points="{pts}" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.3" fill="none" stroke-linecap="round"/>')
    # loose straws at base
    for _ in range(26):
        x = cx + rnd.uniform(-w - 30, w + 30)
        L = rnd.uniform(10, 26); ang = rnd.uniform(-0.25, 0.25)
        out.append(f'<line x1="{x:.1f}" y1="{ground-1}" x2="{x+L*math.cos(ang):.1f}" y2="{ground-1-abs(L*math.sin(ang)):.1f}" '
                   f'stroke="{GOLD}" stroke-opacity=".35" stroke-width=".7" stroke-linecap="round"/>')
    # the needle, hidden inside
    nx, ny = 545, 305
    out.append(f'<circle cx="{nx}" cy="{ny}" r="24" fill="#121418" fill-opacity=".82"/>')
    out.append(f'<circle cx="{nx}" cy="{ny}" r="24" stroke="{GOLD}" stroke-opacity=".7" stroke-width=".9" fill="none" stroke-dasharray="2 4"/>')
    out.append(f'<line x1="{nx-14}" y1="{ny+8}" x2="{nx+14}" y2="{ny-8}" stroke="#f1dfb4" stroke-width="1.8" stroke-linecap="round"/>')
    lx, ly = 770, 222
    out.append(f'<path d="M{nx+20},{ny-14} L{lx-50},{ly+4} L{lx-6},{ly+4}" stroke="{GOLD}" stroke-opacity=".6" stroke-width=".8" fill="none"/>')
    out.append(f'<text x="{lx}" y="{ly+8}" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">ONE NEEDLE</text>')
    out.append(f'<text x="{cx}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">THE WHOLE MARKET</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
