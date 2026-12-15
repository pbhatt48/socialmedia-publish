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


def art_bell():
    """Hook: a brass bell sealed under a glass dome, never rung."""
    o = [f'<path d="M300,370 L300,190 C300,20 600,20 600,190 L600,370" fill="{G}" fill-opacity=".03" stroke="{G}" stroke-opacity=".5" stroke-width="1.4"/>']
    o.append(path([(330, 320), (330, 190), (338, 150)], o=.3, w=2))
    o.append(rect(270, 370, 360, 16, o=.8, sw=1.4, fill=.08) + rect(290, 386, 320, 14, o=.5))
    o.append(circ(450, 132, 13, o=.9, w=2))
    o.append(f'<path d="M450,146 C402,146 400,200 394,248 C390,280 376,292 366,306 L534,306 C524,292 510,280 506,248 C500,200 498,146 450,146 Z" fill="{G}" fill-opacity=".14" stroke="{G}" stroke-width="2.2"/>')
    o.append(path([(380, 290), (520, 290)], o=.5, w=1.2))
    o.append(circ(450, 320, 13, o=.95, w=2, fill=.5))
    o.append(label(450, 452, "IN CASE OF BOTTOM, BREAK GLASS", size=14, ls=5, fill=G))
    return "".join(o)


def art_days():
    """What's happening: ten trading days crossed off a calendar."""
    o = [rect(230, 60, 440, 310, o=.7, sw=1.4), ln(230, 124, 670, 124, o=.6)]
    o.append(circ(320, 60, 7, o=.8) + circ(580, 60, 7, o=.8))
    o.append(label(450, 102, "DECEMBER", size=20, ls=8, fill=G))
    for k in range(10):
        x, y = 262 + (k % 5) * 80, 152 + (k // 5) * 102
        o.append(rect(x, y, 56, 76, o=.4))
        o.append(label(x + 28, y + 68, str(k + 1), size=13, ls=0))
        o.append(path([(x + 14, y + 13), (x + 42, y + 43)], o=.9, w=2) + path([(x + 42, y + 13), (x + 14, y + 43)], o=.9, w=2))
    o.append(label(450, 418, "TEN TRADING DAYS · S&amp;P 500 −4.9%", size=15, ls=4, fill=G))
    o.append(label(450, 452, "FOURTH-WORST START TO THE MONTH SINCE 1950", size=13, ls=3))
    return "".join(o)


def person(x, o=.7, fill=.08):
    return circ(x, 214, 17, o=o, w=1.6, fill=fill) + (
        f'<path d="M{x-25},370 L{x-25},278 C{x-25},236 {x+25},236 {x+25},278 L{x+25},370" fill="{G}" fill-opacity="{fill}" stroke="{G}" stroke-opacity="{o}" stroke-width="1.6"/>')


def art_exit():
    """Crowd: two queues stand at an open door, each waiting for the other to go first."""
    o = [ln(80, 370, 820, 370, o=.5)]
    o.append(rect(385, 110, 130, 260, o=.9, sw=2) + rect(397, 122, 106, 248, o=.35, fill=.1))
    o.append(rect(405, 66, 90, 30, o=.8) + label(452, 87, "EXIT", size=15, ls=4, fill=G))
    for k in range(4):
        a = .9 - k * .18
        o.append(person(335 - k * 68, a, .12 - k * .025) + person(565 + k * 68, a, .12 - k * .025))
    o.append(label(450, 452, "“AFTER YOU.” “NO, AFTER YOU.”", size=14, ls=4, fill=G))
    return "".join(o)


def art_2018():
    """History: a stylised fall to Christmas Eve 2018 and climb after; a small fir tree marks the low."""
    o = [ln(80, 400, 820, 400, o=.4, w=1)]
    rnd = random.Random(8)
    pts = [(120, 120)]
    for i in range(1, 14):
        pts.append((120 + i * 14, 120 + i * 12.5 + rnd.uniform(-16, 16)))
    pts.append((315, 300))
    for i in range(1, 33):
        pts.append((315 + i * 14, 300 - i * 6.9 + rnd.uniform(-9, 9)))
    pts[-1] = (765, 78)
    o.append(path(pts, o=.95, w=2.4) + circ(315, 300, 7, o=0, fill=1) + circ(765, 78, 6, o=0, fill=1))
    for k in range(3):
        y, h = 326 + k * 16, 13 + k * 6
        o.append(path([(315, y), (315 - h, y + 20), (315 + h, y + 20), (315, y)], o=.85, w=1.5))
    o.append(ln(315, 378, 315, 400, o=.85, w=2))
    o.append(label(362, 352, "DEC 24, 2018", size=14, ls=3, anchor="start", fill=G))
    o.append(label(362, 376, "NO BELL RANG", size=13, ls=3, anchor="start"))
    o.append(label(745, 62, "ONE YEAR LATER · +37%", size=14, ls=3, anchor="end", fill=G))
    o.append(label(450, 452, "STYLIZED PATH, NOT TO SCALE", size=13, ls=4))
    return "".join(o)


def art_mirror():
    """Principle: the valley is only visible in the rear-view mirror."""
    o = [ln(450, 40, 450, 92, o=.7, w=5)]
    o.append(rect(190, 92, 520, 230, o=.95, sw=2.2, fill=.04).replace('<rect ', '<rect rx="70" '))
    o.append(rect(204, 106, 492, 202, o=.35).replace('<rect ', '<rect rx="58" '))
    o.append(path([(236, 160), (290, 150), (340, 190), (385, 205), (430, 262), (475, 215), (530, 190), (580, 160), (664, 146)], o=.95, w=2.4))
    o.append(circ(430, 262, 6, o=0, fill=1) + label(430, 292, "THE BOTTOM", size=13, ls=3, fill=G))
    o.append(path([(380, 352), (300, 410)], o=.5) + path([(520, 352), (600, 410)], o=.5))
    for y in (352, 375, 398):
        o.append(ln(450, y, 450, y + 11, o=.6, w=2))
    o.append(label(450, 452, "VISIBLE ONLY IN THE MIRROR", size=14, ls=5))
    return "".join(o)


def art_scale():
    """Investor's move: a balance weighing price against value."""
    o = [ln(450, 80, 450, 372, o=.9, w=2.4), rect(370, 372, 160, 14, o=.8, fill=.1), circ(450, 80, 9, o=.95, w=2, fill=.4)]
    o.append(path([(250, 106), (450, 80), (650, 54)], o=.95, w=2.2))
    for x, y, t in [(250, 106, "VALUE"), (650, 54, "PRICE")]:
        o.append(path([(x - 75, y + 150), (x, y), (x + 75, y + 150)], o=.55))
        o.append(f'<path d="M{x-90},{y+150} C{x-70},{y+200} {x+70},{y+200} {x+90},{y+150} Z" fill="{G}" fill-opacity=".12" stroke="{G}" stroke-opacity=".9" stroke-width="1.8"/>')
        o.append(label(x, y + 226, t, size=15, ls=5, fill=G))
    o.append(rect(212, 206, 76, 50, o=.9, fill=.2) + circ(650, 188, 16, o=.9, w=1.8, fill=.2))
    o.append(label(450, 452, "WEIGH IT. DON’T TIME IT.", size=14, ls=5))
    return "".join(o)


def art_close():
    sys.path.insert(0, str(HERE.parents[2] / "studio" / "art"))
    import oak
    t = [ln(80, 380, 820, 380, o=.4, w=1)]
    oak.tree(t, 23, 450, 380, 1.35, 7, alpha=.85)
    return "".join(t)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_bell(),
         html='<div class="big" style="font-size:92px">Wall Street is waiting for someone to panic. <em>Preferably you.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_days(),
         html='<div class="body">The S&amp;P 500 fell 4.9% in December’s first ten trading days, its fourth-worst start to the month since 1950. <em>Some strategists say that’s still not a washout.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Is Doing", art=art_exit(),
         html='<div class="body">A market veteran told Bloomberg “a little panic in the market is always good.” Yet fund managers hold just 3.5% in cash. <em>Everyone likes a panic, just not their own.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_2018(),
         html='<div class="body">December 2018 was the S&amp;P 500’s worst since 1931. The low came around Christmas Eve, unannounced. <em>One year later, the index stood 37% above that low.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_mirror(),
         html='<div class="body">A bottom is a fact about the past. Value is a question about the present. <em>You can’t date the first. You can work on the second.</em></div>'),
    dict(kind="quote", eyebrow="On Market Bottoms", art="",
         html='<div class="big" style="font-size:68px"><span class="mk">“</span>&#8202;‘The bottom’ is the day before the recovery begins. Thus it’s absolutely impossible to know when the bottom has been reached . . . ever.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">HOWARD MARKS</div><div class="src">Oaktree memo “Calibrating,” April 6, 2020</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_scale(),
         html='<div class="body">Retire “Is this the bottom?” Ask: what is this business worth, and is the price comfortably below that? <em>If you can’t answer, you don’t have to act.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_close(),
         html='<div class="big" style="font-size:66px">Be honest: have you ever recognized a bottom <em>on the day it happened?</em></div>'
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
