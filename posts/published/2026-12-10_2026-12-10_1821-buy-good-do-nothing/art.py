"""Three-step discipline: select quality, weigh price, then let it grow undisturbed. 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"


def branch(out, rnd, x, y, ang, length, width, depth, spread, alpha):
    if depth == 0 or length < 2:
        return
    x2 = x + length * math.cos(ang)
    y2 = y - length * math.sin(ang)
    bend = rnd.uniform(-0.18, 0.18)
    cx = (x + x2) / 2 + length * bend * math.sin(ang)
    cy = (y + y2) / 2 + length * bend * math.cos(ang)
    out.append(f'<path d="M{x:.1f},{y:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}" stroke="{GOLD}" '
               f'stroke-opacity="{alpha:.2f}" stroke-width="{width:.2f}" fill="none" stroke-linecap="round"/>')
    n = 2 if depth > 2 else rnd.choice([2, 3])
    for i in range(n):
        da = spread * (i / (n - 1) - 0.5) * 2 + rnd.uniform(-0.25, 0.25)
        branch(out, rnd, x2, y2, ang + da, length * rnd.uniform(0.66, 0.8),
               max(width * 0.68, 0.35), depth - 1, spread, alpha)


def build():
    out = []
    ground = 400
    out.append(f'<line x1="60" y1="{ground}" x2="840" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')

    # 1. Buy good companies: a field of candidates, one ringed
    rnd = random.Random(3)
    cx0, cy0 = 170, 300
    chosen = (186, 292)
    for _ in range(46):
        a = rnd.uniform(0, 2 * math.pi)
        r = 78 * math.sqrt(rnd.random())
        x, y = cx0 + r * math.cos(a), cy0 + r * math.sin(a) * 0.9
        if math.hypot(x - chosen[0], y - chosen[1]) < 16:
            continue
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(1.6, 3.2):.1f}" fill="{GOLD}" '
                   f'fill-opacity="{rnd.uniform(.15, .4):.2f}"/>')
    out.append(f'<circle cx="{chosen[0]}" cy="{chosen[1]}" r="26" fill="url(#glow)"/>')
    out.append(f'<circle cx="{chosen[0]}" cy="{chosen[1]}" r="5" fill="{GOLD}"/>')
    out.append(f'<circle cx="{chosen[0]}" cy="{chosen[1]}" r="13" fill="none" stroke="{GOLD}" stroke-width="1.2"/>')

    # 2. Don't overpay: balance, value pan heavier than price pan
    bx, top = 430, 230
    out.append(f'<line x1="{bx}" y1="{ground}" x2="{bx}" y2="{top}" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.6"/>')
    out.append(f'<path d="M{bx-24},{ground} L{bx},{ground-12} L{bx+24},{ground}" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1.2" fill="none"/>')
    tilt = math.radians(9)
    L = 80
    lx, ly = bx - L * math.cos(tilt), top + L * math.sin(tilt)   # value side (down)
    rx, ry = bx + L * math.cos(tilt), top - L * math.sin(tilt)   # price side (up)
    out.append(f'<line x1="{lx:.1f}" y1="{ly:.1f}" x2="{rx:.1f}" y2="{ry:.1f}" stroke="{GOLD}" stroke-width="1.6"/>')
    out.append(f'<circle cx="{bx}" cy="{top}" r="4" fill="{GOLD}"/>')
    for px, py, w, mass in ((lx, ly, 34, 3), (rx, ry, 34, 1)):
        pan = py + 70
        out.append(f'<path d="M{px:.1f},{py:.1f} L{px-w:.1f},{pan:.1f} M{px:.1f},{py:.1f} L{px+w:.1f},{pan:.1f}" '
                   f'stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
        out.append(f'<path d="M{px-w-4:.1f},{pan:.1f} Q{px:.1f},{pan+16:.1f} {px+w+4:.1f},{pan:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity=".85" stroke-width="1.4" fill="none"/>')
        for i in range(mass):
            out.append(f'<rect x="{px-9-(mass-1)*10+i*20:.1f}" y="{pan-14:.1f}" width="14" height="12" '
                       f'fill="{GOLD}" fill-opacity="{.75 if mass > 1 else .35}"/>')
    out.append(f'<text x="{lx:.1f}" y="{ly+112:.1f}" text-anchor="middle" font-family="Inter" font-size="11" letter-spacing="2" fill="#8a8578">VALUE</text>')
    out.append(f'<text x="{rx:.1f}" y="{ry+112:.1f}" text-anchor="middle" font-family="Inter" font-size="11" letter-spacing="2" fill="#8a8578">PRICE</text>')

    # 3. Do nothing: the chosen seed grown into a tree, left alone
    tx = 715
    rnd = random.Random(23)
    s = 0.82
    trunk = 70 * s
    out.append(f'<circle cx="{tx}" cy="{ground-140}" r="95" fill="url(#glow)" opacity=".5"/>')
    out.append(f'<path d="M{tx-6*s:.1f},{ground} C{tx-4*s:.1f},{ground-trunk*0.5:.1f} {tx-3*s:.1f},{ground-trunk*0.8:.1f} {tx:.1f},{ground-trunk:.1f} '
               f'C{tx+3*s:.1f},{ground-trunk*0.8:.1f} {tx+4*s:.1f},{ground-trunk*0.5:.1f} {tx+6*s:.1f},{ground} Z" fill="{GOLD}" fill-opacity=".8"/>')
    for a in (math.pi/2 + 0.55, math.pi/2 + 0.15, math.pi/2 - 0.2, math.pi/2 - 0.6):
        branch(out, rnd, tx, ground - trunk, a, 50 * s, 2.8 * s, 7, 0.5, 0.85)

    # faint dotted thread linking the three steps
    out.insert(0, f'<path d="M{chosen[0]},{chosen[1]+16} C300,380 360,385 {bx-30},{ground-4} M{bx+30},{ground-4} C580,390 640,392 {tx-10},{ground-4}" '
                  f'stroke="{GOLD}" stroke-opacity=".3" stroke-width="1.1" stroke-dasharray="2 7" fill="none" stroke-linecap="round"/>')

    for x, lab in ((170, "BUY GOOD"), (430, "DON’T OVERPAY"), (715, "DO NOTHING")):
        out.append(f'<line x1="{x}" y1="{ground+6}" x2="{x}" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
        out.append(f'<text x="{x}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="#8a8578">{lab}</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
