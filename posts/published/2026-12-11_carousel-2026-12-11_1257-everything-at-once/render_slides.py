"""Build slides.json (text + line art) and render each slide to a numbered JPEG."""
import io, json, math, pathlib, random, sys
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = pathlib.Path(__file__).parent.resolve()
G = "#c9a96a"
MUTE = "#8a8578"


def ln(x1, y1, x2, y2, o=.6, w=1.2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{G}" '
            f'stroke-opacity="{o}" stroke-width="{w}" stroke-linecap="round"{d}/>')


def label(x, y, t, anchor="middle", size=13, fill=MUTE, family="Inter", ls=3, style=""):
    st = f' font-style="{style}"' if style else ""
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{family}" font-size="{size}" '
            f'letter-spacing="{ls}" fill="{fill}"{st}>{t}</text>')


def path(pts, o=1, w=2.2, dash=None):
    d = " ".join(("M" if i == 0 else "L") + f"{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{G}" stroke-opacity="{o}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"{da}/>')


def rect(x, y, w, h, o=.6, sw=1.2, fill=0, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{G}" fill-opacity="{fill}" '
            f'stroke="{G}" stroke-opacity="{o}" stroke-width="{sw}"{da}/>')


def circ(cx, cy, r, o=.6, w=1.2, fill=0, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{G}" fill-opacity="{fill}" stroke="{G}" '
            f'stroke-opacity="{o}" stroke-width="{w}"{da}/>')


def arrow_down(x, y, s, o=.85, w=1.6):
    return path([(x, y - s), (x, y + s)], o=o, w=w) + path([(x - s * .55, y + s * .4), (x, y + s), (x + s * .55, y + s * .4)], o=o, w=w)


def arrow_up(x, y, s, o=.85, w=1.6):
    return path([(x, y + s), (x, y - s)], o=o, w=w) + path([(x - s * .55, y - s * .4), (x, y - s), (x + s * .55, y - s * .4)], o=o, w=w)


def art_hook():
    """Hook: a 20 x 5 grid of one hundred stocks; ninety-five arrows point down, five point up."""
    o = []
    rnd = random.Random(11)
    ups = set(rnd.sample(range(100), 5))
    for k in range(100):
        r, c = divmod(k, 20)
        x = 110 + c * 36
        y = 110 + r * 62
        if k in ups:
            o.append(arrow_up(x, y, 13, o=1, w=2.2))
        else:
            o.append(arrow_down(x, y, 13, o=.45, w=1.4))
    o.append(ln(90, 420, 810, 420, o=.4, w=1))
    o.append(label(450, 456, "95 OF EVERY 100 · THURSDAY, DEC 10", size=14, ls=5))
    return "".join(o)


def art_cliff():
    """What's happening: a calm index line that walks along, then drops off a ledge on the last day."""
    o = [ln(60, 420, 840, 420, o=.4, w=1)]
    rnd = random.Random(3)
    pts, y = [], 170
    for i in range(48):
        x = 80 + i * 13.5
        y += rnd.uniform(-9, 9)
        y = min(max(y, 130), 220)
        pts.append((x, y))
    x0, y0 = pts[-1]
    pts += [(x0 + 30, y0 + 20), (x0 + 50, y0 + 175), (x0 + 75, y0 + 165), (x0 + 95, y0 + 195)]
    o.append(path(pts, o=.95, w=2.4))
    xe, ye = pts[-1]
    o.append(circ(xe, ye, 6, o=0, fill=1))
    o.append(ln(x0 + 30, 100, x0 + 30, 420, o=.35, w=1, dash="3 6"))
    o.append(label(x0 + 30, 88, "DEC 10", size=13, ls=4, fill=G))
    o.append(label(320, 300, "S&amp;P 500  −2.9%", size=15, ls=5))
    o.append(label(320, 330, "DOW  −1,586", size=15, ls=5))
    o.append(label(320, 360, "NASDAQ  −3.0%", size=15, ls=5))
    return "".join(o)


def art_gauge():
    """Crowd: a fear gauge, the needle swung hard toward the red end."""
    o = []
    cx, cy, r = 450, 380, 260
    o.append(f'<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy}" fill="none" stroke="{G}" stroke-opacity=".55" stroke-width="1.6"/>')
    o.append(f'<path d="M{cx - r + 30},{cy} A{r - 30},{r - 30} 0 0 1 {cx + r - 30},{cy}" fill="none" stroke="{G}" stroke-opacity=".25" stroke-width="1" stroke-dasharray="2 6"/>')
    for k in range(21):
        a = math.pi - k * math.pi / 20
        L = 22 if k % 5 == 0 else 11
        x1, y1 = cx + r * math.cos(a), cy - r * math.sin(a)
        x2, y2 = cx + (r - L) * math.cos(a), cy - (r - L) * math.sin(a)
        o.append(ln(x1, y1, x2, y2, o=.8 if k % 5 == 0 else .45, w=1.4))
    o.append(label(cx - r - 10, cy + 40, "CALM", size=14, ls=5, anchor="start"))
    o.append(label(cx + r + 10, cy + 40, "FEAR", size=14, ls=5, anchor="end", fill=G))
    a = math.radians(32)
    o.append(ln(cx, cy, cx + (r - 40) * math.cos(a), cy - (r - 40) * math.sin(a), o=1, w=3))
    o.append(circ(cx, cy, 12, o=1, w=1.6, fill=.9))
    o.append(label(cx, cy + 90, "VIX 26.23 · HIGHEST CLOSE SINCE NOV 26", size=13, ls=4))
    return "".join(o)


def factory(x, y, s=1.0, o=.75):
    pts = [(x, y), (x, y - 50 * s), (x + 30 * s, y - 70 * s), (x + 30 * s, y - 50 * s), (x + 60 * s, y - 70 * s),
           (x + 60 * s, y - 50 * s), (x + 90 * s, y - 70 * s), (x + 90 * s, y - 50 * s), (x + 110 * s, y - 50 * s),
           (x + 110 * s, y - 120 * s), (x + 124 * s, y - 120 * s), (x + 124 * s, y), (x, y)]
    out = [path(pts, o=o, w=1.5)]
    for i in range(3):
        out.append(rect(x + 12 * s + i * 30 * s, y - 34 * s, 14 * s, 14 * s, o=o * .7, sw=1))
    out.append(f'<path d="M{x + 117 * s},{y - 130 * s} q-8,-14 4,-26 q10,-10 0,-24" fill="none" stroke="{G}" stroke-opacity=".3" stroke-width="1.2"/>')
    return "".join(out)


def art_1987():
    """History: Oct 19, 1987 — the price line falls off a cliff while the row of factories below stands unchanged."""
    o = []
    pts = [(80, 110), (200, 100), (300, 118), (380, 104), (440, 112), (470, 230), (520, 222), (620, 236), (720, 214), (820, 222)]
    o.append(path(pts, o=.95, w=2.4))
    o.append(ln(455, 70, 455, 260, o=.35, w=1, dash="3 6"))
    o.append(label(455, 60, "OCT 19, 1987 · −22.6%", size=13, ls=4, fill=G))
    o.append(ln(60, 420, 840, 420, o=.45, w=1))
    for i in range(5):
        o.append(factory(100 + i * 150, 420, s=.85, o=.7))
    o.append(label(450, 456, "OCT 20 · SAME FACTORIES, SAME CUSTOMERS", size=13, ls=4))
    return "".join(o)


def art_value_price():
    """Principle: a smooth rising line (value) with a nervous zig-zag (price) wrapped around it."""
    o = [ln(60, 420, 840, 420, o=.4, w=1), ln(60, 60, 60, 420, o=.3, w=1)]
    val = [(80 + i * 15, 360 - i * 4.2) for i in range(51)]
    o.append(path(val, o=.95, w=2.6))
    rnd = random.Random(5)
    pr = []
    for i, (x, y) in enumerate(val):
        amp = 42 * math.sin(i / 3.1) + rnd.uniform(-24, 24)
        pr.append((x, min(max(y + amp, 70), 405)))
    o.append(path(pr, o=.45, w=1.4))
    o.append(label(830, 120, "VALUE", size=14, ls=5, fill=G, anchor="end"))
    o.append(label(600, 395, "PRICE", size=14, ls=5))
    return "".join(o)


def art_ledger():
    """Investor's move: a two-column ledger — what fell, and what actually changed."""
    o = []
    x0, x1, x2 = 150, 470, 750
    o.append(ln(x0, 90, x2, 90, o=.8, w=1.6))
    o.append(label(310, 75, "THE PRICE FELL", size=14, ls=5, fill=G))
    o.append(label(610, 75, "THE BUSINESS CHANGED?", size=14, ls=5, fill=G))
    o.append(ln(x1, 60, x1, 400, o=.5, w=1))
    for i in range(5):
        y = 150 + i * 56
        o.append(ln(x0, y + 18, x2, y + 18, o=.2, w=1))
        o.append(arrow_down(310, y - 4, 13, o=.75, w=1.6))
        if i == 2:
            o.append(label(610, y + 8, "YES", size=16, ls=5, fill=G))
        else:
            o.append(label(610, y + 8, "NO", size=16, ls=5))
    o.append(ln(x0, 418, x2, 418, o=.8, w=1.6))
    return "".join(o)


def art_close():
    """Closing: a jagged price line settling into a growing oak — the business underneath compounds."""
    o = [ln(80, 380, 820, 380, o=.4, w=1)]
    rnd = random.Random(9)
    pts, y = [], 250
    for i in range(30):
        y += rnd.uniform(-22, 22)
        y = min(max(y, 190), 330)
        pts.append((80 + i * 16, y))
    o.append(path(pts, o=.3, w=1.3, dash="3 6"))
    sys.path.insert(0, str(HERE.parents[2] / "studio" / "art"))
    import oak
    t = []
    oak.tree(t, 7, 660, 380, 1.3, 7, alpha=.85)
    o.extend(t)
    return "".join(o)


TOTAL = 8
SRC = "AP · Reuters, Dec 10, 2026"
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big" style="font-size:88px">Nearly 95% of stocks fell Thursday.<br><em>Did 95% of businesses get worse?</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_cliff(),
         html='<div class="body">Thursday, Dec. 10: the S&amp;P 500 fell 2.9% and the Dow lost 1,586 points. <em>Nearly 95% of S&amp;P 500 stocks closed lower.</em> Every sector bled.</div>'
              f'<div class="small">{SRC}</div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_gauge(),
         html='<div class="body">A Fed rate hike the day before. Inflation stuck at 3.7%. Fresh doubts about who funds AI. <em>So the crowd sold everything, all at once.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_1987(),
         html='<div class="body">Oct. 19, 1987: the Dow fell 22.6% in a single day. The next morning, the factories, brands and customers were all still there. <em>Prices panicked. Businesses didn’t.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_value_price(),
         html='<div class="body">Mr. Market. Graham’s moody partner quotes you a price every day, euphoric one week, terrified the next. <em>Use his prices. Never borrow his mood.</em></div>'),
    dict(kind="quote", eyebrow="On Scary Days", art="",
         html='<div class="big" style="font-size:70px"><span class="mk">“</span>First, widespread fear is your friend as an investor, because it serves up bargain purchases. Second, personal fear is your enemy.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 2016</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_ledger(),
         html='<div class="body">Sort the drop. For each business you own, ask: did its long-term earning power change this week, <em>or only its price?</em> Write the answer down before you act.</div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_close(),
         html='<div class="big" style="font-size:62px">When everything falls at once, what do you check first: <em>the prices, or the businesses?</em></div>'
              '<div class="small">Tell us in the comments</div>'),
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
