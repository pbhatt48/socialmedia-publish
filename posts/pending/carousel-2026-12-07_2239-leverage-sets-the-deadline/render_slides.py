"""Build slides.json (text + line art) and render each slide to a numbered JPEG."""
import io, json, math, pathlib, random
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = pathlib.Path(__file__).parent.resolve()
G = "#c9a96a"
MUTE = "#8a8578"


def ln(x1, y1, x2, y2, o=.6, w=1.2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{G}" '
            f'stroke-opacity="{o}" stroke-width="{w}" stroke-linecap="round"{d}/>')


def label(x, y, t, anchor="middle", size=13, fill=MUTE):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Inter" font-size="{size}" '
            f'letter-spacing="3" fill="{fill}">{t}</text>')


def path(pts, o=1, w=2.2, dash=None):
    d = " ".join(("M" if i == 0 else "L") + f"{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{G}" stroke-opacity="{o}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"{da}/>')


def jag(x0, y0, x1, y1, n, amp, seed):
    rnd = random.Random(seed)
    pts = [(x0, y0)]
    for i in range(1, n):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + rnd.uniform(-amp, amp)))
    pts.append((x1, y1))
    return pts


def art_cliff():
    """Hook: a long climb, a peak, then a steep jagged fall - and a chain snapping beneath it."""
    up = jag(80, 400, 470, 70, 22, 14, 3)
    down = jag(470, 70, 820, 340, 16, 22, 5)
    o = [ln(80, 430, 820, 430, o=.35), path(up, o=.45, w=1.6), path(down, o=1, w=2.6)]
    o.append(f'<circle cx="470" cy="70" r="6" fill="none" stroke="{G}" stroke-width="1.6"/>')
    o.append(f'<circle cx="820" cy="340" r="6" fill="{G}"/>')
    # broken chain links under the low
    for k, (x, a) in enumerate(((700, -12), (742, 14), (800, -28))):
        o.append(f'<rect x="{x}" y="385" width="34" height="18" rx="9" fill="none" stroke="{G}" '
                 f'stroke-opacity="{.75 - k*.18:.2f}" stroke-width="1.5" transform="rotate({a} {x+17} 394)"/>')
    return "".join(o)


def art_drawdown():
    """News: record high, then a break through the $50,000 floor; the gap measured."""
    o = [ln(80, 420, 830, 420, o=.45), ln(80, 60, 80, 420, o=.25)]
    pts = jag(80, 330, 230, 80, 8, 10, 11) + jag(230, 80, 800, 300, 26, 16, 12)[1:]
    o.append(path(pts, w=2.4))
    o.append(ln(80, 262, 830, 262, o=.55, w=1.2, dash="3 8"))
    o.append(label(300, 284, "$50,000", anchor="start", size=13, fill=G))
    o.append(f'<circle cx="230" cy="80" r="6" fill="none" stroke="{G}" stroke-width="1.6"/>')
    o.append(f'<circle cx="800" cy="300" r="6" fill="{G}"/>')
    o.append(label(230, 52, "RECORD · ABOVE $126K", size=12))
    o.append(ln(860, 80, 860, 300, o=.8, w=1)); o.append(ln(852, 80, 868, 80, o=.8)); o.append(ln(852, 300, 868, 300, o=.8))
    o.append(label(845, 196, "≈ −60%", anchor="end", size=15, fill=G))
    o.append(label(230, 452, "OCT 2025", size=12)); o.append(label(800, 452, "DEC 4, 2026", size=12, fill=G))
    return "".join(o)


def art_dominoes():
    """Crowd: a cascade of dominoes - forced selling triggering forced selling."""
    o = [ln(60, 400, 840, 400, o=.45)]
    n = 11
    for i in range(n):
        x = 110 + i * 64
        ang = -72 if i < 6 else (-72 + (i - 5) * 13 if i < 10 else 0)
        op = .9 if i < 6 else .55
        o.append(f'<rect x="{x}" y="250" width="22" height="150" fill="none" stroke="{G}" '
                 f'stroke-opacity="{op}" stroke-width="1.5" transform="rotate({ang} {x+22} 400)"/>')
        o.append(f'<circle cx="{x+11}" cy="290" r="2.4" fill="{G}" fill-opacity="{op*.8:.2f}" transform="rotate({ang} {x+22} 400)"/>')
    o.append(label(450, 452, "$1B+ LIQUIDATED · 24 HOURS", size=12, fill=G))
    return "".join(o)


def art_ticker():
    """History: a curling ribbon of ticker tape falling past a large outlined 1929."""
    o = [f'<text x="450" y="300" text-anchor="middle" font-family="Pagella" font-style="italic" font-size="230" '
         f'fill="none" stroke="{G}" stroke-opacity=".55" stroke-width="1.3">1929</text>']
    d = "M120,40 C320,60 300,150 180,180 C60,210 120,300 330,300 C520,300 560,360 470,410 C400,450 600,470 800,440"
    o.append(f'<path d="{d}" fill="none" stroke="{G}" stroke-width="16" stroke-opacity=".14" stroke-linecap="round"/>')
    o.append(f'<path d="{d}" fill="none" stroke="{G}" stroke-width="1.4" stroke-opacity=".9" stroke-dasharray="10 7"/>')
    o.append(label(450, 470, "MARGIN CALL", size=12, fill=G))
    return "".join(o)


def art_two_paths():
    """Principle: same fall, two outcomes - the unlevered path recovers, the levered one hits the call line and ends."""
    o = [ln(80, 420, 830, 420, o=.35)]
    common = [(80, 120), (200, 140), (300, 210)]
    unlev = common + [(380, 300), (460, 330), (560, 280), (680, 190), (820, 110)]
    lev = common + [(360, 330)]
    o.append(path(unlev, w=2.4))
    o.append(path(lev, o=.55, w=1.6))
    o.append(ln(80, 330, 830, 330, o=.5, w=1, dash="3 8"))
    o.append(label(830, 316, "MARGIN CALL", anchor="end", size=12))
    o.append(ln(350, 320, 370, 340, o=1, w=2)); o.append(ln(370, 320, 350, 340, o=1, w=2))
    o.append(f'<circle cx="820" cy="110" r="6" fill="{G}"/>')
    o.append(label(360, 380, "BORROWED", size=12)); o.append(label(720, 240, "OWNED", size=12, fill=G))
    return "".join(o)


def art_clock():
    """Investor's move: whose clock are you on? A clock face with a second, faint dashed one."""
    cx, cy, r = 450, 240, 160
    o = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{G}" stroke-width="1.8"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r+22}" fill="none" stroke="{G}" stroke-opacity=".25" stroke-width="1" stroke-dasharray="2 8"/>']
    for k in range(60):
        a = k * math.pi / 30
        L = 20 if k % 5 == 0 else 8
        o.append(ln(cx + r * math.sin(a), cy - r * math.cos(a), cx + (r - L) * math.sin(a), cy - (r - L) * math.cos(a),
                    o=.7 if k % 5 == 0 else .3, w=1.2 if k % 5 == 0 else .8))
    o.append(ln(cx, cy, cx + 85 * math.sin(math.radians(300)), cy - 85 * math.cos(math.radians(300)), o=1, w=2.6))
    o.append(ln(cx, cy, cx + 125 * math.sin(math.radians(60)), cy - 125 * math.cos(math.radians(60)), o=1, w=1.6))
    o.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{G}"/>')
    o.append(label(450, 465, "WHO SETS YOUR DEADLINE?", size=12, fill=G))
    return "".join(o)


def art_hourglass():
    """Closing: an hourglass at rest - time on your side."""
    cx = 450
    o = [ln(cx - 130, 40, cx + 130, 40, o=.9, w=2), ln(cx - 130, 420, cx + 130, 420, o=.9, w=2)]
    o.append(f'<path d="M{cx-105},40 C{cx-105},170 {cx-12},200 {cx-12},230 C{cx-12},260 {cx-105},290 {cx-105},420" fill="none" stroke="{G}" stroke-width="1.6"/>')
    o.append(f'<path d="M{cx+105},40 C{cx+105},170 {cx+12},200 {cx+12},230 C{cx+12},260 {cx+105},290 {cx+105},420" fill="none" stroke="{G}" stroke-width="1.6"/>')
    o.append(f'<path d="M{cx-70},130 Q{cx},150 {cx+70},130 Q{cx+40},190 {cx},212 Q{cx-40},190 {cx-70},130 Z" fill="{G}" fill-opacity=".18" stroke="{G}" stroke-opacity=".5" stroke-width="1"/>')
    o.append(ln(cx, 232, cx, 360, o=.6, w=1, dash="2 6"))
    o.append(f'<path d="M{cx-92},418 Q{cx},350 {cx+92},418 Z" fill="{G}" fill-opacity=".22" stroke="{G}" stroke-opacity=".6" stroke-width="1"/>')
    for x in (cx - 160, cx + 160):
        o.append(ln(x, 30, x, 430, o=.35, w=1))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="This Week in Markets", art=art_cliff(),
         html='<div class="big" style="font-size:86px">Bitcoin is down 60%.<br><em>The drop didn’t<br>wipe people out.<br>The debt did.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_drawdown(),
         html='<div class="body">On Dec. 4, bitcoin broke below <em>$50,000</em> for the first time since 2024, roughly <em>60%</em> under its October 2025 record above $126,000.</div>'
              '<div class="small">Yahoo Finance · The Block · Motley Fool, Dec 4, 2026</div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_dominoes(),
         html='<div class="body">Over <em>$1 billion</em> in crypto positions were liquidated in 24 hours. Glassnode called Thursday bitcoin’s largest capitulation day ever.</div>'
              '<div class="body" style="margin-top:22px">Many sellers didn’t choose. <em>Their lenders did.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_ticker(),
         html='<div class="body">1929: Americans bought stocks with borrowed money. When prices fell, margin calls sold for them, <em>at the lows</em>.</div>'
              '<div class="body" style="margin-top:22px"><em>New asset. Same machine.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_two_paths(),
         html='<div class="body">A falling price is a loss you can wait out. Debt adds a <em>deadline</em>, set by someone else. Margin of safety starts with your own balance sheet.</div>'),
    dict(kind="quote", eyebrow="On Leverage", art="",
         html='<div class="big" style="font-size:68px"><span class="mk">“</span>When leverage works, it magnifies your gains. Your spouse thinks you’re clever, and your neighbors get envious. But leverage is addictive.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway Shareholder Letter, 2010</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_clock(),
         html='<div class="body">Before asking <em>“How much could I make?”</em> ask <em>“What could force me to sell?”</em> Remove that, and a crash is an inconvenience, not a verdict.</div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_hourglass(),
         html='<div class="big" style="font-size:64px">What’s the one thing that could force you to sell at the bottom?</div>'),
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
