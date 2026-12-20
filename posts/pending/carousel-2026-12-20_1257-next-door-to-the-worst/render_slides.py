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


def art_door():
    """Hook: a revolving door seen from above; out on Tuesday, in on Friday."""
    cx, cy, r = 450, 235, 150
    o = [arc(cx, cy, r, -50, 50, o=1, w=5, head=False), arc(cx, cy, r, 130, 230, o=1, w=5, head=False)]
    for a in (25, 115, 205, 295):
        t = math.radians(a)
        o.append(ln(cx, cy, cx + 140 * math.cos(t), cy + 140 * math.sin(t), o=.95, w=3))
    o.append(circ(cx, cy, 11, o=1, w=2, fill=.7) + circ(cx, cy, r, o=.25, dash="2 7"))
    o.append(arc(cx, cy, 88, 35, 103, o=.7, w=1.8) + arc(cx, cy, 88, 215, 283, o=.7, w=1.8))
    o.append(ln(40, cy, 292, cy, o=.35) + ln(608, cy, 860, cy, o=.35))
    o.append(big(160, cy - 26, "Out", 54, style="italic") + label(160, cy + 38, "TUESDAY", size=18, ls=5, fill=G))
    o.append(big(740, cy - 26, "In", 54, style="italic") + label(740, cy + 38, "FRIDAY", size=18, ls=5, fill=G))
    return "".join(o)


def art_week():
    """What's happening: S&P 500 closes, Dec 11 to 18."""
    d = [("FRI 11", 7066.17), ("MON 14", 6984.58), ("TUE 15", 6893.46), ("WED 16", 6974), ("THU 17", 7196.60), ("FRI 18", 7301.33)]
    f = lambda v: 360 - (v - 6893.46) / (7301.33 - 6893.46) * 260
    pts = [(120 + i * 132, f(v)) for i, (_, v) in enumerate(d)]
    o = [ln(80, 400, 820, 400, o=.5), path(pts[:3], o=.6, w=2.4, dash="3 7"), path(pts[2:], o=1, w=4)]
    for (x, y), (t, _) in zip(pts, d):
        o.append(circ(x, y, 7, o=1, w=2, fill=.6) + label(x, 432, t, size=15, ls=2))
    o.append(big(pts[2][0] + 26, pts[2][1] + 16, "6,893", 32, anchor="start") + big(pts[5][0], pts[5][1] - 26, "7,301", 38))
    o.append(label(450, 474, "S&amp;P 500 DAILY CLOSE, DECEMBER 2026", size=14, ls=3))
    return "".join(o)


def art_flows():
    """Crowd: two weeks of withdrawals, hanging below the line."""
    z, s = 90, 13.5
    o = [ln(130, z, 770, z, o=.9, w=2), label(450, 56, "NET FLOWS, US EQUITY FUNDS", size=15, ls=3)]
    for x, v, t, q in ((210, 20.37, "−$20.4B", "WEEK TO DEC 9"), (540, 8.1, "−$8.1B", "WEEK TO DEC 16")):
        h = v * s
        o.append(rect(x, z, 150, round(h, 1), o=1, sw=2, fill=.16) + arrow_down(x + 75, z + h / 2, min(h / 2 - 22, 60), o=.8, w=2))
        o.append(big(x + 75, round(z + h + 48, 1), t, 42) + label(x + 75, round(z + h + 80, 1), q, size=16, ls=2.5, fill=G))
    return "".join(o)


def art_2008():
    """History: three closes: before the surge, after it, and the eventual low."""
    f = lambda v: 360 - (v - 676.53) / (1003.35 - 676.53) * 270
    a, b, c = (170, f(899.22)), (270, f(1003.35)), (730, f(676.53))
    o = [ln(90, 410, 810, 410, o=.5), path([a, b], o=1, w=4.5), path([b, c], o=.7, w=2.4, dash="3 8")]
    for x, y in (a, b, c):
        o.append(circ(x, y, 8, o=1, w=2, fill=.6))
    o.append(big(300, b[1] + 2, "+11.6% in a day", 36, anchor="start", style="italic") + big(540, 206, "−33% to the low", 36, anchor="start", style="italic"))
    o.append(label(270, 442, "OCT 13, 2008", size=16, ls=2.5, fill=G) + label(730, 442, "MAR 9, 2009", size=16, ls=2.5, fill=G))
    o.append(label(450, 478, "S&amp;P 500 CLOSES", size=13, ls=3))
    return "".join(o)


def house(x, w, sunny):
    top, base = 190, 390
    o = [f'<path d="M{x},{base} L{x},{top} L{x+w/2},{top-100} L{x+w},{top} L{x+w},{base} Z" fill="{G}" fill-opacity="{.2 if sunny else .03}" stroke="{G}" stroke-width="2.6" stroke-linejoin="round"/>']
    for wx in (x + 36, x + w - 86):
        o.append(rect(wx, 218, 50, 56, o=.95, sw=1.8, fill=.6 if sunny else 0))
        o.append(ln(wx + 25, 218, wx + 25, 274, o=.6) + ln(wx, 246, wx + 50, 246, o=.6))
        if not sunny:
            o.append(ln(wx - 8, 212, wx + 58, 280, o=.9, w=2.4))
    o.append(rect(x + w / 2 - 25, 306, 50, 84, o=.95, sw=1.8, fill=.08) + circ(x + w / 2 + 14, 350, 2.5, o=1, fill=1))
    return "".join(o)


def art_houses():
    """Principle: the best and the worst days share a wall."""
    o = [ln(90, 390, 810, 390, o=.8, w=2), house(230, 220, False), house(450, 220, True)]
    o.append(big(340, 60, "Worst", 40, style="italic") + big(560, 60, "Best", 40, style="italic"))
    o.append(label(450, 440, "J.P. MORGAN, S&amp;P 500 TOTAL RETURN, 20 YEARS TO MARCH 2025", size=14, ls=2))
    return "".join(o)


def art_card():
    """Investor's move: a handwritten-style rule card, sealed on a calm day."""
    o = [rrect(250, 40, 400, 390, 8, o=1, sw=2.4, fill=.06), rrect(262, 52, 376, 366, 5, o=.35, sw=1)]
    o.append(label(450, 102, "WRITTEN ON A CALM DAY", size=16, ls=3, fill=G) + ln(300, 124, 600, 124, o=.4))
    for i, t in enumerate(("What I own", "Why I own it", "What would change it")):
        y = 184 + i * 72
        o.append(big(300, y, t, 28, anchor="start", style="italic", ls=0) + ln(300, y + 20, 600, y + 20, o=.35, dash="2 6"))
    o.append(circ(650, 420, 40, o=1, w=2.4, fill=.0).replace('fill-opacity="0.0"', 'fill-opacity="1"').replace(f'fill="{G}"', 'fill="#1c1a17"', 1) + circ(650, 420, 30, o=.6, dash="2 5"))
    o.append(path([(636, 421), (646, 432), (666, 408)], o=1, w=3))
    return "".join(o)


def art_pendulum():
    """Closing: a pendulum between two fears."""
    px, py, L = 450, 40, 300
    o = [ln(350, py, 550, py, o=.9, w=2.6), circ(px, py, 7, o=1, fill=.8)]
    for a, op in ((-42, .95), (-21, .22), (0, .22), (21, .22), (42, .95)):
        t = math.radians(a)
        x, y = px + L * math.sin(t), py + L * math.cos(t)
        o.append(ln(px, py, x, y, o=op, w=2) + circ(x, y, 26, o=op, w=2.2, fill=.35 if op > .5 else .03))
    o.append(arc(px, py, L + 46, 128, 52, o=.45, w=1.6, head=False))
    o.append(big(150, 276, "Fear", 40, style="italic") + big(796, 256, "Fear of", 40, style="italic") + big(796, 300, "missing out", 40, style="italic"))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_door(),
         html='<div class="big">On Tuesday you wanted out. <em>By Friday you wanted back&nbsp;in.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_week(),
         html='<div class="body">On Tuesday, the Dow and Nasdaq erased their 2026 gains. By Friday’s close, the S&amp;P&nbsp;500 had jumped 5.9%: <em>its best three days since April 2025.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Did", art=art_flows(),
         html='<div class="body">In the two weeks to December&nbsp;16, investors pulled a net $28&nbsp;billion from US equity funds. <em>December&nbsp;16 was day one of the rally.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_2008(),
         html='<div class="body">On October 13, 2008, the S&amp;P&nbsp;500 had its best day since 1933. <em>Then it fell another 33% before the March 2009 low.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_houses(),
         html='<div class="body">Over 20 years, seven of the 10 best market days came within 15 days of the 10 worst. <em>Dodge one, and you risk missing the other.</em></div>'),
    dict(kind="quote", eyebrow="On Patience", art="",
         html='<div class="big" style="font-size:104px;line-height:1.14"><span class="mk">“</span>Time is your friend, impulse is your enemy.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">JOHN C. BOGLE</div><div class="src">The Clash of the Cultures, 2012</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_card(),
         html='<div class="body">Write your rules on a calm day: what you own, why, and what would change your mind. <em>On a wild day, read them. Don’t rewrite them.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_pendulum(),
         html='<div class="big" style="font-size:70px">Which hit you harder this week: <em>the fear, or the fear of missing&nbsp;out?</em></div>'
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
