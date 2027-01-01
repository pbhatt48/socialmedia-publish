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
    return label(x, y, t, size=size, family="Pagella", fill=k.pop("fill", INK), ls=k.pop("ls", 1), **k)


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
    """Hook: a year-end report card. Price row filled in, earnings row left blank."""
    o = [rrect(230, 30, 440, 400, 6, o=1, sw=2.2, fill=.04)]
    o.append(label(450, 80, "REPORT CARD · 2026", size=15, ls=5, fill=G))
    o.append(ln(260, 104, 640, 104, o=.5, w=1.2))
    rows = [("PRICE", "+6.1%", True), ("MOOD SWINGS", "A+", True), ("EARNINGS", "", False), ("CASH FLOW", "", False)]
    for i, (k, v, done) in enumerate(rows):
        y = 160 + i * 66
        o.append(label(270, y, k, anchor="start", size=15, ls=3, fill=MUTE))
        o.append(ln(270, y + 18, 630, y + 18, o=.18, w=1, dash="2 6"))
        if done:
            o.append(big(630, y + 4, v, size=34, anchor="end", style="italic"))
        else:
            o.append(rect(580, y - 24, 50, 34, o=.55, sw=1.2, dash="4 5"))
    o.append(label(450, 465, "GRADED: THE PRICE · UNGRADED: THE BUSINESS", size=12, ls=3))
    return "".join(o)


def art_bars():
    """What's happening: S&P 500 annual return bars, 2025 vs 2026."""
    base = 400
    o = [ln(200, base, 700, base, o=.6, w=1.4)]
    for k in range(1, 5):
        o.append(ln(200, base - k * 80, 700, base - k * 80, o=.1, w=1, dash="2 8"))
    # scale: 20 px per percent
    for x, v, lab, bright in [(330, 16, "2025", False), (570, 6.1, "2026", True)]:
        h = v * 17
        o.append(rect(x - 60, base - h, 120, h, o=1 if bright else .45, sw=2 if bright else 1.4, fill=.16 if bright else .04))
        o.append(big(x, base - h - 22, ("~16%" if not bright else "+6.1%"), size=36, style="italic",
                     fill=INK if bright else MUTE))
        o.append(label(x, base + 36, lab, size=15, ls=4, fill=G if bright else MUTE))
    o.append(label(450, 30, "S&amp;P 500 · CALENDAR-YEAR GAIN", size=13, ls=4, fill=G))
    o.append(label(450, 465, "WORST YEAR IN THREE", size=12, ls=4))
    return "".join(o)


def art_dow():
    """Crowd: the Dow's 2026 path, low in March, high in August, end of year."""
    # value -> y ; 44k..56k mapped to 420..60
    def Y(v): return 420 - (v - 44000) / 12000 * 360
    def X(m): return 110 + m * 680 / 12
    pts = [(0, 48300), (1.2, 50200), (2.6, 45167), (3.6, 49800), (5, 51500), (7.6, 54349),
           (9.4, 52600), (10.6, 48147), (11.4, 50300), (12, 49521)]
    P = [(X(m), Y(v)) for m, v in pts]
    o = [ln(110, 420, 790, 420, o=.5, w=1.2)]
    for v in (46000, 50000, 54000):
        o.append(ln(110, Y(v), 790, Y(v), o=.1, w=1, dash="2 8"))
        o.append(label(96, Y(v) + 5, f"{v // 1000}K", anchor="end", size=12, ls=1))
    o.append(path(smooth(P, 10), o=1, w=2.4))
    for (m, v), t, dy in [((2.6, 45167), "LOW · MARCH", 10), ((7.6, 54349), "HIGH · AUGUST", -26), ((12, 49521), "END", -26)]:
        o.append(circ(X(m), Y(v), 7, o=1, w=1.8, fill=1))
        if t.startswith("LOW"):
            o.append(label(X(m) + 18, Y(v) + 5, t, size=12, ls=3, fill=G, anchor="start"))
        else:
            o.append(label(X(m) if m < 11 else X(m) - 10, Y(v) + dy, t, size=12, ls=3, fill=G, anchor="middle" if m < 11 else "end"))
    for i, mth in enumerate("JFMAMJJASOND"):
        o.append(label(X(i + .5), 448, mth, size=11, ls=1))
    o.append(label(450, 34, "DOW JONES INDUSTRIAL AVERAGE · 2026", size=13, ls=4, fill=G))
    return "".join(o)


def art_1987():
    """History: 1987 path: climb to August, the October cliff, year ends slightly up."""
    def X(m): return 110 + m * 680 / 12
    def Y(p): return 400 - p * 5.2   # p = % vs start of year
    pts = [(0, 0), (2, 20), (4, 24), (6, 33), (7.7, 44), (9.2, 36), (9.6, 18)]
    P = [(X(m), Y(p)) for m, p in pts]
    o = [ln(110, Y(0), 790, Y(0), o=.35, w=1.2, dash="3 7")]
    o.append(label(96, Y(0) + 5, "0%", anchor="end", size=12, ls=1))
    o.append(path(smooth(P, 10), o=1, w=2.4))
    # the crash: a straight vertical drop
    cx = X(9.6)
    o.append(path([(cx, Y(18)), (cx + 4, Y(-6))], o=1, w=2.6))
    o.append(path(smooth([(cx + 4, Y(-6)), (X(10.4), Y(-1)), (X(11.2), Y(3)), (X(12), Y(2))], 8), o=1, w=2.4))
    o.append(circ(X(7.7), Y(44), 7, o=1, w=1.8, fill=1))
    o.append(label(X(7.7), Y(44) - 22, "+44% · AUGUST", size=12, ls=3, fill=G))
    o.append(label(cx - 14, Y(6), "−22.6% IN ONE DAY", size=12, ls=3, fill=G, anchor="end"))
    o.append(circ(X(12), Y(2), 7, o=1, w=1.8, fill=1))
    o.append(label(X(12), Y(2) - 22, "YEAR: ~+2%", size=12, ls=3, fill=G, anchor="end"))
    o.append(label(450, 34, "THE DOW · 1987", size=13, ls=4, fill=G))
    return "".join(o)


def art_two_lines():
    """Principle: a jagged price line over a calm, rising staircase of earnings."""
    rnd = random.Random(11)
    pts = []
    for k in range(41):
        x = 130 + k * 16
        base = 330 - k * 3.6
        pts.append((x, base + rnd.uniform(-60, 60)))
    o = [path(pts, o=.5, w=1.6)]
    stair = []
    y = 380
    for k in range(8):
        x0, x1 = 130 + k * 80, 130 + (k + 1) * 80
        stair += [(x0, y), (x1, y)]
        y -= 22
    o.append(path(stair, o=1, w=2.6))
    o.append(ln(130, 40, 170, 40, o=.5, w=1.6) + label(184, 45, "PRICE · MOOD", size=12, ls=3, anchor="start"))
    o.append(ln(130, 74, 170, 74, o=1, w=2.6) + label(184, 79, "EARNINGS · FACT", size=12, ls=3, fill=G, anchor="start"))
    o.append(ln(130, 420, 770, 420, o=.4, w=1.2))
    return "".join(o)


def art_ledger():
    """Investor's move: a ledger: three rows, 2025 vs 2026, with check marks."""
    o = [rrect(200, 40, 500, 380, 6, o=1, sw=2.2, fill=.04)]
    o.append(label(450, 90, "YOUR HOLDINGS · KEEP SCORE HERE", size=13, ls=4, fill=G))
    o.append(ln(230, 112, 670, 112, o=.5, w=1.2))
    o.append(label(520, 146, "2025", size=13, ls=3))
    o.append(label(620, 146, "2026", size=13, ls=3, fill=G))
    for i, k in enumerate(["SOLD", "EARNED", "OWED"]):
        y = 212 + i * 72
        o.append(label(240, y, k, anchor="start", size=16, ls=4, fill=INK))
        o.append(ln(240, y + 22, 660, y + 22, o=.15, w=1, dash="2 6"))
        o.append(ln(490, y - 6, 550, y - 6, o=.35, w=1.4))
        o.append(path([(600, y - 8), (612, y + 2), (636, y - 20)], o=1, w=2.2))
    o.append(ln(240, 400, 660, 400, o=.0))
    o.append(label(450, 465, "NOT ON THE LIST: THE DECEMBER 31 PRICE", size=12, ls=3))
    return "".join(o)


def art_calendar():
    """Closing: a torn-off 2026 calendar page and a fresh 2027 page behind it."""
    o = [rrect(340, 40, 340, 360, 8, o=.5, sw=1.6, fill=.02)]
    o.append(label(510, 96, "2027", size=18, ls=6, fill=G))
    o.append(ln(340, 120, 680, 120, o=.3, w=1.2))
    front = fill_bg(rrect(220, 80, 340, 360, 8, o=1, sw=2.2, fill=0))
    o.append(f'<g transform="rotate(-7 390 260)">{front}'
             f'{label(390, 136, "2026", size=18, ls=6, fill=MUTE)}'
             f'{ln(220, 160, 560, 160, o=.4, w=1.2)}'
             f'{big(390, 320, "?", size=120, style="italic", fill=G)}</g>')
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="2026 · The Report Card", art=art_hook(),
         html='<div class="big">2026 just handed out its report card. <em>It graded the wrong&nbsp;thing.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_bars(),
         html='<div class="body">The S&amp;P 500 ended 2026 up 6.1%, its worst year in three, <em>after a war, an oil shock and two Fed&nbsp;hikes.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Felt", art=art_dow(),
         html='<div class="body">The Dow sank to 45,167 in March, soared to 54,349 in August, ended at 49,521. <em>The crowd felt every&nbsp;inch.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_1987(),
         html='<div class="body">1987: the Dow was up 44% by August, then lost 22.6% in one October day. <em>It still ended the year up about&nbsp;2%.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_two_lines(),
         html='<div class="body">A price is a mood. An earnings report is a fact. <em>One year of moods says little about what a business is&nbsp;worth.</em></div>'),
    dict(kind="quote", eyebrow="Written After 1987", art="",
         html='<div class="big" style="font-size:56px;line-height:1.2"><span class="mk">“</span>Following Ben’s teachings, Charlie and I let our marketable equities tell us by their operating results — not by their daily, or even yearly, price quotations — whether our investments are&nbsp;successful.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">1987 Berkshire Hathaway shareholder letter</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_ledger(),
         html='<div class="body">Grade 2026 on what your businesses sold, earned and owed versus 2025. <em>Let the price grade itself&nbsp;later.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_calendar(),
         html='<div class="big" style="font-size:66px">Did your holdings have a bad 2026, <em>or just a bad price?</em> Tell us&nbsp;below.</div>'),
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
