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
    """Hook: a photocopier line drawing printing out a rising chart."""
    o = []
    # sheet coming out, tilted up-right
    sheet = '<g transform="translate(430,20) rotate(6)">'
    sheet += rect(0, 0, 210, 240, o=1, sw=2, fill=.06)
    pts = [(25, 220), (60, 200), (95, 196), (135, 120), (180, 70)]
    sheet += path(pts, o=1, w=2.4)
    sheet += circ(180, 70, 6, o=1, w=2, fill=1)
    sheet += ln(25, 235, 190, 235, o=.4, w=1)
    sheet += label(105, 40, "+127%", size=30, ls=1, fill=INK, family="Pagella")
    sheet += '</g>'
    o.append(sheet)
    # machine body
    o.append(rrect(250, 250, 400, 170, 10, o=1, sw=2.2, fill=.04).replace('fill="#c9a96a"','fill="#101317"').replace('fill-opacity="0.04"','fill-opacity="1"'))
    o.append(rrect(270, 214, 360, 36, 6, o=.8, sw=1.6).replace('fill="#c9a96a"','fill="#101317"').replace('fill-opacity="0"','fill-opacity="1"'))            # lid
    o.append(ln(280, 300, 620, 300, o=.35, w=1))                     # tray seam
    o.append(rect(300, 330, 160, 14, o=.5, sw=1.2))                  # paper slot
    o.append(circ(580, 340, 9, o=.9, w=1.6) + circ(610, 340, 5, o=.6, w=1.2, fill=.5))
    o.append(ln(250, 420, 650, 420, o=.6, w=1.4))
    o.append(ln(270, 420, 270, 440, o=.6, w=1.4) + ln(630, 420, 630, 440, o=.6, w=1.4))
    o.append(label(450, 470, "AN OFFICE MACHINE · AN AI TRADE", size=13, ls=3, fill=G))
    return "".join(o)


def art_climb():
    """What's happening: daily closes Dec 16-22 crossing the $1 line."""
    o = []
    days = [("DEC 16", .55), ("DEC 17", .72), ("DEC 18", .75), ("DEC 21", 1.07), ("DEC 22", 1.25)]
    y = lambda v: 420 - (v - .4) / (1.4 - .4) * 340
    xs = [130 + i * 160 for i in range(5)]
    o.append(ln(80, 420, 820, 420, o=.5, w=1.4))
    o.append(ln(80, y(1), 820, y(1), o=.55, w=1.2, dash="4 8"))
    o.append(label(80, y(1) + 26, "$1 · NASDAQ MINIMUM BID", size=12, ls=3, anchor="start", fill=G))
    pts = [(x, y(v)) for x, (_, v) in zip(xs, days)]
    o.append(path(pts, o=1, w=2.6))
    for (x, yy), (d, v) in zip(pts, days):
        o.append(circ(x, yy, 7, o=1, w=2, fill=1))
        o.append(label(x, yy - 22, f"${v:.2f}", size=24, ls=1, fill=INK, family="Pagella"))
        o.append(label(x, 450, d, size=12, ls=3))
    o.append(label(450, 30, "XEROX · DAILY CLOSES · DEC 16–22, 2026", size=13, ls=3, fill=G))
    return "".join(o)


def art_crowd():
    """Crowd: a float nearly half short, beside a blank company announcement."""
    o = []
    cx, cy, r = 250, 240, 150
    o.append(circ(cx, cy, r, o=.8, w=2))
    # ~48% wedge
    a = math.radians(-90 + 0.48 * 360)
    x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a)
    o.append(f'<path d="M{cx},{cy} L{cx},{cy - r} A{r},{r} 0 0,1 {x1:.1f},{y1:.1f} Z" fill="{G}" fill-opacity=".35" stroke="{G}" stroke-width="2"/>')
    o.append(label(cx, 430, "SHORT · NEARLY HALF THE FLOAT", size=12, ls=3, fill=G))
    # blank press release
    o.append(rect(520, 70, 250, 320, o=1, sw=2, fill=.04))
    o.append(label(645, 112, "PRESS RELEASE", size=13, ls=4, fill=MUTE))
    o.append(ln(550, 130, 740, 130, o=.5, w=1))
    for k in range(6):
        o.append(ln(550, 170 + k * 34, 740, 170 + k * 34, o=.18, w=1, dash="2 8"))
    o.append(label(645, 430, "NEW DEMAND ANNOUNCED · NONE", size=12, ls=3, fill=G))
    return "".join(o)


def art_icedtea():
    """History: a tall glass with a chain link for a straw. 2017."""
    o = []
    # glass (tapered)
    o.append(path([(340, 90), (370, 400), (530, 400), (560, 90)], o=1, w=2.4))
    o.append(ln(352, 180, 548, 180, o=.4, w=1.2))                    # liquid line
    for (x, y, s) in [(400, 240, 26), (480, 300, 22), (430, 340, 18)]:
        o.append(rrect(x - s / 2, y - s / 2, s, s, 4, o=.6, sw=1.4))  # ice cubes
    # chain-link straw
    o.append('<g transform="rotate(14 470 140)">' + rrect(455, 60, 30, 70, 15, o=1, sw=2.2) + rrect(455, 112, 30, 70, 15, o=.8, sw=2.2) + '</g>')
    o.append(label(150, 150, "DEC 21, 2017", size=14, ls=3, fill=G))
    o.append(label(150, 190, "RENAMED", size=12, ls=3))
    o.append(label(750, 150, "FEB 2018", size=14, ls=3, fill=G))
    o.append(label(750, 190, "DELISTED", size=12, ls=3))
    o.append(label(450, 455, "ICED TEA · NOW WITH BLOCKCHAIN", size=13, ls=3, fill=G))
    return "".join(o)


def art_scale():
    """Principle: price spikes up while the cash-flow outlook bars step down."""
    o = [ln(80, 420, 820, 420, o=.5, w=1.4)]
    # cash flow outlook bars
    o.append(rect(150, 420 - 250, 120, 250, o=.9, sw=2, fill=.12))
    o.append(rect(330, 420 - 100, 120, 100, o=.9, sw=2, fill=.3))
    o.append(label(210, 150, "~$250M", size=26, ls=1, fill=INK, family="Pagella"))
    o.append(label(390, 300, "$50–100M", size=26, ls=1, fill=INK, family="Pagella"))
    o.append(label(300, 455, "2026 FREE CASH FLOW OUTLOOK · BEFORE / AFTER", size=11, ls=2))
    # price spike
    rnd = random.Random(7)
    pts = [(540 + k * 7, 380 - rnd.uniform(-8, 8)) for k in range(20)]
    pts += [(680 + k * 6, 380 - (k ** 1.6) * 2.8) for k in range(1, 22)]
    o.append(path(pts, o=1, w=2.2))
    o.append(circ(*pts[-1], 6, o=1, w=2, fill=1))
    o.append(label(680, 455, "THE STOCK · DECEMBER", size=11, ls=2))
    o.append(ln(500, 80, 500, 420, o=.3, w=1, dash="3 7"))
    o.append(label(450, 40, "THE BUSINESS · THE VOTE", size=13, ls=3, fill=G))
    return "".join(o)


def art_note():
    """Investor's move: an index card. 'A headline' struck through."""
    o = [rrect(170, 30, 560, 410, 6, o=1, sw=2.2, fill=.04)]
    o.append(label(450, 88, "BEFORE YOU CHASE IT", size=16, ls=5, fill=G) + ln(210, 110, 690, 110, o=.6, w=1.4))
    o.append(label(215, 180, "WHAT CHANGED IN THE BUSINESS?", size=15, ls=3, anchor="start", fill=INK))
    o.append(label(215, 250, "A HEADLINE", size=15, ls=3, anchor="start", fill=MUTE))
    o.append(path([(205, 244), (345, 244)], o=1, w=2.4))
    o.append(label(215, 320, "ORDERS · CASH · DEBT", size=15, ls=3, anchor="start", fill=INK))
    for yy in (272, 342, 400):
        o.append(ln(215, yy, 685, yy, o=.25, w=1))
    o.append(rect(655, 302, 22, 22, o=.8, sw=1.6))
    return "".join(o)


def art_stack():
    """Closing: a stack of paper, a dashed arc up and back down."""
    o = []
    for k in range(7):
        o.append(f'<path d="M{300 + k * 2},{400 - k * 16} L{560 + k * 2},{400 - k * 16} L{600 + k * 2},{370 - k * 16} L{340 + k * 2},{370 - k * 16} Z" fill="{G}" fill-opacity="{.03 + k * .01}" stroke="{G}" stroke-opacity="{.4 + k * .08}" stroke-width="1.6"/>')
    o.append(path(smooth([(220, 300), (330, 90), (470, 40), (600, 110), (690, 320)], 14), o=.8, w=2, dash="6 8"))
    o.append(circ(470, 40, 6, o=1, w=2, fill=1))
    o.append(label(450, 455, "WHAT GOES UP ON A STORY", size=13, ls=3, fill=G))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big">The hottest AI trade of Christmas week? <em>A&nbsp;photocopier.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_climb(),
         html='<div class="body">A Dec. 18 report said some bosses told staff to print key data in case AI hackers strike. <em>Xerox stock rose 127% in four&nbsp;sessions.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Is Doing", art=art_crowd(),
         html='<div class="body">Shorts held nearly half the float. Buyers held a story. <em>The company announced no new&nbsp;demand.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_icedtea(),
         html='<div class="body">2017: Long Island Iced Tea renamed itself Long Blockchain. Shares rose as much as 500% before the open. <em>It had no blockchain deals. Nasdaq delisted it in&nbsp;2018.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_scale(),
         html='<div class="body">Mr. Market votes on stories in days. <em>Value is set by cash, over years.</em> This fall, Xerox cut its free cash flow outlook by up to&nbsp;80%.</div>'),
    dict(kind="quote", eyebrow="On Stocks and Businesses", art="",
         html='<div class="big" style="font-size:72px;line-height:1.18"><span class="mk">“</span>In the long term, there is a 100 percent correlation between the success of the company and the success of its&nbsp;stock.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">PETER LYNCH</div><div class="src">Beating the Street, 1993</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_note(),
         html='<div class="body">Before you chase a move, write down what changed in the business. <em>If the honest answer is “a headline,” only the price&nbsp;moved.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_stack(),
         html='<div class="big" style="font-size:66px">What’s the strangest story you’ve seen move a stock? <em>Tell us&nbsp;below.</em></div>'),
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
