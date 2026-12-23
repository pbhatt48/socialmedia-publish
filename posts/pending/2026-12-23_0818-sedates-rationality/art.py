"""A balance tipped by a heap of easy coins: effortless money outweighing reason. SVG for a 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"
MUTED = "#8a8578"


def coin(x, y, rx=22, ry=6.5, alpha=0.9):
    return (f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx}" ry="{ry}" fill="#0f0f0f" '
            f'stroke="{GOLD}" stroke-opacity="{alpha:.2f}" stroke-width="1.2"/>')


def pan(out, cx, top, width=170, depth=26):
    # chains from hook to pan rim
    hx, hy = cx, top - 150
    out.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="4" fill="none" stroke="{GOLD}" stroke-width="1.3"/>')
    for dx, op in ((-width / 2, .55), (0, .25), (width / 2, .55)):
        out.append(f'<line x1="{hx:.1f}" y1="{hy+4:.1f}" x2="{cx+dx:.1f}" y2="{top:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{op}" stroke-width="1"/>')
    out.append(f'<path d="M{cx-width/2:.1f},{top:.1f} Q{cx:.1f},{top+depth*2:.1f} {cx+width/2:.1f},{top:.1f}" '
               f'fill="none" stroke="{GOLD}" stroke-width="1.6"/>')
    out.append(f'<line x1="{cx-width/2:.1f}" y1="{top:.1f}" x2="{cx+width/2:.1f}" y2="{top:.1f}" stroke="{GOLD}" '
               f'stroke-opacity=".5" stroke-width="1"/>')
    return hx, hy


def build():
    out = []
    ground = 470
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # stand
    px, ptop = 450, 110
    out.append(f'<path d="M{px-70},{ground} Q{px},{ground-22} {px+70},{ground} Z" fill="{GOLD}" fill-opacity=".18" '
               f'stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.2"/>')
    out.append(f'<line x1="{px}" y1="{ground-12}" x2="{px}" y2="{ptop}" stroke="{GOLD}" stroke-width="2.4"/>')
    out.append(f'<path d="M{px-9},{ptop+6} L{px},{ptop-12} L{px+9},{ptop+6} Z" fill="{GOLD}"/>')
    # tilted beam (left side down)
    tilt = math.radians(14)
    half = 230
    lx, ly = px - half * math.cos(tilt), ptop + half * math.sin(tilt)
    rx, ry = px + half * math.cos(tilt), ptop - half * math.sin(tilt)
    out.append(f'<line x1="{lx:.1f}" y1="{ly:.1f}" x2="{rx:.1f}" y2="{ry:.1f}" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round"/>')
    out.append(f'<circle cx="{px}" cy="{ptop}" r="6" fill="#0f0f0f" stroke="{GOLD}" stroke-width="1.6"/>')
    # level reference: where the beam should sit
    out.append(f'<line x1="{px-half}" y1="{ptop}" x2="{px+half}" y2="{ptop}" stroke="{GOLD}" stroke-opacity=".28" '
               f'stroke-width="1" stroke-dasharray="2 7" stroke-linecap="round"/>')
    # pans hang 150 below beam ends
    lpan = ly + 150
    rpan = ry + 150
    pan(out, lx, lpan)
    pan(out, rx, rpan)
    # heap of coins on left pan
    rnd = random.Random(5)
    rows = [(-54, 0), (-18, 0), (18, 0), (54, 0), (-36, -1), (0, -1), (36, -1), (-18, -2), (18, -2), (0, -3)]
    for dx, lvl in rows:
        base = lpan - 2 + lvl * 0
        for k in range(rnd.randint(2, 4) if lvl == 0 else rnd.randint(1, 3)):
            yy = lpan + 4 - (abs(lvl) * 11) - k * 7 - (14 if lvl else 0)
            out.append(coin(lx + dx + rnd.uniform(-2, 2), yy, alpha=.55 + .1 * k))
    # a single small weight on the right pan: reason
    wx = rx
    out.append(f'<path d="M{wx-16},{rpan} L{wx-11},{rpan-26} L{wx+11},{rpan-26} L{wx+16},{rpan} Z" fill="{GOLD}" fill-opacity=".85"/>')
    out.append(f'<path d="M{wx-6},{rpan-26} Q{wx},{rpan-38} {wx+6},{rpan-26}" fill="none" stroke="{GOLD}" stroke-width="1.6"/>')
    # labels
    out.append(f'<text x="{lx:.1f}" y="{lpan+58:.1f}" text-anchor="middle" font-family="Inter" font-size="13" '
               f'letter-spacing="3" fill="{MUTED}">EASY MONEY</text>')
    out.append(f'<text x="{rx:.1f}" y="{rpan+58:.1f}" text-anchor="middle" font-family="Inter" font-size="13" '
               f'letter-spacing="3" fill="{MUTED}">REASON</text>')
    return "".join(out)
