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
    """Hook: a clock at 3 a.m. beside a breaking-news banner."""
    cx, cy = 300, 240
    o = [circ(cx, cy, 170, o=1, w=2.4, fill=.03), circ(cx, cy, 152, o=.3, w=1)]
    for k in range(60):
        a = math.radians(k * 6)
        r0 = 132 if k % 5 == 0 else 142
        o.append(ln(cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + 150 * math.cos(a), cy + 150 * math.sin(a), o=.6 if k % 5 == 0 else .3, w=1.6 if k % 5 == 0 else 1))
    # hour hand at 3, minute hand at 12
    o.append(path([(cx, cy), (cx + 82, cy)], o=1, w=5))
    o.append(path([(cx, cy), (cx, cy - 118)], o=1, w=3))
    o.append(circ(cx, cy, 7, o=1, w=2, fill=1))
    o.append(label(cx, cy + 74, "3:00 A.M.", size=14, ls=4, fill=G))
    # banner
    o.append(rrect(520, 120, 330, 64, 4, o=1, sw=2.2, fill=.12))
    o.append(label(685, 160, "BREAKING", size=20, ls=7, fill=INK))
    for k in range(4):
        yy = 230 + k * 40
        o.append(ln(520, yy, 850 - (k % 3) * 60, yy, o=.45, w=2))
    o.append(label(520, 410, "HEADLINE ≠ SELL ORDER", size=14, ls=3, anchor="start"))
    return "".join(o)


def art_gauge():
    """What's happening: a 0 to -10% scale, filled only to -0.43%."""
    o = []
    x0, x1, y = 110, 790, 220
    o.append(rect(x0, y - 30, x1 - x0, 60, o=.8, sw=2, fill=.02))
    fill_w = (x1 - x0) * 0.43 / 10
    o.append(rect(x0, y - 30, fill_w, 60, o=1, sw=0, fill=.85))
    for k in range(11):
        xx = x0 + (x1 - x0) * k / 10
        o.append(ln(xx, y + 44, xx, y + 58, o=.6))
        o.append(label(xx, y + 86, ("0" if k == 0 else f"−{k}%"), size=14, ls=2))
    o.append(label(x0, y - 70, "S&P 500 · DEC 28 · 11:37 A.M. ET", size=14, ls=3, anchor="start", fill=G))
    o.append(big(x0 + 70, y + 170, "−0.43%", 56, anchor="start"))
    
    o.append(label(x1, y + 170, "THE WHOLE SCALE: −10%", size=13, ls=3, anchor="end"))
    return "".join(o)


def art_phone():
    """Crowd: a phone stacked with alerts and one glowing button: DO SOMETHING."""
    o = [rrect(320, 10, 260, 460, 34, o=1, sw=2.6, fill=.03), rrect(410, 26, 80, 10, 5, o=.6, sw=1)]
    for k in range(4):
        yy = 66 + k * 70
        o.append(rrect(342, yy, 216, 56, 10, o=.7 - k * .12, sw=1.4, fill=.05))
        o.append(circ(366, yy + 28, 9, o=.7 - k * .12, w=1.4))
        o.append(ln(386, yy + 20, 538 - k * 10, yy + 20, o=.55 - k * .1, w=2))
        o.append(ln(386, yy + 36, 500 - k * 12, yy + 36, o=.35 - k * .06, w=1.6))
    o.append(rrect(352, 372, 196, 60, 30, o=1, sw=2.4, fill=.22))
    o.append(label(450, 409, "DO SOMETHING", size=15, ls=3.5, fill=INK))
    for r, op in ((120, .18), (165, .1)):
        o.append(f'<ellipse cx="450" cy="402" rx="{r}" ry="{r*0.42:.0f}" fill="none" stroke="{G}" stroke-opacity="{op}" stroke-width="1.2"/>')
    return "".join(o)


def art_thirteen():
    """History: a 13-day calendar strip, Oct 16 to 28, 1962, and a 6.6% drawdown bar."""
    o = [label(450, 50, "OCTOBER 1962", size=16, ls=6, fill=G)]
    w = 54
    x0 = 450 - 13 * w / 2
    for i in range(13):
        x = x0 + i * w
        o.append(rect(x + 3, 80, w - 6, 70, o=.9 if i in (0, 12) else .5, sw=1.6 if i in (0, 12) else 1.1, fill=.08 if i in (0, 12) else .02))
        o.append(label(x + w / 2, 124, str(16 + i), size=16, ls=1, fill=INK if i in (0, 12) else MUTE))
    o.append(label(x0, 180, "MISSILES FOUND", size=12, ls=2.5, anchor="start"))
    o.append(label(x0 + 13 * w, 180, "STANDOFF ENDS", size=12, ls=2.5, anchor="end"))
    # drawdown bar
    o.append(ln(130, 260, 770, 260, o=.5, w=1.4))
    o.append(rect(380, 260, 140, 6.6 * 22, o=1, sw=2, fill=.2))
    o.append(label(450, 260 + 6.6 * 22 + 34, "S&P 500 DRAWDOWN: 6.6%", size=14, ls=3, fill=G))
    return "".join(o)


def art_two_speeds():
    """Principle: a jittery price line orbiting a slow, steady business line."""
    o = [ln(80, 420, 840, 420, o=.5, w=1.4)]
    base = lambda x: 360 - (x - 90) * 0.32
    o.append(path([(90, base(90)), (820, base(820))], o=1, w=3.2))
    rnd = random.Random(8)
    pts = []
    for k in range(0, 147):
        x = 90 + k * 5
        pts.append((x, base(x) + 70 * math.sin(k / 5.3) * math.sin(k / 17) + rnd.uniform(-14, 14)))
    o.append(path(pts, o=.6, w=1.4))
    o.append(label(90, 40, "— WHAT THE BUSINESS EARNS · BY THE YEAR", size=13, ls=2.5, anchor="start", fill=G))
    o.append(label(90, 66, "~ WHAT THE SCREEN SAYS · BY THE MINUTE", size=13, ls=2.5, anchor="start"))
    return "".join(o)


def art_rules_card():
    """Investor's move: an index card of sell rules, pinned, written in advance."""
    o = [f'<g transform="rotate(-3 450 240)">', rrect(200, 40, 500, 380, 4, o=1, sw=2.4, fill=.05)]
    o.append(label(450, 100, "MY SELL RULES", size=17, ls=5, fill=G) + ln(240, 122, 660, 122, o=.6, w=1.4))
    o.append(label(450, 146, "WRITTEN BEFORE THE SIRENS", size=11, ls=3))
    for k in range(4):
        yy = 200 + k * 52
        o.append(rect(240, yy - 18, 22, 22, o=.8, sw=1.6))
        o.append(ln(282, yy - 6, 640 - (k % 2) * 80, yy - 6, o=.45, w=1.6))
    o.append(path([(244, 190), (251, 198), (262, 180)], o=1, w=2.4))
    o.append('</g>')
    o.append(circ(450, 44, 11, o=1, w=2, fill=.8))
    return "".join(o)


def footprint(cx, cy, s, flip):
    f = -1 if flip else 1
    o = [f'<ellipse cx="{cx}" cy="{cy}" rx="{26*s}" ry="{50*s}" fill="{G}" fill-opacity=".14" stroke="{G}" stroke-width="2"/>',
         f'<ellipse cx="{cx}" cy="{cy+78*s}" rx="{20*s}" ry="{26*s}" fill="{G}" fill-opacity=".14" stroke="{G}" stroke-width="2"/>']
    for i, (dx, dy, r) in enumerate(((-16, -64, 8), (-2, -72, 7), (11, -68, 6), (21, -60, 5), (28, -50, 4.5))):
        o.append(circ(cx + f * dx * s, cy + dy * s, r * s, o=.9, w=1.6, fill=.14))
    return "".join(o)


def art_stand_here():
    """Closing: two footprints inside a ring marked STAND HERE."""
    o = [circ(450, 240, 190, o=.9, w=2.2, fill=.02), circ(450, 240, 172, o=.3, w=1, dash="2 6")]
    o.append(footprint(400, 220, 1.25, True) + footprint(500, 220, 1.25, False))
    o.append(label(450, 400, "STAND HERE", size=15, ls=6, fill=G))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big" style="font-size:96px">A pre-dawn war headline <em>is not a sell&nbsp;order.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_gauge(),
         html='<div class="body">Before dawn Monday, U.S. jets struck a naval shipyard in Havana. <em>By late morning, the S&amp;P&nbsp;500 was down&nbsp;0.43%.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_phone(),
         html='<div class="body">Phones lit up. Cruise stocks sank. The fear gauge ticked higher. <em>And every instinct said the same thing: do something,&nbsp;now.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_thirteen(),
         html='<div class="body">October 1962: Soviet missiles in Cuba, 13 days at the nuclear brink. <em>The S&amp;P&nbsp;500’s drawdown: 6.6%. Then a lasting&nbsp;recovery.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_two_speeds(),
         html='<div class="body">Mr. Market reprices fear by the minute. Businesses earn by the year. <em>A headline moves the quote far faster than it moves the&nbsp;value.</em></div>'),
    dict(kind="quote", eyebrow="On Market Turmoil", art="",
         html='<div class="small" style="margin:0 0 46px;color:var(--mute)">Better advice than “don’t just stand there”</div>'
              '<div class="big" style="font-size:92px;line-height:1.16"><span class="mk">“</span>Don’t do something, just stand&nbsp;there.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">JOHN C. BOGLE</div><div class="src">Founder of Vanguard · interview, AARP The Magazine, 2017</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_rules_card(),
         html='<div class="body">Write your sell rules before the sirens. <em>If a headline won’t change what a business earns over ten years, it doesn’t get a vote&nbsp;today.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_stand_here(),
         html='<div class="big" style="font-size:68px">What’s the scariest headline you ever sat through <em>without&nbsp;selling?</em></div>'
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
