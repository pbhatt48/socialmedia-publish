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


def rrect(x, y, w, h, r, **k):
    return rect(x, y, w, h, **k).replace('<rect ', f'<rect rx="{r}" ')


INK = "#efe8d8"


def big(x, y, t, size=38, **k):
    return label(x, y, t, size=size, family="Pagella", fill=INK, ls=k.pop("ls", 1), **k)


def arc(cx, cy, r, a0, a1, o=.9, w=2.2, head=True):
    """Arc from a0 to a1 degrees (screen clockwise), arrowhead at the end."""
    pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / 40)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / 40))) for k in range(41)]
    s = path(pts, o=o, w=w)
    if head:
        (x0, y0), (x1, y1) = pts[-3], pts[-1]
        t = math.atan2(y1 - y0, x1 - x0)
        s += path([(x1 - 18 * math.cos(t - .5), y1 - 18 * math.sin(t - .5)), (x1, y1), (x1 - 18 * math.cos(t + .5), y1 - 18 * math.sin(t + .5))], o=o, w=w)
    return s




def smooth(pts, n=12):
    """Catmull-Rom through points."""
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                   + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(pts[-1])
    return out






def art_hook():
    """Hook: a violent seismograph line that still finishes higher than it started."""
    o = [ln(60, 380, 840, 380, o=.35, w=1, dash="3 7")]
    rnd = random.Random(36)
    pts = []
    for k in range(157):
        x = 70 + k * 5
        trend = 380 - 150 * (k / 156)
        amp = 20 + 70 * abs(math.sin(k / 26))
        pts.append((x, trend + amp * math.sin(k * .85) * rnd.uniform(.4, 1)))
    pts[0] = (70, 380)
    pts[-1] = (850, 230)
    o.append(path(pts, o=.95, w=1.8))
    o.append(circ(70, 380, 7, o=1, w=2, fill=1) + circ(850, 230, 7, o=1, w=2, fill=1))
    o.append(label(70, 430, "JAN 1", size=13, ls=3, anchor="start"))
    o.append(label(850, 120, "+36%", size=30, ls=2, anchor="end", fill=INK, family="Pagella"))
    o.append(label(450, 40, "PHLX SEMICONDUCTOR INDEX · 2026 · SCHEMATIC", size=13, ls=3, fill=G))
    return "".join(o)


def art_dots():
    """What's happening: 33 dots (2026) vs 23 dots (2008), one dot per 5% day."""
    o = []
    def grid(x0, n, title, sub, strong):
        g = []
        for i in range(n):
            r, c = divmod(i, 5)
            g.append(circ(x0 + c * 40, 110 + r * 40, 12, o=1 if strong else .7, w=1.6, fill=.75 if strong else .12))
        g.append(label(x0 + 80, 430, title, size=30, ls=2, fill=INK if strong else MUTE, family="Pagella"))
        g.append(label(x0 + 80, 462, sub, size=12, ls=3))
        return "".join(g)
    o.append(grid(170, 33, "2026 · 33 DAYS", "THROUGH DEC 22", True))
    o.append(grid(570, 23, "2008 · 23 DAYS", "FULL YEAR", False))
    o.append(ln(450, 100, 450, 400, o=.35, w=1))
    o.append(label(450, 50, "DAYS THE CHIP INDEX CLOSED UP OR DOWN 5%+", size=13, ls=3, fill=G))
    return "".join(o)


def art_coaster():
    """Crowd: a roller-coaster track, record in June, a long drop after."""
    o = []
    top = [(60, 400), (160, 330), (260, 250), (340, 120), (400, 90), (450, 130), (520, 300), (580, 360), (640, 240), (700, 320), (760, 260), (840, 300)]
    track = smooth(top, 10)
    o.append(path(track, o=1, w=2.6))
    o.append(path([(x, y + 22) for x, y in track], o=.45, w=1.4))
    for i in range(0, len(track), 6):
        x, y = track[i]
        o.append(ln(x, y + 22, x, 440, o=.22, w=1))
    o.append(ln(40, 440, 860, 440, o=.5, w=1.4))
    o.append(rrect(372, 52, 56, 26, 6, o=1, sw=2, fill=.3))
    o.append(circ(386, 84, 5, o=1, w=1.6) + circ(414, 84, 5, o=1, w=1.6))
    o.append(label(400, 30, "JUNE 22 RECORD", size=13, ls=3, fill=G))
    o.append(path([(470, 120), (520, 230)], o=.8, w=1.4, dash="4 6"))
    o.append(label(600, 170, "−34% BY DEC 22", size=14, ls=3, anchor="start", fill=G))
    return "".join(o)


def art_dotcom():
    """History: the chip index, March 2000 peak to October 2002 bottom: −84%."""
    o = [ln(80, 420, 820, 420, o=.5, w=1.4)]
    pts = [(100, 330), (180, 210), (240, 78), (300, 180), (360, 160), (430, 290), (500, 250), (560, 340), (620, 300), (700, 380), (780, 395)]
    o.append(path(smooth(pts, 8), o=1, w=2.6))
    o.append(circ(240, 78, 8, o=1, w=2, fill=1) + circ(780, 395, 8, o=1, w=2, fill=1))
    o.append(label(250, 62, "MAR 10, 2000 · PEAK", size=13, ls=3, anchor="start", fill=G))
    o.append(label(700, 445, "OCT 9, 2002", size=13, ls=3, anchor="start", fill=G))
    o.append(ln(240, 78, 820, 78, o=.3, w=1, dash="3 7") + ln(820, 78, 820, 395, o=.6, w=1.4))
    o.append(label(800, 250, "−84%", size=36, ls=1, anchor="end", fill=INK, family="Pagella"))
    o.append(label(450, 30, "2000: 64 FIVE-PERCENT DAYS · 2001: 66", size=13, ls=3))
    return "".join(o)


def art_toll():
    """Principle: two roads. A bumpy one that arrives, a smooth one that falls off a cliff."""
    o = []
    rnd = random.Random(4)
    bumpy = [(80 + k * 6, 160 - k * .55 + 26 * math.sin(k / 3.1) * rnd.uniform(.5, 1)) for k in range(121)]
    o.append(path(bumpy, o=1, w=2))
    o.append(circ(806, bumpy[-1][1], 7, o=1, w=2, fill=1))
    o.append(label(80, 60, "SWINGS · TEMPORARY · THE TOLL", size=14, ls=3, anchor="start", fill=G))
    o.append(path([(80, 330), (560, 300)], o=.9, w=2.2))
    o.append(path([(560, 300), (600, 450)], o=.9, w=2.2, dash="5 7"))
    o.append(label(80, 260, "OVERPAYING · PERMANENT · THE RISK", size=14, ls=3, anchor="start"))
    for k in range(6):
        o.append(ln(600 + k * 40, 450, 620 + k * 40, 430, o=.3, w=1))
    o.append(ln(580, 450, 860, 450, o=.5, w=1.4))
    return "".join(o)


def art_ledger():
    """Investor's move: a year-end ledger. 'How it felt' struck out."""
    o = [rrect(170, 20, 560, 430, 6, o=1, sw=2.2, fill=.04)]
    o.append(label(450, 78, "2026 · YEAR-END REVIEW", size=16, ls=5, fill=G) + ln(210, 100, 690, 100, o=.6, w=1.4))
    rows = [("HOW IT FELT", True), ("WHAT THE BUSINESSES EARNED", False), ("WHAT I PAID FOR THEM", False)]
    for i, (t, struck) in enumerate(rows):
        y = 175 + i * 90
        o.append(label(215, y, t, size=15, ls=3, anchor="start", fill=MUTE if struck else INK))
        o.append(ln(215, y + 22, 685, y + 22, o=.25, w=1))
        if struck:
            o.append(path([(205, y - 6), (360, y - 6)], o=1, w=2.4))
        else:
            o.append(rect(655, y - 18, 22, 22, o=.8, sw=1.6))
    o.append(path([(659, 252), (666, 261), (679, 244)], o=1, w=2.4))
    return "".join(o)


def art_fork():
    """Closing: a fork in the road. Lumpy 15% vs smooth 12%."""
    o = [circ(110, 260, 8, o=1, w=2, fill=1)]
    rnd = random.Random(15)
    lumpy = [(110, 260)] + [(110 + k * 7, 260 - k * 1.7 + 34 * math.sin(k / 2.6) * rnd.uniform(.3, 1)) for k in range(1, 101)]
    lumpy[-1] = (810, 70)
    o.append(path(lumpy, o=1, w=2))
    o.append(path(smooth([(110, 260), (400, 250), (810, 170)], 20), o=.7, w=2.2))
    o.append(circ(810, 70, 7, o=1, w=2, fill=1) + circ(810, 170, 7, o=.7, w=2, fill=.4))
    o.append(label(830, 78, "15%", size=30, ls=1, anchor="start", fill=INK, family="Pagella"))
    o.append(label(830, 178, "12%", size=30, ls=1, anchor="start", fill=MUTE, family="Pagella"))
    o.append(label(450, 400, "LUMPY OR SMOOTH?", size=15, ls=6, fill=G))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big" style="font-size:96px">Chip stocks are up 36% this year. <em>It felt like a&nbsp;crash.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_dots(),
         html='<div class="body">This year the chip index closed up or down 5% on 33 days. In 2008: 23. <em>It’s still up 36% for the&nbsp;year.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_coaster(),
         html='<div class="body">The index sits 34% below its June record. Nvidia, the darling, is down 25% for the year. <em>Nobody remembers the gain. Everybody remembers the&nbsp;drops.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_dotcom(),
         html='<div class="body">2000 and 2001 were even wilder. From its March 2000 peak, the chip index fell 84%. <em>The swings weren’t what broke people. The price they’d paid&nbsp;was.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_toll(),
         html='<div class="body">Volatility is the toll, not the risk. <em>Risk is paying more than a business will ever earn&nbsp;back.</em></div>'),
    dict(kind="quote", eyebrow="On Lumpy Returns", art="",
         html='<div class="small" style="margin:0 0 46px;color:var(--mute)">After “Gyrations in Berkshire’s earnings don’t bother us in the least”</div>'
              '<div class="big" style="font-size:80px;line-height:1.16"><span class="mk">“</span>Charlie and I would much rather earn a lumpy 15% over time than a smooth&nbsp;12%.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 1996</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_ledger(),
         html='<div class="body">Grade your year on what your businesses earned and what you paid for them. <em>How it felt doesn’t get a&nbsp;column.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_fork(),
         html='<div class="big" style="font-size:68px">Lumpy 15% or smooth 12%? <em>Which would you really sit&nbsp;through?</em></div>'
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
