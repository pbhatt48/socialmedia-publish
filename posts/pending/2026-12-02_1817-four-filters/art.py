"""Four filters: many candidate businesses fall through four successive screens; one passes. Returns SVG inner markup for a 900x520 viewBox."""
import random

GOLD = "#c9a96a"

def build():
    rnd = random.Random(1977)
    out = []
    ground = 470
    out.append(f'<line x1="60" y1="{ground}" x2="840" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # four screens, narrowing toward the centre
    screens = [(120, 260), (200, 195), (280, 130), (360, 70)]  # (y, half-width)
    labels = ["UNDERSTANDABLE", "PROSPECTS", "PEOPLE", "PRICE"]
    cx = 450
    counts = [60, 30, 14, 6]
    for i, ((y, hw), lab) in enumerate(zip(screens, labels)):
        op = 0.45 + i * 0.15
        out.append(f'<line x1="{cx-hw}" y1="{y}" x2="{cx+hw}" y2="{y}" stroke="{GOLD}" stroke-opacity="{op:.2f}" stroke-width="1.4"/>')
        # fine mesh ticks
        n = int(hw * 2 / 14)
        for k in range(n + 1):
            x = cx - hw + k * (2 * hw / n)
            out.append(f'<line x1="{x:.1f}" y1="{y-3}" x2="{x:.1f}" y2="{y+3}" stroke="{GOLD}" stroke-opacity="{op*0.6:.2f}" stroke-width=".8"/>')
        out.append(f'<text x="{cx+hw+16}" y="{y+4}" font-family="Inter" font-size="11" letter-spacing="2" fill="{GOLD}" fill-opacity=".7">{i+1} · {lab}</text>' if i % 2 == 0 else
                   f'<text x="{cx-hw-16}" y="{y+4}" text-anchor="end" font-family="Inter" font-size="11" letter-spacing="2" fill="{GOLD}" fill-opacity=".7">{lab} · {i+1}</text>')
        # candidates resting on this screen (rejected), sitting just above it
        for _ in range(counts[i]):
            x = rnd.uniform(cx - hw + 8, cx + hw - 8)
            if abs(x - cx) < 10:
                continue
            yy = y - rnd.uniform(6, 22)
            r = rnd.uniform(1.6, 3.2)
            out.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="{r:.1f}" fill="{GOLD}" fill-opacity="{rnd.uniform(.18,.45):.2f}"/>')
    # many candidates arriving from above
    for _ in range(45):
        x = rnd.uniform(cx - 260, cx + 260)
        yy = rnd.uniform(44, 92)
        out.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="{rnd.uniform(1.2,2.6):.1f}" fill="{GOLD}" fill-opacity="{rnd.uniform(.12,.3):.2f}"/>')
    # the single path through
    out.append(f'<path d="M{cx},70 L{cx},{ground-24}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1" stroke-dasharray="2 6" stroke-linecap="round"/>')
    out.append(f'<circle cx="{cx}" cy="{ground-14}" r="30" fill="url(#glow)"/>')
    out.append(f'<circle cx="{cx}" cy="{ground-14}" r="9" fill="{GOLD}"/>')
    out.append(f'<circle cx="{cx}" cy="{ground-14}" r="16" fill="none" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1"/>')
    return "\n".join(out)
