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






def fill_bg(s):
    return s.replace('fill="#c9a96a" fill-opacity="0"', 'fill="#101317" fill-opacity="1"')


def art_hook():
    """Hook: a dot-plot column for 2027, one dot circled, and a faded earlier column."""
    o = [ln(140, 420, 760, 420, o=.5, w=1.4)]
    for k in range(6):
        yy = 100 + k * 60
        o.append(ln(140, yy, 760, yy, o=.12, w=1, dash="2 8"))
    rnd = random.Random(3)
    # earlier forecast, faded
    for yy in [300, 300, 312, 312, 288, 324, 300, 336, 276]:
        o.append(circ(300 + rnd.uniform(-34, 34), yy, 9, o=.3, w=1.4))
    o.append(label(300, 455, "LAST FORECAST", size=12, ls=3))
    # new forecast
    for yy in [204, 204, 192, 216, 204, 180, 228, 192, 216, 168]:
        o.append(circ(600 + rnd.uniform(-34, 34), yy, 9, o=1, w=1.8, fill=.9))
    o.append(circ(600, 198, 70, o=.7, w=1.4, dash="5 7"))
    o.append(label(600, 455, "THIS FORECAST", size=12, ls=3, fill=G))
    o.append(path(smooth([(330, 260), (420, 190), (520, 200)], 10), o=.6, w=1.6, dash="4 7"))
    o.append(label(450, 50, "THE DOTS · 2027", size=13, ls=4, fill=G))
    return "".join(o)


def art_minutes():
    """What's happening: the minutes page, one line underlined, plus closing figures."""
    o = [rect(110, 40, 300, 380, o=1, sw=2, fill=.04)]
    o.append(label(260, 84, "MINUTES · DEC. 8–9", size=12, ls=3, fill=MUTE))
    o.append(ln(140, 102, 380, 102, o=.5, w=1))
    for k in range(8):
        yy = 140 + k * 34
        w = 220 if k != 4 else 230
        o.append(ln(140, yy, 140 + w, yy, o=.22, w=1, dash="2 7"))
    o.append(label(140, 282, "FURTHER INCREASES", size=15, ls=3, anchor="start", fill=INK))
    o.append(ln(138, 292, 362, 292, o=1, w=2.4))
    # figures
    o.append(big(640, 150, "−0.84%", size=64))
    o.append(label(640, 186, "S&amp;P 500 · DEC. 30 · THIRD DAY DOWN", size=12, ls=3, fill=G))
    o.append(ln(520, 240, 760, 240, o=.35, w=1))
    o.append(big(640, 330, "5.06%", size=64))
    o.append(label(640, 366, "10-YEAR TREASURY YIELD · CLOSE", size=12, ls=3, fill=G))
    return "".join(o)


def art_crowd():
    """Crowd: a magnifying glass over a cluster of dots, the 50,000 line crossed."""
    o = []
    rnd = random.Random(11)
    for k in range(26):
        o.append(circ(260 + rnd.uniform(-120, 120), 240 + rnd.uniform(-110, 110), 7, o=.45, w=1.2, fill=.3))
    o.append(circ(260, 240, 110, o=1, w=2.6))
    o.append(path([(338, 318), (430, 410)], o=1, w=8))
    # Dow line
    o.append(ln(520, 200, 820, 200, o=.6, w=1.2, dash="4 8"))
    o.append(label(820, 186, "50,000", size=13, ls=3, anchor="end", fill=G))
    o.append(path(smooth([(520, 120), (600, 150), (680, 170), (740, 230), (820, 260)], 10), o=1, w=2.4))
    o.append(circ(820, 260, 6, o=1, w=2, fill=1))
    o.append(label(670, 320, "THE DOW · BACK BELOW", size=12, ls=3))
    o.append(label(450, 465, "READING THE DOTS LIKE SCRIPTURE", size=13, ls=3, fill=G))
    return "".join(o)


def art_1994():
    """History: fed funds steps 3% to 6%, Feb 1994 to Feb 1995, then the 1995 stock year."""
    o = [ln(80, 420, 820, 420, o=.5, w=1.4)]
    y = lambda r: 420 - (r - 2) * 75
    steps = [(0, 3.0), (1, 3.25), (2, 3.5), (3, 3.75), (4, 4.25), (5, 4.75), (6, 5.5), (7, 6.0)]
    pts = []
    for i, (k, r) in enumerate(steps):
        x0 = 110 + k * 50
        pts += [(x0, y(r)), (x0 + 50, y(r))]
    o.append(path(pts, o=1, w=2.6))
    o.append(circ(110, y(3), 6, o=1, w=2, fill=1) + circ(510, y(6), 6, o=1, w=2, fill=1))
    o.append(big(130, y(3) - 22, "3%", size=34, anchor="start"))
    o.append(big(490, y(6) - 22, "6%", size=34, anchor="end"))
    o.append(label(110, 450, "FEB 1994", size=12, ls=3, anchor="start"))
    o.append(label(510, 450, "FEB 1995", size=12, ls=3, anchor="end"))
    o.append(ln(590, 80, 590, 420, o=.3, w=1, dash="3 7"))
    o.append(rect(650, 420 - 230, 110, 230, o=.9, sw=2, fill=.18))
    o.append(big(705, 170, "+34%", size=40))
    o.append(label(705, 450, "S&amp;P 500 · 1995", size=12, ls=3, fill=G))
    o.append(label(310, 50, "THE FED'S KEY RATE", size=13, ls=4, fill=G))
    return "".join(o)


def art_fork():
    """Principle: one forecast path that forks between September and December."""
    o = [ln(80, 420, 820, 420, o=.5, w=1.4)]
    base = [(100, 330), (250, 300), (400, 250)]
    o.append(path(smooth(base, 10), o=1, w=2.4))
    o.append(circ(400, 250, 7, o=1, w=2, fill=1))
    o.append(path(smooth([(400, 250), (560, 245), (800, 245)], 10), o=.45, w=2, dash="6 8"))
    o.append(path(smooth([(400, 250), (560, 190), (800, 120)], 10), o=1, w=2.4, dash="6 8"))
    o.append(label(800, 275, "SEPTEMBER", size=12, ls=3, anchor="end"))
    o.append(label(800, 100, "DECEMBER", size=12, ls=3, anchor="end", fill=G))
    o.append(label(400, 450, "TODAY", size=12, ls=3))
    o.append(label(450, 50, "THE OUTLOOK FOR 2027 · TWO VERSIONS", size=13, ls=3, fill=G))
    return "".join(o)


def art_card():
    """Investor's move: index card, the rates question struck through."""
    o = [rrect(150, 30, 600, 410, 6, o=1, sw=2.2, fill=.04)]
    o.append(label(450, 88, "THE QUESTION TO ASK", size=16, ls=5, fill=G) + ln(190, 110, 710, 110, o=.6, w=1.4))
    o.append(label(195, 180, "WHAT WILL RATES DO?", size=15, ls=3, anchor="start", fill=MUTE))
    o.append(path([(185, 174), (448, 174)], o=1, w=2.4))
    o.append(label(195, 260, "WHAT DOES IT EARN?", size=15, ls=3, anchor="start", fill=INK))
    o.append(label(195, 340, "CAN IT CARRY ITS DEBT AT 5%?", size=15, ls=3, anchor="start", fill=INK))
    for yy in (202, 282, 362):
        o.append(ln(195, yy, 705, yy, o=.25, w=1))
    o.append(rect(670, 242, 22, 22, o=.8, sw=1.6) + rect(670, 322, 22, 22, o=.8, sw=1.6))
    return "".join(o)


def art_calendar():
    """Closing: a calendar page, eight meeting days ringed, a question mark."""
    o = [rrect(240, 40, 420, 380, 8, o=1, sw=2.2, fill=.04)]
    o.append(ln(240, 100, 660, 100, o=.6, w=1.4))
    o.append(label(450, 80, "2027", size=18, ls=6, fill=G))
    for r in range(5):
        for c in range(7):
            cx, cy = 280 + c * 57, 140 + r * 60
            o.append(circ(cx, cy, 3, o=.35, w=1, fill=.4))
    for (r, c) in [(0, 2), (1, 5), (2, 1), (2, 4), (3, 3), (3, 6), (4, 0), (4, 5)]:
        o.append(circ(280 + c * 57, 140 + r * 60, 16, o=.9, w=1.6))
    o.append(label(450, 465, "EIGHT MEETINGS · ZERO PROMISES", size=13, ls=3, fill=G))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big">Everyone is trading the Fed’s 2027 forecast. <em>Nobody checked its last&nbsp;one.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_minutes(),
         html='<div class="body">Dec. 30: Fed minutes showed almost all officials see more hikes ahead. <em>Stocks fell for a third straight&nbsp;day.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Is Doing", art=art_crowd(),
         html='<div class="body">The Dow slipped back below 50,000. Now every dot on the Fed’s chart is read <em>like&nbsp;scripture.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_1994(),
         html='<div class="body">1994: the Fed doubled its key rate to 6% in a year. Bonds were routed. <em>In 1995, the S&amp;P 500 rose&nbsp;34%.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_fork(),
         html='<div class="body">The Fed’s own outlook for 2027 changed in three months. <em>If the forecasters can’t hold a forecast, don’t build on&nbsp;one.</em></div>'),
    dict(kind="quote", eyebrow="On Forecasts", art="",
         html='<div class="big" style="font-size:58px;line-height:1.2"><span class="mk">“</span>Nobody can predict interest rates, the future direction of the economy, or the stock market. Dismiss all such forecasts and concentrate on what’s actually happening to the companies in which you’ve&nbsp;invested.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">PETER LYNCH</div><div class="src">Beating the Street</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_card(),
         html='<div class="body">Swap the question. Not “what will rates do?” but <em>“what does this business earn, and can it carry its debt at&nbsp;5%?”</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_calendar(),
         html='<div class="big" style="font-size:66px">When did a rate forecast last make you money? <em>Tell us&nbsp;below.</em></div>'),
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
