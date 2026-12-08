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


def path(pts, o=1, w=2.2, dash=None):
    d = " ".join(("M" if i == 0 else "L") + f"{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{G}" stroke-opacity="{o}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"{da}/>')


def jag(x0, y0, x1, y1, n, amp, seed):
    rnd = random.Random(seed)
    pts = [(x0, y0)]
    for i in range(1, n):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + rnd.uniform(-amp, amp)))
    pts.append((x1, y1))
    return pts


def apple(cx, cy, r, o=1, w=2.2, fill=False):
    """Generic apple outline: two lobes, a dimple, a stem and a leaf."""
    f = f'fill="{G}" fill-opacity=".85"' if fill else 'fill="none"'
    body = (f'<path d="M{cx},{cy-r*.72} C{cx-r*.35},{cy-r*1.02} {cx-r*1.05},{cy-r*.95} {cx-r*1.02},{cy-r*.15} '
            f'C{cx-r*1.0},{cy+r*.62} {cx-r*.5},{cy+r*1.02} {cx-r*.18},{cy+r*.95} '
            f'C{cx-r*.06},{cy+r*.92} {cx+r*.06},{cy+r*.92} {cx+r*.18},{cy+r*.95} '
            f'C{cx+r*.5},{cy+r*1.02} {cx+r*1.0},{cy+r*.62} {cx+r*1.02},{cy-r*.15} '
            f'C{cx+r*1.05},{cy-r*.95} {cx+r*.35},{cy-r*1.02} {cx},{cy-r*.72} Z" {f} stroke="{G}" '
            f'stroke-opacity="{o}" stroke-width="{w}" stroke-linejoin="round"/>')
    stem = (f'<path d="M{cx},{cy-r*.72} Q{cx+r*.05},{cy-r*1.05} {cx+r*.18},{cy-r*1.25}" fill="none" stroke="{G}" '
            f'stroke-opacity="{o}" stroke-width="{w}" stroke-linecap="round"/>')
    leaf = (f'<path d="M{cx+r*.06},{cy-r*1.0} Q{cx+r*.45},{cy-r*1.35} {cx+r*.72},{cy-r*1.08} '
            f'Q{cx+r*.4},{cy-r*.86} {cx+r*.06},{cy-r*1.0} Z" fill="none" stroke="{G}" stroke-opacity="{o*.8}" stroke-width="{w*.7}"/>')
    return body + stem + leaf


def art_hook():
    """Hook: an apple falling, its earlier positions fading above it, a gravity arrow beside."""
    o = [ln(120, 440, 780, 440, o=.4, w=1.2)]
    for k, (y, op) in enumerate(((70, .15), (150, .28), (250, .5))):
        o.append(apple(450, y, 26 + k * 2, o=op, w=1.3))
    o.append(apple(450, 370, 34, o=1, w=2.2))
    for y in (305, 318):
        o.append(ln(410, y, 490, y, o=.25, w=1, dash="2 6"))
    o.append(ln(640, 120, 640, 390, o=.8, w=1.6))
    o.append(path([(626, 372), (640, 392), (654, 372)], w=1.6, o=.8))
    o.append(label(662, 260, "g", anchor="start", size=18, fill=G))
    return "".join(o)


def art_stairs():
    """News: a rate staircase. Sep hike, Oct hold, a dotted step for Dec 9."""
    o = [ln(80, 420, 830, 420, o=.4), ln(80, 60, 80, 420, o=.22)]
    o.append(path([(80, 330), (300, 330), (300, 250), (560, 250)], w=2.6))
    o.append(path([(560, 250), (560, 170), (800, 170)], w=2.0, o=.8, dash="4 8"))
    o.append(f'<circle cx="300" cy="250" r="6" fill="{G}"/>')
    o.append(f'<circle cx="560" cy="170" r="7" fill="none" stroke="{G}" stroke-width="1.8"/>')
    o.append(label(190, 452, "BEFORE SEP", size=12))
    o.append(label(430, 452, "SEP HIKE · OCT HOLD", size=12))
    o.append(label(680, 452, "DEC 9 · EXPECTED", size=12, fill=G))
    o.append(label(430, 232, "3.75–4%", size=13, fill=G))
    o.append(label(680, 150, "+0.25?", size=13, fill=G))
    return "".join(o)


def art_seismo():
    """Crowd: a calm seismograph trace that breaks into a sharp tremor on Friday."""
    o = [ln(80, 240, 830, 240, o=.25, w=1, dash="2 8")]
    rnd = random.Random(7)
    pts = []
    for i in range(121):
        x = 80 + i * 750 / 120
        amp = 6 if x < 560 else (150 * math.exp(-((x - 650) / 55) ** 2) + 8)
        pts.append((x, 240 + (amp * (1 if i % 2 else -1)) * rnd.uniform(.5, 1)))
    o.append(path(pts, w=1.6))
    o.append(ln(650, 60, 650, 420, o=.35, w=1))
    o.append(label(650, 452, "FRI · DEC 4", size=12, fill=G))
    o.append(label(80, 452, "MON", anchor="start", size=12))
    return "".join(o)


def art_history():
    """History: long-bond yield climbs ~4% -> 15%; the Dow line stays flat 874 -> 875."""
    o = [ln(80, 420, 830, 420, o=.4)]
    o.append(path(jag(100, 360, 800, 90, 16, 12, 3), w=2.4))
    o.append(path([(100, 300), (800, 300)], w=1.6, o=.6, dash="6 7"))
    o.append(f'<circle cx="100" cy="360" r="5" fill="{G}"/><circle cx="800" cy="90" r="6" fill="{G}"/>')
    o.append(label(800, 70, "15%+", size=13, fill=G))
    o.append(label(100, 385, "~4%", size=13, fill=G))
    o.append(label(800, 328, "DOW 874 → 875", anchor="end", size=12, fill=G))
    o.append(label(470, 160, "LONG-BOND YIELD", size=12, fill=G))
    o.append(label(100, 452, "1964", size=12)); o.append(label(800, 452, "1981", size=12))
    return "".join(o)


def art_discount():
    """Principle: identical future dollars shrink with distance, more steeply at a higher rate."""
    o = [ln(80, 420, 830, 420, o=.4)]
    xs = [140, 290, 440, 590, 740]
    for i, x in enumerate(xs):
        lo = 120 * (0.93 ** (i * 2.2))
        hi = 120 * (0.80 ** (i * 2.2))
        o.append(f'<circle cx="{x}" cy="{200}" r="{lo/2:.1f}" fill="none" stroke="{G}" stroke-opacity=".35" stroke-width="1.2" stroke-dasharray="3 5"/>')
        o.append(f'<circle cx="{x}" cy="{200}" r="{hi/2:.1f}" fill="{G}" fill-opacity=".14" stroke="{G}" stroke-width="1.8"/>')
        o.append(label(x, 380, f"YEAR {i*5 if i else 1}", size=12))
    o.append(label(450, 60, "$1 OF FUTURE CASH, WORTH TODAY", size=12, fill=G))
    o.append(label(330, 452, "DOTTED · LOW RATES", size=12)); o.append(label(590, 452, "SOLID · HIGH RATES", size=12, fill=G))
    return "".join(o)


def art_margin():
    """Investor's move: a ruler with VALUE above and PRICE well below; the gap is the margin."""
    o = [ln(200, 70, 200, 410, o=.5, w=1.4)]
    for k in range(18):
        y = 80 + k * 19
        o.append(ln(200, y, 200 + (26 if k % 5 == 0 else 14), y, o=.45, w=1))
    o.append(ln(250, 120, 760, 120, o=1, w=2.6)); o.append(label(780, 126, "VALUE", anchor="start", size=13, fill=G))
    o.append(ln(250, 340, 760, 340, o=.9, w=2.6)); o.append(label(780, 346, "PRICE", anchor="start", size=13, fill=G))
    o.append(f'<rect x="420" y="130" width="170" height="200" fill="{G}" fill-opacity=".08"/>')
    o.append(ln(505, 135, 505, 325, o=.8, w=1.2))
    o.append(path([(495, 147), (505, 135), (515, 147)], w=1.2, o=.8)); o.append(path([(495, 313), (505, 325), (515, 313)], w=1.2, o=.8))
    o.append(label(505, 236, "MARGIN", size=13, fill=G))
    return "".join(o)


def art_close():
    """Closing: the apple at rest on the ground, a small shadow."""
    o = [ln(150, 410, 750, 410, o=.5, w=1.2)]
    o.append(f'<ellipse cx="450" cy="412" rx="70" ry="7" fill="{G}" fill-opacity=".12"/>')
    o.append(apple(450, 335, 62, o=1, w=2.2))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="This Week in Markets", art=art_hook(),
         html='<div class="big" style="font-size:96px">The Fed is about to hike again.<br><em>Gravity is getting heavier.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_stairs(),
         html='<div class="body">Wednesday, the Fed is widely expected to hike a quarter point, <em>its second hike in four months.</em> Futures put the odds near 93%.</div>'
              '<div class="small">Schwab, Dec 8 · Zacks, Dec 7 · Reuters, Dec 6</div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_seismo(),
         html='<div class="body">Friday: payrolls fell by 6,000. The Nasdaq slid 2.4%. Nvidia dropped more than 7%.</div>'
              '<div class="body" style="margin-top:22px">One strategist called the market <em>“very fragile.”</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_history(),
         html='<div class="body">1964 to 1981: long-term Treasury yields rose from just over 4% to more than 15%.</div>'
              '<div class="body" style="margin-top:22px">The Dow went from 874 to 875. <em>Seventeen years. One point.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_discount(),
         html='<div class="body">A stock is a claim on future cash. When rates rise, distant dollars are worth less today. <em>So the price you pay matters more.</em></div>'),
    dict(kind="quote", eyebrow="On Interest Rates", art="",
         html='<div class="big" style="font-size:70px"><span class="mk">“</span>[Interest rates] act on financial valuations the way gravity acts on matter: The higher the rate, the greater the downward pull.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">“Mr. Buffett on the Stock Market,” Fortune, 1999</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_margin(),
         html='<div class="body">Skip the guessing game over Wednesday’s dot plot. Ask instead: <em>does the price I’m paying still work if rates stay high?</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_close(),
         html='<div class="big" style="font-size:66px">When rates rise, what do you re-check first: your stocks, your mortgage, or your nerve?</div>'),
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
