"""Never risk permanent loss: a sturdy cairn of stones on solid ground, well back from a cliff edge
that drops into a fading chasm, with a low rope barrier at the edge. SVG inner markup, 900x520 viewBox."""
import random

GOLD = "#c9a96a"


def build():
    out = []
    ground = 360
    edge = 600
    # solid ground up to the cliff edge
    out.append(f'<line x1="70" y1="{ground}" x2="{edge}" y2="{ground}" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1.2"/>')
    # cliff face falling away, rendered as fading strata
    rnd = random.Random(11)
    x = edge
    pts = [(edge, ground)]
    for i in range(1, 15):
        x += rnd.uniform(-7, 11)
        pts.append((x, ground + i * 9))
    d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.4" fill="none" stroke-linejoin="round"/>')
    for i in range(1, 10):
        y = ground + i * 13
        a = .36 - i * .034
        out.append(f'<line x1="{edge+18+i*6}" y1="{y}" x2="{830-i*8}" y2="{y}" stroke="{GOLD}" stroke-opacity="{a:.2f}" '
                   f'stroke-width="1" stroke-dasharray="1 {4+i*2}" stroke-linecap="round"/>')
    # far ledge, faint, across the gap
    out.append(f'<line x1="760" y1="{ground}" x2="830" y2="{ground}" stroke="{GOLD}" stroke-opacity=".2" stroke-width="1"/>')
    # low rope barrier along the edge
    posts = [480, 535, 590]
    for px in posts:
        out.append(f'<line x1="{px}" y1="{ground}" x2="{px}" y2="{ground-44}" stroke="{GOLD}" stroke-width="1.8"/>')
        out.append(f'<circle cx="{px}" cy="{ground-44}" r="2.2" fill="{GOLD}"/>')
    for a, b in zip(posts, posts[1:]):
        out.append(f'<path d="M{a},{ground-40} Q{(a+b)/2},{ground-28} {b},{ground-40}" stroke="{GOLD}" '
                   f'stroke-opacity=".7" stroke-width="1.1" fill="none"/>')
    # cairn of stacked stones, well back from the edge
    cx = 300
    stones = [(150, 44), (126, 38), (102, 34), (80, 30), (60, 26), (42, 22), (28, 18)]
    y = ground
    for i, (w, h) in enumerate(stones):
        off = rnd.uniform(-4, 4) if i else 0
        cy = y - h / 2
        op = .9 - i * .06
        out.append(f'<ellipse cx="{cx+off:.1f}" cy="{cy:.1f}" rx="{w/2}" ry="{h/2}" fill="{GOLD}" fill-opacity="{op*.16:.2f}" '
                   f'stroke="{GOLD}" stroke-opacity="{op:.2f}" stroke-width="1.5"/>')
        y -= h - 2
    top = y
    out.insert(0, f'<circle cx="{cx}" cy="{top+50}" r="170" fill="url(#glow)"/>')
    # footprints/path: a dotted walking line that approaches, then turns back from the edge
    out.append(f'<path d="M110,{ground-8} C170,{ground-8} 200,{ground-8} 215,{ground-8}" stroke="{GOLD}" stroke-opacity=".35" '
               f'stroke-width="1.2" stroke-dasharray="2 7" stroke-linecap="round" fill="none"/>')
    out.append(f'<path d="M388,{ground-8} C420,{ground-8} 445,{ground-10} 455,{ground-26} C462,{ground-42} 440,{ground-60} 405,{ground-62}" '
               f'stroke="{GOLD}" stroke-opacity=".35" stroke-width="1.2" stroke-dasharray="2 7" stroke-linecap="round" fill="none"/>')
    for tx, lab in [(cx, "CAPITAL"), (715, "PERMANENT LOSS")]:
        out.append(f'<text x="{tx}" y="{ground+40 if tx == cx else ground+150}" text-anchor="middle" font-family="Inter" '
                   f'font-size="13" letter-spacing="3" fill="#8a8578">{lab}</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".3"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
