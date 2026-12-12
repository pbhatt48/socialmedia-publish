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


def facade(x, base, w, h, o=.8, sw=1.4, cols=4):
    """A classical bank front: steps, columns, entablature, pediment."""
    out = []
    out.append(ln(x - 10, base, x + w + 10, base, o=o, w=sw))
    out.append(ln(x - 4, base - h * .05, x + w + 4, base - h * .05, o=o, w=sw))
    top = base - h * .72
    out.append(rect(x, top - h * .08, w, h * .08, o=o, sw=sw))
    out.append(path([(x - 6, top - h * .08), (x + w / 2, base - h), (x + w + 6, top - h * .08)], o=o, w=sw))
    for i in range(cols):
        cx = x + w * (i + .5) / cols
        cw = w / cols * .32
        out.append(rect(cx - cw / 2, top, cw, base - h * .05 - top, o=o * .8, sw=sw * .8))
    return "".join(out)


def art_hook():
    """Hook: a bank facade with a price tag swinging from the pediment and a gavel line beneath."""
    o = [facade(300, 400, 300, 330, o=.9, sw=1.8, cols=5)]
    # string and tag hanging from right corner
    o.append(path([(606, 160), (680, 210)], o=.7, w=1.2))
    o.append(path([(672, 205), (760, 205), (790, 240), (760, 275), (672, 275), (672, 205)], o=.95, w=1.8))
    o.append(circ(684, 240, 5, o=.9, w=1.2))
    o.append(label(735, 248, "−21%", size=20, ls=2, fill=G, family="Pagella"))
    o.append(ln(90, 440, 810, 440, o=.35, w=1))
    o.append(label(450, 472, "KBW BANK INDEX · FROM PEAK", size=14, ls=5))
    return "".join(o)


def art_drop():
    """What's happening: index line from the August peak sliding through the dashed −20% bear-market line."""
    o = [ln(60, 420, 840, 420, o=.4, w=1)]
    rnd = random.Random(4)
    pts, y = [(80, 250)], 250
    for i in range(1, 16):
        y -= rnd.uniform(4, 13)
        pts.append((80 + i * 14, y))
    peak = pts[-1]
    for i in range(1, 36):
        y += rnd.uniform(-5, 12)
        pts.append((peak[0] + i * 15, y))
    py = peak[1]
    last = pts[-1]
    o.append(path(pts, o=.95, w=2.4))
    o.append(circ(peak[0], py, 5, o=.9, w=1.4))
    o.append(label(peak[0], py - 18, "AUGUST PEAK", size=13, ls=4, fill=G))
    bear = py + 150
    o.append(ln(80, bear, 840, bear, o=.55, w=1.2, dash="4 7"))
    o.append(label(90, bear + 26, "−20% · BEAR MARKET LINE", size=13, ls=4, anchor="start"))
    o.append(circ(last[0], last[1], 6, o=0, fill=1))
    return "".join(o)


def art_row():
    """Crowd: ten small bank facades; eight carry a down arrow, two stand dim."""
    o = []
    for i in range(10):
        x = 70 + i * 78
        dim = i in (3, 7)
        o.append(facade(x, 360, 56, 120, o=.3 if dim else .8, sw=1.2, cols=3))
        if not dim:
            o.append(arrow_down(x + 28, 170, 22, o=.9, w=1.8))
    o.append(ln(60, 400, 840, 400, o=.35, w=1))
    o.append(label(450, 440, "8 OF THE 10 LARGEST US BANKS · BEAR MARKET", size=14, ls=4))
    return "".join(o)


def art_1990():
    """History: a stack of loan ledgers under a magnifying glass; one file examined while the rest are ignored."""
    o = []
    for i in range(6):
        y = 380 - i * 34
        o.append(rect(210 + (i % 2) * 14, y - 26, 300, 26, o=.65, sw=1.3))
        o.append(ln(230 + (i % 2) * 14, y - 13, 330 + (i % 2) * 14, y - 13, o=.3, w=1))
    cx, cy = 600, 210
    o.append(circ(cx, cy, 90, o=.95, w=2.2))
    o.append(circ(cx, cy, 80, o=.3, w=1))
    o.append(path([(cx + 64, cy + 64), (cx + 140, cy + 140)], o=.95, w=6))
    for k in range(4):
        o.append(ln(cx - 50, cy - 36 + k * 24, cx + (30 if k == 2 else 50), cy - 36 + k * 24, o=.6, w=1.4))
    o.append(ln(60, 420, 840, 420, o=.4, w=1))
    o.append(label(450, 456, "1990 · $290 MILLION · UNDER 5× EARNINGS", size=14, ls=4))
    return "".join(o)


def art_circle():
    """Principle: a dashed circle holding one clear ledger; question marks drift outside it."""
    o = [circ(450, 230, 170, o=.85, w=1.8, dash="2 8"), circ(450, 230, 178, o=.25, w=1)]
    o.append(rect(380, 170, 140, 120, o=.9, sw=1.6))
    o.append(ln(450, 170, 450, 290, o=.5, w=1))
    for k in range(4):
        o.append(ln(392, 196 + k * 24, 438, 196 + k * 24, o=.5, w=1.2))
        o.append(ln(462, 196 + k * 24, 508, 196 + k * 24, o=.5, w=1.2))
    for (x, y, s) in [(150, 120, 40), (760, 110, 34), (120, 340, 30), (790, 330, 44), (240, 440, 24), (680, 450, 26)]:
        o.append(label(x, y, "?", size=s, ls=0, fill=G, family="Pagella", style="italic"))
    o.append(label(450, 445, "CIRCLE OF COMPETENCE", size=14, ls=5))
    return "".join(o)


def art_tacct():
    """Investor's move: a T-account. Assets on the left; on the right, liabilities with a thin equity sliver."""
    o = []
    x0, xm, x1, top, bot = 200, 450, 700, 90, 390
    o.append(ln(x0, top, x1, top, o=.85, w=1.8))
    o.append(ln(xm, top, xm, bot, o=.85, w=1.8))
    o.append(label(325, 74, "ASSETS", size=14, ls=5, fill=G))
    o.append(label(575, 74, "LIABILITIES · EQUITY", size=14, ls=5, fill=G))
    o.append(rect(240, 110, 170, 270, o=.6, sw=1.2))
    for k in range(9):
        o.append(ln(256, 136 + k * 28, 394 - (k % 3) * 22, 136 + k * 28, o=.35, w=1))
    o.append(rect(490, 110, 170, 246, o=.6, sw=1.2))
    o.append(rect(490, 360, 170, 20, o=1, sw=1.4, fill=.35))
    o.append(path([(670, 370), (730, 370)], o=.7, w=1.2))
    o.append(label(740, 375, "THE CUSHION", size=12, ls=4, anchor="start", fill=G))
    o.append(label(450, 440, "CAN YOU READ THIS?", size=14, ls=5))
    return "".join(o)


def art_close():
    o = [ln(80, 380, 820, 380, o=.4, w=1)]
    o.append(facade(150, 380, 170, 190, o=.35, sw=1.2, cols=4))
    sys.path.insert(0, str(HERE.parents[2] / "studio" / "art"))
    import oak
    t = []
    oak.tree(t, 7, 640, 380, 1.3, 7, alpha=.85)
    o.extend(t)
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big" style="font-size:92px">Wall Street just put America’s biggest banks on sale.<br><em>Or on trial?</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_drop(),
         html='<div class="body">The KBW Bank Index is down 21% from its peak, a nine-month low. <em>Eight of America’s ten biggest banks are now in bear markets.</em></div>'
              '<div class="small">Yahoo Finance · Bloomberg, Dec 10–11, 2026</div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_row(),
         html='<div class="body">A Fed hike on Wednesday. More penciled in for 2027. AI-funding jitters. <em>Nobody is picking which bank to fear. They’re fleeing the whole aisle.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_1990(),
         html='<div class="body">1990: bad loans everywhere, and investors stopped trusting any bank’s numbers. Buffett bought 10% of Wells Fargo for $290 million, <em>under five times earnings.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_circle(),
         html='<div class="body">Circle of competence. A bank is borrowed money, lent where you can’t see it. <em>If you can’t judge the loans, a discount isn’t safety. It’s a guess.</em></div>'),
    dict(kind="quote", eyebrow="On Bank Panics", art="",
         html='<div class="big" style="font-size:66px"><span class="mk">“</span>Our purchases of Wells Fargo in 1990 were helped by a chaotic market in bank stocks. The disarray was appropriate: Month by month the foolish loan decisions of once well-regarded banks were put on public display.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 1990</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_tacct(),
         html='<div class="body">Don’t start with “Is it cheap?” Start with “Can I read this balance sheet?” <em>If not, the bargain belongs to someone else. Let it.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_close(),
         html='<div class="big" style="font-size:66px">Banks in a bear market: <em>a fair verdict, or a fire sale?</em></div>'
              '<div class="small">Make your case in the comments</div>'),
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
