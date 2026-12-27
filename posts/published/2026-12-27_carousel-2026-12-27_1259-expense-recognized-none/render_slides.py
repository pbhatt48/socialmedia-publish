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



def dots(x1, x2, y, o=.45):
    return ln(x1, y, x2, y, o=o, w=1.4, dash="1 7")


def art_hook():
    """Hook: a ledger page. Potential pay, a huge figure. Expense recognized: a dash."""
    o = [rrect(150, 20, 600, 440, 6, o=1, sw=2.4, fill=.04), ln(210, 20, 210, 460, o=.35)]
    o.append(label(470, 76, "COMPENSATION LEDGER", size=15, ls=4, fill=G) + ln(240, 96, 720, 96, o=.6, w=1.4))
    o.append(label(240, 170, "POTENTIAL AWARD", size=14, ls=3, anchor="start"))
    o.append(big(720, 236, "$17,300,000,000", 48, anchor="end"))
    o.append(dots(240, 720, 262))
    o.append(label(240, 330, "EXPENSE RECOGNIZED", size=14, ls=3, anchor="start"))
    o.append(path([(650, 384), (720, 384)], o=1, w=3))
    o.append(dots(240, 720, 420))
    for k in range(3):
        o.append(ln(232, 120 + k * 0, 232, 120, o=0))
    return "".join(o)


def art_stairs():
    """What's happening: five price steps from $278 to $834 above today's $72.43."""
    def y(p):  # $0 -> 420, $900 -> 30
        return 420 - p / 900 * 390
    o = [ln(80, 420, 840, 420, o=.5, w=1.4)]
    steps = [278, 417, 556, 695, 834]
    pts = [(110, y(72.43)), (220, y(72.43))]
    for i, p in enumerate(steps):
        x0 = 220 + i * 120
        pts += [(x0, y(p)), (x0 + 120, y(p))]
    o.append(path(pts, o=1, w=2.8))
    for i, p in enumerate(steps):
        x0 = 220 + i * 120
        o.append(label(x0 + 60, y(p) - 16, f"${p}", size=15, ls=2, fill=G))
        o.append(ln(x0, y(p), x0, 420, o=.18, w=1))
    o.append(circ(110, y(72.43), 7, o=1, w=2, fill=.9))
    o.append(label(110, y(72.43) - 22, "$72.43", size=15, ls=2, fill=G))
    o.append(label(110, 452, "DEC 17, 2026", size=13, ls=3) + label(820, 452, "BY 2038", size=13, ls=3, anchor="end"))
    o.append(label(110, 70, "SHARE-PRICE HURDLES", size=14, ls=3, anchor="start"))
    return "".join(o)


def art_two_columns():
    """Crowd: a crowded page of opinions beside an income statement line that stays blank."""
    o = [rrect(90, 40, 340, 400, 4, o=.8, sw=2, fill=.03), rrect(470, 40, 340, 400, 4, o=1, sw=2.4, fill=.05)]
    o.append(label(260, 86, "OPINIONS", size=15, ls=4, fill=G) + label(640, 86, "INCOME STATEMENT", size=15, ls=4, fill=G))
    o.append(ln(120, 104, 400, 104, o=.5) + ln(500, 104, 780, 104, o=.5))
    rnd = random.Random(3)
    for k in range(9):
        yy = 140 + k * 32
        o.append(ln(120, yy, 400 - rnd.randint(0, 90), yy, o=.45, w=1.4))
    for k, t in enumerate(("REVENUE", "OPERATING COSTS", "STOCK COMP")):
        yy = 160 + k * 70
        o.append(label(500, yy, t, size=13, ls=2.5, anchor="start"))
        if t == "STOCK COMP":
            o.append(path([(740, yy - 5), (780, yy - 5)], o=1, w=3))
            o.append(rect(492, yy - 30, 300, 46, o=.7, sw=1.4, fill=.07))
        else:
            o.append(ln(690, yy - 4, 780, yy - 4, o=.4, w=1.4))
    o.append(ln(500, 390, 780, 390, o=.5))
    return "".join(o)


def art_cap():
    """History: a ceiling marked $1 MILLION. Salary stops under it; options pay curves around it."""
    o = [ln(80, 420, 840, 420, o=.5, w=1.4)]
    o.append(ln(80, 200, 840, 200, o=.9, w=2.4, dash="10 8"))
    o.append(label(840, 186, "$1 MILLION CAP · 1993", size=14, ls=3, anchor="end", fill=G))
    o.append(rect(160, 214, 90, 206, o=1, sw=2.2, fill=.10))
    o.append(label(205, 452, "SALARY", size=13, ls=3))
    # options: a path that swerves around the end of the cap
    sw = smooth([(330, 420), (380, 360), (470, 280), (600, 230), (720, 240), (860, 260), (880, 150), (820, 70), (720, 40)], 12)
    o.append(path(sw, o=1, w=3))
    x1, y1 = 720, 40
    o.append(path([(738, 30), (720, 40), (736, 54)], o=1, w=3))
    o.append(label(470, 452, "“PERFORMANCE-BASED” PAY", size=13, ls=3))
    o.append(label(700, 92, "EXEMPT", size=15, ls=4, fill=G, anchor="end"))
    return "".join(o)


def art_compass():
    """Principle: a compass whose needle points not north but to a price."""
    cx, cy = 450, 250
    o = [circ(cx, cy, 190, o=1, w=2.4, fill=.03), circ(cx, cy, 170, o=.35, w=1)]
    for k in range(72):
        a = math.radians(k * 5)
        r0 = 160 if k % 6 else 146
        o.append(ln(cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + 170 * math.cos(a), cy + 170 * math.sin(a), o=.45, w=1))
    o.append(label(cx, cy - 118, "N", size=18, ls=2))
    ang = math.radians(-40)
    tip = (cx + 130 * math.cos(ang), cy + 130 * math.sin(ang))
    tail = (cx - 70 * math.cos(ang), cy - 70 * math.sin(ang))
    nx, ny = -math.sin(ang) * 14, math.cos(ang) * 14
    d = f"M{tip[0]:.1f},{tip[1]:.1f} L{cx+nx:.1f},{cy+ny:.1f} L{tail[0]:.1f},{tail[1]:.1f} L{cx-nx:.1f},{cy-ny:.1f} Z"
    o.append(f'<path d="{d}" fill="{G}" fill-opacity=".35" stroke="{G}" stroke-width="2" stroke-linejoin="round"/>')
    o.append(circ(cx, cy, 8, o=1, w=2, fill=1))
    o.append(label(tip[0] + 150, tip[1] - 30, "THE PAY PLAN", size=14, ls=3, fill=G, anchor="start") + ln(tip[0] + 14, tip[1] - 12, tip[0] + 140, tip[1] - 34, o=.5, dash="2 5"))
    return "".join(o)


def art_proxy():
    """Investor's move: a proxy statement under a magnifying glass."""
    o = [rrect(220, 20, 380, 440, 4, o=1, sw=2.4, fill=.04)]
    o.append(label(410, 70, "PROXY STATEMENT", size=15, ls=4, fill=G) + ln(250, 90, 570, 90, o=.6, w=1.4))
    for k in range(9):
        yy = 130 + k * 34
        o.append(ln(250, yy, 570 - (k % 4) * 40, yy, o=.35, w=1.3))
    o.append(f'<circle cx="560" cy="300" r="92" fill="#111419"/>' + circ(560, 300, 92, o=1, w=3, fill=.06))
    o.append(path([(626, 366), (700, 440)], o=1, w=10))
    o.append(label(560, 292, "HOW", size=15, ls=4, fill=G) + label(560, 318, "THEY'RE PAID", size=13, ls=3, fill=G))
    return "".join(o)


def art_blank_plan():
    """Closing: a blank pay plan with an empty signature line and a question mark."""
    o = [rrect(250, 40, 400, 400, 6, o=1, sw=2.4, fill=.04), rrect(262, 52, 376, 376, 4, o=.35, sw=1)]
    o.append(label(450, 104, "YOUR PAY PLAN", size=15, ls=4, fill=G) + ln(290, 124, 610, 124, o=.6, w=1.4))
    o.append(big(450, 240, "?", 96, style="italic"))
    for k in range(2):
        yy = 300 + k * 40
        o.append(label(296, yy, f"{k+1}.", size=16, ls=1, fill=G, anchor="start") + ln(326, yy + 2, 604, yy + 2, o=.45))
    o.append(ln(296, 396, 470, 396, o=.6) + label(296, 416, "APPROVED BY OWNERS", size=11, ls=2.5, anchor="start"))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big" style="font-size:92px">$17.3 billion of potential CEO pay. <em>Expense recognized so far:&nbsp;none.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_stairs(),
         html='<div class="body">Robinhood granted CEO Vlad Tenev stock worth up to $17.3 billion. <em>The catch: shares must reach $834, over 11 times their price at&nbsp;approval.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Sees", art=art_two_columns(),
         html='<div class="body">Shareholders didn’t vote on it. No tranche is yet deemed probable, so no expense is booked. <em>Everyone has an opinion. The income statement has&nbsp;none.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_cap(),
         html='<div class="body">1993: Congress capped deductible executive pay at $1 million, but exempted “performance-based” pay like options. <em>Pay didn’t shrink. It changed&nbsp;shape.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_compass(),
         html='<div class="body">Incentives are instructions. A pay plan tells managers what to chase, and how hard. <em>Read it as the company’s real strategy&nbsp;memo.</em></div>'),
    dict(kind="quote", eyebrow="On Stock Options", art="",
         html='<div class="small" style="margin:0 0 46px;color:var(--mute)">The realities, summarized quite simply</div>'
              '<div class="big" style="font-size:72px;line-height:1.22"><span class="mk">“</span>If options aren’t a form of compensation, what are they? If compensation isn’t an expense, what is&nbsp;it?<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 1992</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_proxy(),
         html='<div class="body">Before you own a business, read how its managers get paid and what it could cost owners. <em>Incentives predict behavior better than&nbsp;speeches.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_blank_plan(),
         html='<div class="big" style="font-size:72px">If you wrote the CEO’s pay plan, <em>what would it&nbsp;reward?</em></div>'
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
