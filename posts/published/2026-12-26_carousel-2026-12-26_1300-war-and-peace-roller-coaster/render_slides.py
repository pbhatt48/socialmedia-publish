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




def waves(x0, x1, y, amp=7, n=None, o=.8, w=1.8):
    n = n or int((x1 - x0) / 40)
    pts = [(x0 + (x1 - x0) * k / (n * 8), y + amp * math.sin(k / 8 * 2 * math.pi)) for k in range(n * 8 + 1)]
    return path(pts, o=o, w=w)



def tanker(x, base, s=1.0, o=1):
    """Side view of a tanker hull with a stern superstructure."""
    L = 420 * s
    hull = [(x, base - 50 * s), (x + L, base - 50 * s), (x + L - 40 * s, base), (x + 20 * s, base), (x, base - 50 * s)]
    out = [f'<path d="M' + " L".join(f"{a:.1f},{b:.1f}" for a, b in hull) + f'" fill="{G}" fill-opacity=".06" stroke="{G}" stroke-opacity="{o}" stroke-width="2.4" stroke-linejoin="round"/>']
    out.append(rect(x + 20 * s, base - 120 * s, 70 * s, 70 * s, o=o, sw=2.2, fill=.05))
    out.append(rect(x + 34 * s, base - 150 * s, 40 * s, 30 * s, o=o, sw=2))
    out.append(path([(x + 54 * s, base - 150 * s), (x + 54 * s, base - 180 * s)], o=o, w=2))
    for k in range(4):
        cx = x + (150 + k * 62) * s
        out.append(arc(cx, base - 50 * s, 24 * s, 180, 360, o=o * .8, w=1.8, head=False))
    out.append(path([(x + 120 * s, base - 60 * s), (x + L - 20 * s, base - 60 * s)], o=o * .4, w=1.2))
    return "".join(out)


def flame(cx, base, s=1.0, o=1):
    pts = [(cx - 30 * s, base), (cx - 36 * s, base - 40 * s), (cx - 14 * s, base - 70 * s), (cx - 18 * s, base - 40 * s),
           (cx, base - 100 * s), (cx + 8 * s, base - 52 * s), (cx + 26 * s, base - 76 * s), (cx + 34 * s, base - 30 * s), (cx + 28 * s, base)]
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    return f'<path d="{d}" fill="{G}" fill-opacity=".14" stroke="{G}" stroke-opacity="{o}" stroke-width="2" stroke-linejoin="round"/>'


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
    """Hook: a burning tanker on the water, a price spike that collapses above it."""
    o = [waves(60, 840, 420, amp=6, o=.55, w=1.6), waves(110, 790, 450, amp=5, o=.3, w=1.2)]
    o.append(tanker(250, 404, 1.0))
    o.append(flame(560, 352, .9) + flame(620, 352, .6))
    # spike
    sp = smooth([(80, 220), (220, 215), (360, 180), (470, 60), (560, 130), (680, 160), (820, 150)])
    o.append(path(sp, o=.95, w=2.6))
    o.append(circ(470, 60, 7, o=1, w=2, fill=.9) + label(470, 34, "$93.90", size=15, ls=2.5, fill=G))
    o.append(circ(80, 220, 6, o=1, w=2, fill=.9) + label(80, 250, "$82.61", size=13, ls=2.5, fill=G, anchor="start"))
    return "".join(o)


def art_brent():
    """What's happening: Brent, Dec 15 low to Dec 22 high, then back under $88."""
    def y(p):  # $80 -> 400, $96 -> 60
        return 400 - (p - 80) / 16 * 340
    o = [ln(90, 400, 820, 400, o=.5, w=1.4), ln(90, y(88), 820, y(88), o=.35, dash="3 8")]
    o.append(label(830, y(88) + 5, "$88", size=13, ls=2, anchor="start"))
    pts = [(120, y(82.61)), (220, y(84.4)), (320, y(86.9)), (420, y(88.6)), (520, y(90.61)), (620, y(93.90)), (720, y(90.9)), (800, y(87.6))]
    o.append(path(smooth(pts, 10), o=1, w=3))
    o.append(circ(120, y(82.61), 7, o=1, w=2, fill=.9) + label(120, y(82.61) - 22, "$82.61", size=15, ls=2.5, fill=G))
    o.append(circ(620, y(93.90), 7, o=1, w=2, fill=.9) + label(620, y(93.90) - 22, "$93.90", size=15, ls=2.5, fill=G))
    o.append(circ(800, y(87.6), 7, o=1, w=2, fill=.9))
    for x, t in ((120, "DEC 15"), (620, "DEC 22"), (800, "DEC 24")):
        o.append(label(x, 434, t, size=14, ls=3))
    o.append(label(370, 160, "BRENT CRUDE · $ PER BARREL", size=14, ls=3))
    return "".join(o)


def art_coaster():
    """Crowd: a roller-coaster track, peaks marked WAR, dips marked PEACE."""
    pts = [(60, 380), (160, 300), (250, 110), (340, 300), (420, 380), (520, 260), (600, 150), (690, 330), (780, 380), (850, 300)]
    track = smooth(pts, 14)
    o = [path(track, o=1, w=3), path([(x, y + 16) for x, y in track], o=.45, w=1.4)]
    for i in range(0, len(track) - 1, 9):
        x, y_ = track[i]
        o.append(ln(x, y_ + 16, x, 440, o=.22, w=1))
    o.append(ln(40, 440, 860, 440, o=.5, w=1.4))
    o.append(label(250, 80, "WAR", size=16, ls=5, fill=G) + label(600, 120, "WAR", size=16, ls=5, fill=G))
    o.append(label(420, 412, "PEACE", size=14, ls=5) + label(780, 412, "PEACE", size=14, ls=5))
    return "".join(o)


def art_1990():
    """History: WTI, $15 in June 1990, $41 in Oct 1990, then a 33% one-day drop on Jan 17, 1991."""
    def y(p):  # $10 -> 400, $45 -> 70
        return 400 - (p - 10) / 35 * 330
    o = [ln(90, 400, 820, 400, o=.5, w=1.4)]
    pts = [(110, y(15)), (200, y(17)), (290, y(28)), (380, y(41.07)), (470, y(33)), (560, y(29)), (650, y(32))]
    o.append(path(smooth(pts, 10), o=1, w=3))
    o.append(path([(650, y(32)), (668, y(21.4))], o=1, w=3))
    o.append(path([(668, y(21.4)), (720, y(19)), (790, y(18))], o=1, w=3))
    o.append(circ(110, y(15), 7, o=1, w=2, fill=.9) + label(110, y(15) - 22, "$15", size=15, ls=2.5, fill=G))
    o.append(circ(380, y(41.07), 7, o=1, w=2, fill=.9) + label(380, y(41.07) - 22, "$41 · OCT 1990", size=15, ls=2.5, fill=G))
    o.append(label(700, y(32) - 34, "−33% IN A DAY", size=15, ls=2.5, fill=G))
    o.append(ln(668, y(21.4) + 14, 668, 400, o=.4, dash="2 6"))
    o.append(label(110, 434, "JUN 1990", size=14, ls=3) + label(668, 434, "JAN 17, 1991", size=14, ls=3))
    o.append(label(450, 300, "IRAQ INVADES KUWAIT → DESERT STORM", size=13, ls=2.5))
    return "".join(o)


def art_price_value():
    """Principle: a jittery price line around a slow, steady value line."""
    rnd = random.Random(7)
    o = [ln(90, 430, 820, 430, o=.4, w=1.2)]
    val = [(x, 380 - (x - 100) * .2) for x in range(100, 701, 20)]
    o.append(path(val, o=1, w=3.2))
    pr, yv = [], 0
    for i, (x, yb) in enumerate(val):
        yv = .55 * yv + rnd.uniform(-42, 42)
        pr.append((x, yb + yv))
    o.append(path(pr, o=.6, w=1.6))
    ex, ey = val[-1]
    o.append(label(ex + 24, ey - 34, "PRICE · MOOD", size=14, ls=3, anchor="start"))
    o.append(label(ex + 24, ey + 36, "VALUE · FACTS", size=14, ls=3, anchor="start", fill=G))
    o.append(big(450, 110, "Mr. Market", 44, style="italic"))
    o.append(label(450, 148, "NAMES A NEW PRICE EVERY DAY", size=13, ls=3))
    return "".join(o)


def art_card():
    """Investor's move: an index card, 'Why I own it', with numbered lines."""
    o = [rrect(200, 30, 500, 410, 8, o=1, sw=2.4, fill=.05), rrect(212, 42, 476, 386, 5, o=.35, sw=1)]
    o.append(label(450, 96, "WRITTEN BEFORE THE HEADLINE", size=15, ls=3.5, fill=G) + ln(250, 120, 650, 120, o=.4))
    o.append(big(450, 186, "Why I own it", 48, style="italic"))
    for k in range(3):
        yy = 260 + k * 56
        o.append(label(258, yy, f"{k+1}.", size=18, ls=1, fill=G, anchor="start") + ln(292, yy + 2, 640, yy + 2, o=.45, w=1.2))
    return "".join(o)


def art_paper():
    """Closing: a folded newspaper with a blurred headline and a question mark."""
    o = [rrect(240, 60, 420, 360, 4, o=1, sw=2.4, fill=.04), ln(450, 60, 450, 420, o=.3, dash="2 6")]
    o.append(label(450, 104, "THE DAILY HEADLINE", size=15, ls=4, fill=G) + ln(270, 122, 630, 122, o=.6, w=1.4))
    o.append(rect(270, 140, 360, 54, o=.7, sw=1.6, fill=.10))
    o.append(big(450, 180, "?", 46, style="italic"))
    for k in range(6):
        yy = 222 + k * 30
        o.append(ln(270, yy, 432, yy, o=.35) + ln(468, yy, 630 - (k % 3) * 30, yy, o=.35))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big" style="font-size:96px">Tankers burned. Oil jumped nearly 14%. <em>Then it changed its&nbsp;mind.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_brent(),
         html='<div class="body">Tankers were struck near Hormuz and Houthis claimed hits on Saudi energy sites. <em>Brent ran from $82.61 to $93.90 in one&nbsp;week.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_coaster(),
         html='<div class="body">Then came word of no immediate US military plans. Oil fell over 3% in a day. <em>One analyst called it a “war-and-peace roller&nbsp;coaster.”</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_1990(),
         html='<div class="body">October 1990: after Iraq invaded Kuwait, oil hit $41. As Desert Storm began, it fell 33% in a day. <em>The war arrived. The panic&nbsp;left.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_price_value(),
         html='<div class="body">Mr. Market names a price every day, set by his mood. This week he panicked, then relaxed. <em>His prices are offers, not&nbsp;instructions.</em></div>'),
    dict(kind="quote", eyebrow="After Three Decades of Shocks", art="",
         html='<div class="small" style="margin:0 0 46px;color:var(--mute)">Vietnam · two oil shocks · a 508-point crash</div>'
              '<div class="big" style="font-size:66px;line-height:1.22"><span class="mk">“</span>But, surprise – none of these blockbuster events made the slightest dent in Ben Graham’s investment&nbsp;principles.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 1994</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_card(),
         html='<div class="body">Write down why you own what you own, before the next headline. <em>When prices lurch, reread the list, not the&nbsp;ticker.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_paper(),
         html='<div class="big" style="font-size:72px">Which headline came closest to <em>moving you this&nbsp;year?</em></div>'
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
