"""Iceberg: a small visible tip of analysis above the waterline, a vast hidden mass of psychology below.
Returns SVG inner markup for a 900x520 viewBox."""
import random

GOLD = "#c9a96a"

def build():
    rnd = random.Random(5)
    out = []
    water = 170
    cx = 450
    # tip (above water)
    tip = [(cx - 95, water), (cx - 60, water - 62), (cx - 22, water - 88), (cx + 8, water - 120),
           (cx + 40, water - 78), (cx + 78, water - 50), (cx + 100, water)]
    # body (below water)
    body = [(cx + 100, water), (cx + 175, water + 60), (cx + 245, water + 150), (cx + 225, water + 245),
            (cx + 140, water + 310), (cx + 20, water + 330), (cx - 120, water + 305),
            (cx - 225, water + 230), (cx - 250, water + 130), (cx - 185, water + 55), (cx - 95, water)]
    def poly(pts, op, w, fill_op):
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
        out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity="{op}" stroke-width="{w}" '
                   f'fill="{GOLD}" fill-opacity="{fill_op}" stroke-linejoin="round"/>')
    # facets inside body
    inner = [(cx - 40, water + 70), (cx + 80, water + 110), (cx - 130, water + 160),
             (cx + 30, water + 210), (cx + 150, water + 200), (cx - 60, water + 270)]
    poly(body, ".55", 1.2, ".035")
    for (x1, y1) in inner:
        for (x2, y2) in rnd.sample(body + inner, 3):
            if (x1, y1) != (x2, y2):
                out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{GOLD}" '
                           f'stroke-opacity="{rnd.uniform(.08,.22):.2f}" stroke-width=".8"/>')
    poly(tip, ".95", 1.6, ".14")
    for (x2, y2) in [(cx - 22, water - 88), (cx + 40, water - 78)]:
        out.append(f'<line x1="{cx+8}" y1="{water}" x2="{x2}" y2="{y2}" stroke="{GOLD}" stroke-opacity=".45" stroke-width=".9"/>')
    # waterline
    out.append(f'<line x1="30" y1="{water}" x2="870" y2="{water}" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1"/>')
    for i, y in enumerate((water + 14, water + 30)):
        x0 = 60 + i * 30
        segs = "".join(f'<line x1="{x}" y1="{y}" x2="{x+28}" y2="{y}" stroke="{GOLD}" stroke-opacity="{.22 - i*.08:.2f}" stroke-width=".8"/>'
                       for x in range(x0, 860, 90) if abs(x + 14 - cx) > 280)
        out.append(segs)
    # labels
    lab = 'font-family="Inter" font-size="13" letter-spacing="3" fill="#8a8578"'
    out.append(f'<line x1="{cx+60}" y1="{water-95}" x2="{cx+150}" y2="{water-95}" stroke="{GOLD}" stroke-opacity=".4" stroke-width=".8"/>')
    out.append(f'<text x="{cx+160}" y="{water-90}" {lab}>ANALYSIS</text>')
    out.append(f'<line x1="{cx+235}" y1="{water+260}" x2="{cx+300}" y2="{water+260}" stroke="{GOLD}" stroke-opacity=".4" stroke-width=".8"/>')
    out.append(f'<text x="{cx+310}" y="{water+265}" {lab}>PSYCHOLOGY</text>')
    return "".join(out)
