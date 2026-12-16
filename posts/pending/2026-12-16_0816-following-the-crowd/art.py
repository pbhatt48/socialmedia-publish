"""A murmuration of birds sweeping left; one bird holds its own course. Returns SVG inner markup for a 900x520 viewBox."""
import math, random

GOLD = "#c9a96a"

def bird(x, y, s, ang, alpha, w=1.4):
    # simple gull 'v' rotated by ang (degrees); points along +x direction of travel
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f}) scale({s:.2f})">'
            f'<path d="M-10,-8 Q-5,-5 0,0 Q-5,5 -10,8" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" '
            f'stroke-width="{w/s:.2f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')

def build():
    rnd = random.Random(16)
    out = []
    ground = 430
    # horizon
    out.append(f'<line x1="70" y1="{ground}" x2="830" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    for i, (x1, x2) in enumerate([(140, 300), (520, 760)]):
        out.append(f'<line x1="{x1}" y1="{ground+14+i*8}" x2="{x2}" y2="{ground+14+i*8}" stroke="{GOLD}" stroke-opacity=".18" stroke-width="1"/>')
    # flow path of the crowd: a sweeping curve from right to lower-left
    out.append(f'<path d="M820,120 C640,90 520,230 380,250 C260,268 170,330 90,360" stroke="{GOLD}" '
               f'stroke-opacity=".22" stroke-width="1.1" stroke-dasharray="2 7" fill="none" stroke-linecap="round"/>')
    # the crowd: dense cloud along the curve, heading left/down-left
    def curve(t):
        # cubic bezier pieces approximated by two segments
        if t < 0.5:
            u = t / 0.5
            p0, p1, p2, p3 = (820, 120), (640, 90), (520, 230), (380, 250)
        else:
            u = (t - 0.5) / 0.5
            p0, p1, p2, p3 = (380, 250), (260, 268), (170, 330), (90, 360)
        a = (1-u)**3; b = 3*(1-u)**2*u; c = 3*(1-u)*u*u; d = u**3
        return (a*p0[0]+b*p1[0]+c*p2[0]+d*p3[0], a*p0[1]+b*p1[1]+c*p2[1]+d*p3[1])
    for i in range(85):
        t = rnd.uniform(0.04, 0.92)
        cx, cy = curve(t)
        nx, ny = curve(min(t + 0.01, 1))
        ang = math.degrees(math.atan2(ny - cy, nx - cx))
        spread = 46 * math.sin(math.pi * min(max(t, 0.05), 0.95)) + 10
        x = cx + rnd.gauss(0, spread * 0.55)
        y = cy + rnd.gauss(0, spread * 0.45)
        s = rnd.uniform(0.9, 1.5)
        alpha = rnd.uniform(0.3, 0.8)
        out.append(bird(x, y, s, ang + rnd.uniform(-10, 10), alpha, w=1.2))
    # the one bird flying its own way: larger, brighter, heading up-right toward open sky
    out.append('<circle cx="650" cy="300" r="34" fill="url(#glow)"/>')
    out.append(f'<path d="M560,345 C595,330 620,318 640,305" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1.1" '
               f'stroke-dasharray="1 6" fill="none" stroke-linecap="round"/>')
    out.append(bird(654, 296, 2.4, -32, 1.0, w=2.2))
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
