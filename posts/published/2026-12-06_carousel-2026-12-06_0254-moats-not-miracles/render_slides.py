"""Build slides.json (text + line art) and render each slide to a numbered JPEG."""
import io, json, math, pathlib, random
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = pathlib.Path(__file__).parent.resolve()
G = "#c9a96a"
MUTE = "#8a8578"


def ln(x1, y1, x2, y2, o=.6, w=1.2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{G}" '
            f'stroke-opacity="{o}" stroke-width="{w}" stroke-linecap="round"{d}/>')


def label(x, y, t, anchor="middle", size=13, fill=MUTE):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Inter" font-size="{size}" '
            f'letter-spacing="3" fill="{fill}">{t}</text>')


def art_globe():
    """Hook: the world, wired up - a globe of meridians with a network of glowing nodes."""
    cx, cy, r = 450, 245, 190
    o = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{G}" stroke-opacity=".7" stroke-width="1.4"/>']
    for k in range(1, 6):
        rx = r * math.cos(k * math.pi / 12)
        o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx:.1f}" ry="{r}" fill="none" stroke="{G}" stroke-opacity=".22" stroke-width="1"/>')
    for k in range(-3, 4):
        y = cy + r * math.sin(k * math.pi / 8)
        hw = r * math.cos(k * math.pi / 8)
        o.append(ln(cx - hw, y, cx + hw, y, o=.2, w=1))
    rnd = random.Random(4)
    pts = []
    for _ in range(14):
        a, d = rnd.uniform(0, 2 * math.pi), r * math.sqrt(rnd.uniform(.05, .85))
        pts.append((cx + d * math.cos(a), cy + d * math.sin(a)))
    for i, p in enumerate(pts):
        for q in pts[i + 1:]:
            if math.dist(p, q) < 150:
                o.append(ln(*p, *q, o=.35, w=.9))
    for p in pts:
        o.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="3.2" fill="{G}"/>')
    o.append(ln(140, 455, 760, 455, o=.4, w=1))
    return "".join(o)


def art_stall():
    """News: revenue run-rate climbs then goes flat, under a dashed target line; the gap is marked."""
    o = [ln(80, 420, 830, 420, o=.45), ln(80, 60, 80, 420, o=.25)]
    path = "M80,400 C230,390 330,330 450,250 C520,205 560,170 600,165 L800,163"
    o.append(f'<path d="{path}" fill="none" stroke="{G}" stroke-width="2.4" stroke-linecap="round"/>')
    o.append(f'<path d="M450,250 C520,205 580,140 800,60" fill="none" stroke="{G}" stroke-opacity=".45" stroke-width="1.4" stroke-dasharray="3 8"/>')
    o.append(ln(800, 70, 800, 155, o=.8, w=1))
    o.append(ln(792, 70, 808, 70, o=.8)); o.append(ln(792, 155, 808, 155, o=.8))
    o.append(label(820, 118, "≈ −20%", anchor="start", size=15, fill=G))
    o.append(label(690, 52, "INTERNAL Q4 TARGET", size=12))
    o.append(label(640, 196, "$50B RUN-RATE", size=12))
    o.append(f'<circle cx="600" cy="165" r="5" fill="{G}"/><circle cx="800" cy="163" r="5" fill="{G}"/>')
    o.append(label(600, 452, "SEP", size=12)); o.append(label(800, 452, "NOV", size=12))
    return "".join(o)


def art_mood():
    """Crowd: a sentiment needle swinging from greed to fear."""
    cx, cy, r = 450, 400, 300
    o = [f'<path d="M{cx-r},{cy} A{r},{r} 0 0 1 {cx+r},{cy}" fill="none" stroke="{G}" stroke-opacity=".55" stroke-width="1.4"/>']
    for k in range(0, 31):
        a = math.pi - k * math.pi / 30
        L = 22 if k % 5 == 0 else 11
        o.append(ln(cx + r * math.cos(a), cy - r * math.sin(a), cx + (r - L) * math.cos(a), cy - (r - L) * math.sin(a), o=.5, w=1))
    for a_deg, op, w in ((38, .3, 1.6), (142, 1, 2.6)):
        a = math.radians(a_deg)
        o.append(ln(cx, cy, cx + (r - 40) * math.cos(a), cy - (r - 40) * math.sin(a), o=op, w=w))
    o.append(f'<path d="M{cx+170},{cy-200} A260,260 0 0 0 {cx-170},{cy-200}" fill="none" stroke="{G}" stroke-opacity=".4" stroke-width="1" stroke-dasharray="2 7"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="{G}"/>')
    o.append(label(cx - r, cy + 40, "FEAR")); o.append(label(cx + r, cy + 40, "GREED"))
    o.append(label(cx + 250, cy - 330, "THU", size=12)); o.append(label(cx - 250, cy - 330, "FRI", size=12, fill=G))
    return "".join(o)


def art_cars():
    """History: a field of 2,000 makers thinning to three bright survivors."""
    rnd = random.Random(9)
    o = []
    for i in range(40):
        for j in range(13):
            x, y = 70 + i * 13, 60 + j * 26 + (i % 2) * 13
            fade = max(0, 1 - i / 44)
            if rnd.random() < .97 - i * .018:
                o.append(f'<circle cx="{x}" cy="{y:.0f}" r="2.2" fill="{G}" fill-opacity="{.15 + .5 * fade:.2f}"/>')
    for k, y in enumerate((150, 215, 280)):
        o.append(f'<path d="M600,{215 + (k - 1) * 70} C690,{215 + (k - 1) * 40} 720,{y} 790,{y}" fill="none" stroke="{G}" stroke-opacity=".35" stroke-width="1"/>')
        o.append(f'<circle cx="810" cy="{y}" r="9" fill="none" stroke="{G}" stroke-width="1.6"/><circle cx="810" cy="{y}" r="3" fill="{G}"/>')
    o.append(ln(70, 420, 830, 420, o=.45))
    o.append(label(330, 452, "≈ 2,000 CAR MAKES")); o.append(label(810, 452, "3"))
    return "".join(o)


def art_moat():
    """Principle: a keep with towers, ringed by a moat."""
    o = []
    base = 330
    def tower(x, w, h):
        s = f'M{x},{base} L{x},{base-h} '
        n = 4
        cw = w / (2 * n - 1)
        for k in range(n):
            xx = x + 2 * k * cw
            s += f'L{xx},{base-h-14} L{xx+cw},{base-h-14} L{xx+cw},{base-h} '
            if k < n - 1:
                s += f'L{xx+2*cw},{base-h} '
        s += f'L{x+w},{base} Z'
        return f'<path d="{s}" fill="none" stroke="{G}" stroke-width="1.5" stroke-linejoin="round"/>'
    o.append(tower(300, 300, 120)); o.append(tower(260, 70, 190)); o.append(tower(570, 70, 190)); o.append(tower(415, 70, 250))
    o.append(f'<path d="M430,{base} L430,{base-40} A20,20 0 0 1 470,{base-40} L470,{base}" fill="none" stroke="{G}" stroke-opacity=".7" stroke-width="1.2"/>')
    for k, (op, dy) in enumerate(((.7, 0), (.45, 22), (.3, 44), (.18, 66))):
        y = base + 24 + dy
        d = f"M{120 + k*20},{y} " + " ".join(f"Q{150 + k*20 + 60*i},{y-8 if i%2==0 else y+8} {180 + k*20 + 60*i},{y}" for i in range(11 - k // 2))
        o.append(f'<path d="{d}" fill="none" stroke="{G}" stroke-opacity="{op}" stroke-width="1.2"/>')
    o.append(label(450, 470, "THE MOAT", size=12))
    return "".join(o)


def art_key():
    """Investor's move: the question that unlocks it - a key."""
    o = [f'<circle cx="300" cy="240" r="80" fill="none" stroke="{G}" stroke-width="2"/>',
         f'<circle cx="300" cy="240" r="38" fill="none" stroke="{G}" stroke-opacity=".5" stroke-width="1.2"/>',
         ln(380, 240, 660, 240, o=1, w=2.2), ln(380, 226, 660, 226, o=.35, w=1),
         f'<path d="M560,240 L560,290 L585,290 L585,265 L610,265 L610,300 L635,300 L635,240" fill="none" stroke="{G}" stroke-width="2" stroke-linejoin="round"/>']
    o.append(ln(120, 420, 780, 420, o=.4))
    o.append(label(300, 370, "HOW BIG?", size=12)); o.append(label(600, 370, "WHO KEEPS IT?", size=12, fill=G))
    return "".join(o)


def art_horizon():
    """Closing: a long horizon and a slow sun - patience."""
    o = [ln(80, 360, 820, 360, o=.5)]
    for k, rr in enumerate((90, 130, 175, 225)):
        o.append(f'<path d="M{450-rr},360 A{rr},{rr} 0 0 1 {450+rr},360" fill="none" stroke="{G}" stroke-opacity="{.8 - k*.18:.2f}" stroke-width="{1.6 - k*.25:.2f}"/>')
    for k in range(9):
        a = math.pi * (k + 1) / 10
        o.append(ln(450 + 245 * math.cos(a), 360 - 245 * math.sin(a), 450 + 285 * math.cos(a), 360 - 285 * math.sin(a), o=.3, w=1))
    for k in range(1, 5):
        o.append(ln(450 - 300 + k * 30, 360 + k * 18, 450 + 300 - k * 30, 360 + k * 18, o=.25 - k * .04, w=1))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="This Week in Markets", art=art_globe(),
         html='<div class="big">AI will change the world.<br><em>That was never the question.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_stall(),
         html='<div class="body">The WSJ reports OpenAI’s revenue run-rate stalled near <em>$50 billion</em>, about 20% below its own Q4 target. Friday, the Nasdaq fell <em>2.4%</em>.</div>'
              '<div class="small">WSJ, Dec 3 · Kiplinger, Dec 4, 2026</div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_mood(),
         html='<div class="body">This week, individual-investor bulls hit <em>42.7%</em>, the most since July. By Friday, Nvidia fell 7.8% and Oracle 9.5%.</div>'
              '<div class="body" style="margin-top:22px"><em>Same technology. Different mood.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_cars(),
         html='<div class="body">In 1999, Buffett pointed to two industries that remade America. Some 2,000 car makes dwindled to <em>three</em>. Airlines’ cumulative profit through 1992: <em>zero</em>.</div>'),
    dict(kind="body", eyebrow="The Principle", art=art_moat(),
         html='<div class="body">Changing the world and paying shareholders are <em>different jobs</em>. What pays is the moat: an advantage that lasts after everyone else shows up.</div>'),
    dict(kind="quote", eyebrow="On Moats", art="",
         html='<div class="big"><span class="mk">“</span>The key to investing is not assessing how much an industry is going to affect society, or how much it will grow, but rather determining the competitive advantage of any given company and, above all, the durability of that advantage.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">“Mr. Buffett on the Stock Market,” Fortune, 1999</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_key(),
         html='<div class="body">Trade <em>“How big will AI get?”</em> for <em>“Who keeps the profits when it does, and why can’t a rival take them?”</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_horizon(),
         html='<div class="big" style="font-size:62px">Which AI business has a moat you’d trust for a decade, and what is it made of?</div>'),
]
for i, s in enumerate(SLIDES, 1):
    s["n"], s["total"] = i, TOTAL
assert len(SLIDES) == TOTAL

(HERE / "slides.json").write_text(json.dumps(SLIDES, ensure_ascii=False, indent=1))

with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"])
    for s in SLIDES:
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        pg.add_init_script("window.SLIDE = " + json.dumps(s) + ";")
        pg.goto((HERE / "slides.html").as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        png = pg.screenshot(full_page=False)
        Image.open(io.BytesIO(png)).convert("RGB").save(HERE / f"{s['n']:02d}.jpg", quality=92)
        pg.close()
    b.close()
print("rendered", TOTAL)
