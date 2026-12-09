"""Lens focusing scattered rays to one point: concentration as intensity of thought. 900x520 viewBox."""
import random

GOLD = "#c9a96a"

def build():
    out = []
    rnd = random.Random(1993)
    ground = 440
    lx, cy = 430, 230          # lens centre
    fx = 720                   # focal point x
    out.append(f'<line x1="30" y1="{ground}" x2="870" y2="{ground}" stroke="{GOLD}" stroke-opacity=".4" stroke-width="1"/>')
    # scattered field of faint points on the left (many shallow glances)
    for _ in range(46):
        x = rnd.uniform(50, 250); y = rnd.uniform(70, 390)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(1.2,2.4):.1f}" fill="{GOLD}" fill-opacity="{rnd.uniform(.15,.45):.2f}"/>')
    # incoming parallel rays, refracted to the focal point
    n = 13
    for i in range(n):
        y = cy - 150 + 300 * i / (n - 1)
        a = 0.18 + 0.5 * (1 - abs(i - (n - 1) / 2) / ((n - 1) / 2))
        out.append(f'<path d="M270,{y:.1f} L{lx},{y:.1f} L{fx},{cy}" stroke="{GOLD}" stroke-opacity="{a:.2f}" '
                   f'stroke-width="0.9" fill="none" stroke-linecap="round"/>')
    # lens
    out.append(f'<path d="M{lx},{cy-170} Q{lx+46},{cy} {lx},{cy+170} Q{lx-46},{cy} {lx},{cy-170} Z" '
               f'fill="{GOLD}" fill-opacity=".07" stroke="{GOLD}" stroke-opacity=".85" stroke-width="1.6"/>')
    out.append(f'<line x1="{lx}" y1="{cy+170}" x2="{lx}" y2="{ground}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1.2"/>')
    out.append(f'<line x1="{lx-22}" y1="{ground}" x2="{lx+22}" y2="{ground}" stroke="{GOLD}" stroke-opacity=".7" stroke-width="2"/>')
    # focal point: glow + concentric rings
    out.append(f'<circle cx="{fx}" cy="{cy}" r="70" fill="url(#glow)"/>')
    for r, a in ((12, .7), (26, .45), (44, .28), (66, .15)):
        out.append(f'<circle cx="{fx}" cy="{cy}" r="{r}" fill="none" stroke="{GOLD}" stroke-opacity="{a}" stroke-width="1"/>')
    out.append(f'<circle cx="{fx}" cy="{cy}" r="4.5" fill="{GOLD}"/>')
    out.append(f'<line x1="{fx}" y1="{cy+66}" x2="{fx}" y2="{ground}" stroke="{GOLD}" stroke-opacity=".25" stroke-dasharray="2 6"/>')
    for tx, lab in ((150, "BREADTH"), (lx, "THOUGHT"), (fx, "CONVICTION")):
        out.append(f'<line x1="{tx}" y1="{ground+6}" x2="{tx}" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
        out.append(f'<text x="{tx}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="#8a8578">{lab}</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".5"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
