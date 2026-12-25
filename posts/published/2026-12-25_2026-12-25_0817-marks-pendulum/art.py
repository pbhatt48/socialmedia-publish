"""Pendulum swinging between euphoria and depression; rarely at rest in the middle. SVG inner markup, 900x520 viewBox."""
import math

GOLD = "#c9a96a"

def build():
    out = []
    px, py, L = 450, 70, 300
    ground = 455
    # thin horizon line
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".4" stroke-width="1"/>')
    # pivot beam
    out.append(f'<line x1="{px-70}" y1="{py}" x2="{px+70}" y2="{py}" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.4" stroke-linecap="round"/>')
    out.append(f'<circle cx="{px}" cy="{py}" r="4" fill="{GOLD}"/>')
    # arc path traced by bob
    amax = math.radians(42)
    pts = []
    for i in range(121):
        a = -amax + 2 * amax * i / 120
        pts.append((px + L * math.sin(a), py + L * math.cos(a)))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".3" stroke-width="1" stroke-dasharray="2 6" fill="none" stroke-linecap="round"/>')
    # ghost positions: dense near extremes (where it lingers), sparse in middle
    n = 15
    for i in range(n):
        t = i / (n - 1)
        a = amax * math.cos(math.pi * t)  # simple harmonic: clusters at ends
        bx, by = px + L * math.sin(a), py + L * math.cos(a)
        op = 0.10 + 0.22 * abs(math.cos(math.pi * t)) ** 2
        out.append(f'<line x1="{px}" y1="{py}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{GOLD}" stroke-opacity="{op:.2f}" stroke-width=".8"/>')
        out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="13" fill="none" stroke="{GOLD}" stroke-opacity="{op+0.08:.2f}" stroke-width=".9"/>')
    # current, solid position near the right extreme
    a = amax * 0.93
    bx, by = px + L * math.sin(a), py + L * math.cos(a)
    out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="40" fill="url(#glow)"/>')
    out.append(f'<line x1="{px}" y1="{py}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.6"/>')
    out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="15" fill="{GOLD}"/>')
    # midpoint marker (fair value) on ground
    out.append(f'<line x1="{px}" y1="{py+L+22}" x2="{px}" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1" stroke-dasharray="1 4"/>')
    out.append(f'<line x1="{px}" y1="{ground-5}" x2="{px}" y2="{ground+5}" stroke="{GOLD}" stroke-opacity=".7"/>')
    # extremes ticks
    lx, rx = px - L * math.sin(amax), px + L * math.sin(amax)
    for x in (lx, rx):
        out.append(f'<line x1="{x:.1f}" y1="{ground-5}" x2="{x:.1f}" y2="{ground+5}" stroke="{GOLD}" stroke-opacity=".6"/>')
    labels = [(lx, "DEPRESSION"), (px, "FAIR VALUE"), (rx, "EUPHORIA")]
    for x, lab in labels:
        out.append(f'<text x="{x:.1f}" y="{ground+34}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578">{lab}</text>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".4"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
