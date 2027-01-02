"""Culture over rule books: a grove bound together by a shared, hidden root web;
a small closed rulebook sits to one side. SVG inner markup for a 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"

def branch(out, rnd, x, y, ang, length, width, depth, alpha):
    if depth == 0 or length < 2:
        return
    x2 = x + length * math.cos(ang)
    y2 = y - length * math.sin(ang)
    out.append(f'<path d="M{x:.1f},{y:.1f} L{x2:.1f},{y2:.1f}" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" '
               f'stroke-width="{width:.2f}" fill="none" stroke-linecap="round"/>')
    for s in (-1, 1):
        branch(out, rnd, x2, y2, ang + s * rnd.uniform(0.3, 0.55), length * rnd.uniform(0.68, 0.78),
               max(width * 0.7, 0.35), depth - 1, alpha)

def build():
    rnd = random.Random(5)
    out = []
    ground = 330
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    trees = [(330, 0.75), (430, 1.0), (540, 0.85), (640, 1.1), (740, 0.7)]
    for i, (x, s) in enumerate(trees):
        trunk = 70 * s
        out.append(f'<path d="M{x-5*s:.1f},{ground} L{x-2*s:.1f},{ground-trunk:.1f} L{x+2*s:.1f},{ground-trunk:.1f} L{x+5*s:.1f},{ground} Z" '
                   f'fill="{GOLD}" fill-opacity=".8"/>')
        for a in (math.pi/2 + 0.45, math.pi/2, math.pi/2 - 0.45):
            branch(out, rnd, x, ground - trunk, a, 40 * s, 2.2 * s, 6, 0.8)
    # root web: each tree's roots reach neighbours, forming one network
    nodes = []
    for x, s in trees:
        for k in range(5):
            nodes.append((x + rnd.uniform(-60, 60), ground + 25 + rnd.uniform(0, 110)))
    for x, s in trees:
        for nx, ny in nodes:
            d = math.hypot(nx - x, ny - ground)
            if d < 130:
                cx = (x + nx) / 2 + rnd.uniform(-15, 15)
                out.append(f'<path d="M{x},{ground} Q{cx:.1f},{ground + 10:.1f} {nx:.1f},{ny:.1f}" stroke="{GOLD}" '
                           f'stroke-opacity="{0.55 - d/400:.2f}" stroke-width="0.9" fill="none"/>')
    for i, (ax, ay) in enumerate(nodes):
        for bx, by in nodes[i+1:]:
            d = math.hypot(ax - bx, ay - by)
            if 30 < d < 75:
                out.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{GOLD}" '
                           f'stroke-opacity="{0.34 - d/320:.2f}" stroke-width="0.7"/>')
        out.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="1.6" fill="{GOLD}" fill-opacity=".6"/>')
    # small closed rulebook, left, resting on the ground
    bx, bw, bh = 130, 64, 86
    by = ground - bh
    out.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="2" fill="none" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.3"/>')
    out.append(f'<line x1="{bx+9}" y1="{by}" x2="{bx+9}" y2="{ground}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1"/>')
    for j in range(5):
        yy = by + 20 + j * 11
        out.append(f'<line x1="{bx+20}" y1="{yy}" x2="{bx+bw-10}" y2="{yy}" stroke="{GOLD}" stroke-opacity=".3" stroke-width="0.9"/>')
    # labels
    out.append(f'<text x="{bx+bw/2}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">RULES</text>')
    out.append(f'<text x="535" y="{ground+180}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">CULTURE</text>')
    return "".join(out)
