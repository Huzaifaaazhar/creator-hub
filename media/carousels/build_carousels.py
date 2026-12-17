"""Two abstract-art Instagram carousels (1080x1350, 6 slides each), drawn as SVG/HTML and rendered with headless Chromium.

  A  ai_job_titles     "Cobalt Signal"   cobalt / ink / vermilion / lime / amber / pink
  B  ai_resume_numbers "Magenta Static"  plum / magenta / cream / tangerine / cyan

Usage (repo root):  python3 media/carousels/build_carousels.py [a|b]
HTML scratch  -> media/carousels/<slug>/work/
Final PNGs    -> media/upload_ready/carousels/<slug>/slide-01.png ...
Fonts (Big Shoulders, Bricolage Grotesque, Geist Mono; all OFL) live in media/carousels/fonts/.
"""
import random, subprocess, sys, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
W, H = 1080, 1350

CSS = """
@font-face{font-family:BS;src:url(../../fonts/BigShoulders-Bold-flat.ttf);font-weight:700}
@font-face{font-family:BG;src:url(../../fonts/BricolageGrotesque-Bold-flat.ttf);font-weight:700}
@font-face{font-family:GM;src:url(../../fonts/GeistMono-Bold.ttf);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden}
.s{position:relative;width:1080px;height:1350px;overflow:hidden}
svg.art{position:absolute;left:0;top:0}
.t{position:absolute;white-space:nowrap}
.bs{font-family:BS;font-weight:700;text-transform:uppercase;letter-spacing:-.005em}
.bg{font-family:BG;font-weight:700;letter-spacing:-.012em;line-height:1.12}
.gm{font-family:GM;font-weight:700;letter-spacing:.06em;text-transform:uppercase}
"""

GRAIN = ('<svg class="art" width="1080" height="1350" style="mix-blend-mode:overlay;opacity:.32;pointer-events:none">'
         '<filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="7"/>'
         '<feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1350" filter="url(#gr)"/></svg>')


def page(bg, body, art=""):
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>'
            f'<div class="s" style="background:{bg}"><svg class="art" width="1080" height="1350" viewBox="0 0 1080 1350">{art}</svg>'
            f'{body}{GRAIN}</div>'
            '<script>document.fonts.ready.then(()=>document.querySelectorAll(".t").forEach(e=>{const m=990-e.offsetLeft;if(e.scrollWidth>m){e.style.fontSize=(parseFloat(e.style.fontSize)*m/e.scrollWidth)+"px"}}));</script>')


def T(x, y, txt, cls, size, color, extra=""):
    """absolutely placed text; y is the top of the line box"""
    return f'<div class="t {cls}" style="left:{x}px;top:{y}px;font-size:{size}px;color:{color};{extra}">{txt}</div>'


def num(n, color, x=90, y=84):
    return T(x, y, f"{n:02d}/06", "gm", 32, color)


# ======================================================================================
# A  COBALT SIGNAL  (job titles)
# ======================================================================================
CO, IN, PA, VE, LI, AM, PK = "#2338FF", "#0C0C14", "#F3EFE6", "#FF4B1F", "#D4FF3F", "#FFB000", "#FF8FD8"
FIVE = [VE, LI, PA, AM, PK]            # one colour per title, per step. The colour follows the idea through the deck.


def a1():
    cx, cy, r = 540, 385, 300
    top = cy - r
    bh = 2 * r / 5
    defs, g = "", ""
    offs = [-110, 70, -40, 120, -80]
    for i in range(5):
        y0 = top + i * bh
        defs += f'<clipPath id="b{i}"><rect x="0" y="{y0:.1f}" width="1080" height="{bh:.1f}"/></clipPath>'
        g += (f'<g clip-path="url(#b{i})"><g transform="translate({offs[i]},0)">'
              f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{FIVE[i]}"/></g></g>')
        # a hairline from each band to the page edge, so the five readings feel like one signal
        ym = y0 + bh / 2
        side = -1 if offs[i] < 0 else 1
        x1 = cx + offs[i] + side * math_sqrt(r, ym - cy)
        g += f'<line x1="{x1:.1f}" y1="{ym:.1f}" x2="{1080 if side>0 else 0}" y2="{ym:.1f}" stroke="{FIVE[i]}" stroke-width="3"/>'
    # dot field + quarter arc in the corners
    rnd = random.Random(4)
    dots = "".join(f'<circle cx="{820+c*26}" cy="{90+rw*26}" r="{2+ (c+rw)%3}" fill="{LI}"/>' for c in range(9) for rw in range(4))
    arc = f'<path d="M0 {H} L0 {H-190} A190 190 0 0 1 190 {H} Z" fill="{VE}"/>'
    art = f"<defs>{defs}</defs>{dots}{g}"
    body = (T(90, 740, "AI JOBS  /  SEARCH GUIDE", "gm", 34, LI)
            + T(84, 790, "SAME JOB.", "bs", 236, PA, "line-height:.86")
            + T(84, 985, "5 TITLES.", "bs", 236, PA, "line-height:.86")
            + T(90, 1200, "Your CV isn't the problem.<br>The title you searched is.", "bg", 42, PA, "white-space:normal;line-height:1.14"))
    return page(CO, body, art)


def math_sqrt(r, dy):
    return (max(r * r - dy * dy, 0)) ** 0.5


def a2():
    rows = [("AI Automation<br>Engineer"), ("Workflow<br>Specialist"), ("Data Automation<br>Engineer"),
            ("AI Integration<br>Specialist"), ("Business Process<br>Automation Specialist")]
    art, body = "", ""
    y0, rh = 372, 176
    for i, t in enumerate(rows):
        y = y0 + i * rh
        c = FIVE[i]
        cx, cy = 150, y + 68
        # five distinct forms, one colour each
        if i == 0: art += f'<circle cx="{cx}" cy="{cy}" r="58" fill="{c}"/>'
        if i == 1: art += f'<path d="M{cx-58} {cy+58} L{cx-58} {cy-58} A116 116 0 0 1 {cx+58} {cy+58} Z" fill="{c}"/>'
        if i == 2: art += f'<rect x="{cx-58}" y="{cy-58}" width="116" height="116" fill="{c}"/>'
        if i == 3: art += f'<path d="M{cx-58} {cy+58} A58 58 0 0 1 {cx+58} {cy+58} Z" fill="{c}"/><path d="M{cx-58} {cy-58} h116 v14 h-116 Z" fill="{c}"/>'
        if i == 4: art += f'<path d="M{cx-58} {cy+58} L{cx} {cy-58} L{cx+58} {cy+58} Z" fill="{c}"/>'
        art += f'<line x1="90" y1="{y+rh-24}" x2="990" y2="{y+rh-24}" stroke="{PA}" stroke-opacity=".22" stroke-width="2"/>'
        body += T(250, y + 16, t, "bg", 50, PA, "line-height:1.08")
        body += T(930, y + 14, f"{i+1}", "bs", 96, c, "")
    body = (num(2, PA) + T(84, 138, "SEARCH ALL 5.", "bs", 170, PA, "line-height:.9")
            + T(90, 304, "Same work. Different name.", "gm", 33, LI) + body)
    return page(IN, body, art)


def a3():
    rnd = random.Random(11)
    cards, hit = 6, [1, 4, 6]               # rows that repeat across every post
    art = ""
    cw, gap, x0, y0, chh = 135, 18, 90, 560, 400
    for c in range(cards):
        x = x0 + c * (cw + gap)
        art += f'<rect x="{x}" y="{y0}" width="{cw}" height="{chh}" fill="{PA}"/>'
        for r in range(9):
            y = y0 + 28 + r * 40
            if r in hit:
                wdt = cw - 28 - rnd.choice([0, 6, 14, 22])
                art += f'<rect x="{x+14}" y="{y}" width="{wdt}" height="24" fill="{LI}" stroke="{IN}" stroke-width="3"/>'
            else:
                wdt = rnd.choice([40, 62, 80, 96, 110])
                art += f'<rect x="{x+14}" y="{y+6}" width="{wdt}" height="12" fill="{IN}" fill-opacity=".38"/>'
    # a line that ties the repeats together
    for r in hit:
        y = y0 + 28 + r * 40 + 12
        art += f'<line x1="0" y1="{y}" x2="{x0}" y2="{y}" stroke="{LI}" stroke-width="3"/><line x1="{x0+cards*(cw+gap)-gap}" y1="{y}" x2="1080" y2="{y}" stroke="{LI}" stroke-width="3"/>'
    body = (num(3, IN) + T(84, 130, "SPOT THE", "bs", 200, IN, "line-height:.86") + T(84, 306, "REPEATS.", "bs", 200, PA, "line-height:.86")
            + T(90, 1010, "Read the posts. Write down what", "bg", 42, IN) + T(90, 1062, "keeps showing up. That's what", "bg", 42, IN)
            + T(90, 1114, "they're actually hiring for.", "bg", 42, IN)
            + T(90, 1204, "Jo baar baar aaye, wohi asli demand.", "gm", 33, PA))
    return page(VE, body, art)


def a4():
    cols = [VE, PK, CO, IN, AM]
    hs = [130, 220, 310, 400, 490]
    art = ""
    bw, x0, base = 180, 90, 1010
    for i, (c, h) in enumerate(zip(cols, hs)):
        x = x0 + i * bw
        art += f'<rect x="{x}" y="{base-h}" width="{bw}" height="{h}" fill="{c}"/>'
        art += f'<circle cx="{x+bw/2}" cy="{base-h+46}" r="{18}" fill="{PA}"/>' if i % 2 == 0 else f'<rect x="{x+bw/2-18}" y="{base-h+28}" width="36" height="36" fill="{PA}"/>'
    # misregistered ghost of the tallest block: a print slip
    art += f'<rect x="{x0+4*bw+12}" y="{base-490-12}" width="{bw}" height="490" fill="none" stroke="{IN}" stroke-width="3"/>'
    art += f'<line x1="60" y1="{base}" x2="1020" y2="{base}" stroke="{IN}" stroke-width="6"/>'
    body = (num(4, IN) + T(84, 130, "BUILD THE", "bs", 200, IN, "line-height:.86") + T(84, 306, "PROOF.", "bs", 200, CO, "line-height:.86")
            + T(90, 1060, "One small project per repeated skill.", "bg", 42, IN) + T(90, 1112, "Something you can show,", "bg", 42, IN)
            + T(90, 1164, "not just list.", "bg", 42, IN) + T(90, 1244, "Skill ka saboot banao.", "gm", 33, CO))
    return page(PA, body, art)


def a5():
    art = ""
    # CV (cobalt) and job post (vermilion) overprint on lime: where they overlap, the colour turns dark
    art += f'<rect x="90" y="560" width="520" height="440" fill="{CO}"/>'
    art += f'<rect x="400" y="600" width="590" height="400" fill="{VE}"/>'
    art += f'<rect x="400" y="600" width="210" height="400" fill="{IN}"/>'
    rnd = random.Random(5)
    for r in range(9):
        y = 600 + r * 42
        art += f'<rect x="124" y="{y}" width="{rnd.choice([150,190,230,270])}" height="14" fill="{PA}"/>'
        art += f'<rect x="436" y="{y+36}" width="{rnd.choice([170,220,270,320])}" height="14" fill="{PA}" fill-opacity=".9"/>' if r < 8 else ""
    # the match: identical words, same colour in both
    for y in (642, 726):
        art += f'<rect x="124" y="{y}" width="150" height="14" fill="{LI}"/><rect x="436" y="{y+36}" width="150" height="14" fill="{LI}"/>'
    body = (num(5, IN) + T(84, 130, "SPEAK THEIR", "bs", 200, IN, "line-height:.86") + T(84, 306, "LANGUAGE.", "bs", 200, CO, "line-height:.86")
            + T(90, 1060, "Use their words for your skills and", "bg", 42, IN) + T(90, 1112, "projects. Match the post, then apply.", "bg", 42, IN)
            + T(90, 1204, "Unki zubaan mein likho.", "gm", 33, CO))
    return page(LI, body, art)


def a6():
    steps = ["Search all 5 titles", "Read the posts", "Note repeated skills", "Build projects", "Update your CV"]
    art, body = "", ""
    y0, rh = 330, 145
    for i, s in enumerate(steps):
        y = y0 + i * rh
        body += T(84, y - 16, f"{i+1}", "bs", 150, FIVE[i], "line-height:1")
        body += T(230, y + 22, s, "bg", 56, PA)
        art += f'<line x1="90" y1="{y+rh-20}" x2="990" y2="{y+rh-20}" stroke="{PA}" stroke-opacity=".2" stroke-width="2"/>'
    # echo of the cover: five bands of one circle, small
    cx, cy, r = 905, 150, 70
    for i in range(5):
        art += (f'<clipPath id="m{i}"><rect x="0" y="{cy-r+i*r*2/5}" width="1080" height="{r*2/5}"/></clipPath>'
                f'<g clip-path="url(#m{i})"><circle cx="{cx+[-14,8,-6,14,-10][i]}" cy="{cy}" r="{r}" fill="{FIVE[i]}"/></g>')
    # arrow pointing at the save
    art += f'<path d="M90 1160 H400 M340 1120 L400 1160 L340 1200" fill="none" stroke="{LI}" stroke-width="10" stroke-linecap="square"/>'
    body = (num(6, PA) + T(84, 130, "THE PLAN.", "bs", 140, PA, "line-height:.9")
            + body + T(450, 1085, "SAVE THIS.", "bs", 128, LI, "line-height:1"))
    return page(IN, body, art)


# ======================================================================================
# B  MAGENTA STATIC  (resume numbers)
# ======================================================================================
PL, MG, CR, TG, CY = "#1B0733", "#FF2D87", "#F6EEDF", "#FF8A1F", "#22E5D3"


def b1():
    cx, cy, r = 540, 385, 290
    n = 9
    sh = 2 * r / n
    rnd = random.Random(21)
    defs, g = "", ""
    base = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{MG}"/>'
            f'<text x="{cx}" y="{cy+128}" text-anchor="middle" font-family="BS" font-weight="700" font-size="380" fill="{CR}">95%</text>')
    cyan = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{CY}"/>')
    for i in range(n):
        y0 = cy - r + i * sh
        defs += f'<clipPath id="g{i}"><rect x="0" y="{y0:.1f}" width="1080" height="{sh+0.6:.1f}"/></clipPath>'
        dx = [26, -18, 0, 14, -20, 0, 24, -20, 14][i]
        g += f'<g clip-path="url(#g{i})"><g transform="translate({dx+14},0)" opacity=".95">{cyan}</g><g transform="translate({dx},0)">{base}</g></g>'
    art = f"<defs>{defs}</defs>{g}"
    body = (T(90, 740, "AI RESUME  /  REALITY CHECK", "gm", 34, CY)
            + T(84, 800, "FAKE NUMBERS.", "bs", 150, CR, "line-height:.9")
            + T(84, 950, "REAL REJECTION.", "bs", 150, TG, "line-height:.9")
            + T(90, 1150, "How to write an AI resume that", "bg", 42, CR) + T(90, 1202, "recruiters actually believe.", "bg", 42, CR))
    return page(PL, body, art)


def b2():
    art = ""
    cols = [CR, CR, PL, PL]
    hs = [120, 220, 400, 760]
    bw, x0, base = 200, 90, 930
    for i, h in enumerate(hs):
        x = x0 + i * (bw + 25)
        art += f'<rect x="{x}" y="{base-h}" width="{bw}" height="{h}" fill="{PL if i>=2 else CR}"/>'
        art += f'<text x="{x+bw/2}" y="{base+52}" text-anchor="middle" font-family="GM" font-weight="700" font-size="32" fill="{PL}">M{i+1}</text>'
    art += f'<line x1="60" y1="{base}" x2="1020" y2="{base}" stroke="{PL}" stroke-width="6"/>'
    art += f'<path d="M{x0+3*(bw+25)-10} 560 l{bw+20} -30 v30 l-{bw+20} 30 Z" fill="{MG}"/>'
    # clip the tall bar against the page top of the art zone with a sliced cap
    body = (num(2, PL) + T(84, 130, "IN JUST", "bs", 190, PL, "line-height:.86") + T(84, 300, "4 MONTHS?", "bs", 190, CR, "line-height:.86")
            + T(90, 1040, "Too good to be true.", "bg", 46, PL) + T(90, 1096, "Recruiters won't buy it.", "bg", 46, PL)
            + T(90, 1190, "Itni jaldi? Recruiter nahi maanega.", "gm", 33, CR))
    # bars would collide with the headline: crop to y>=470
    art = f'<defs><clipPath id="z"><rect x="0" y="470" width="1080" height="600"/></clipPath></defs><g clip-path="url(#z)">{art}</g>'
    return page(MG, body, art)


def b3():
    rnd = random.Random(3)
    art, rows, cols = "", 8, 12
    cell = 78
    for rw in range(rows):
        for c in range(cols):
            x = 90 + c * 76 + 38
            y = 520 + rw * 56 + 28
            rad = max(1.5, 30 * (1 - c / (cols - 1)) ** 1.5 * (0.75 + 0.25 * rnd.random()) + (2 if rw % 2 else 0))
            art += f'<circle cx="{x+9}" cy="{y+7}" r="{rad:.1f}" fill="{CY}"/><circle cx="{x}" cy="{y}" r="{rad:.1f}" fill="{MG}"/>'
    body = (num(3, PL) + T(84, 130, "THE 95%", "bs", 200, PL, "line-height:.86") + T(84, 306, "TRAP.", "bs", 200, MG, "line-height:.86")
            + T(90, 1010, "A number you can't explain gets you", "bg", 42, PL) + T(90, 1062, "caught. They'll ask how you measured it.", "bg", 42, PL)
            + T(90, 1180, "Fake number interview mein phasa deta hai.", "gm", 32, MG))
    return page(CR, body, art)


def b4():
    r = 195
    C = {"X": (400, 690), "Y": (680, 690), "Z": (540, 925)}
    defs = "".join(f'<clipPath id="c{k}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath>' for k, (x, y) in C.items())
    art = f"<defs>{defs}</defs>"
    for k, col in (("X", MG), ("Y", CY), ("Z", CR)):
        x, y = C[k]; art += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/>'
    for a_, b_ in (("X", "Y"), ("X", "Z"), ("Y", "Z")):
        art += f'<g clip-path="url(#c{a_})"><g clip-path="url(#c{b_})"><circle cx="{C[a_][0]}" cy="{C[a_][1]}" r="{r}" fill="{PL}"/></g></g>'
    art += f'<g clip-path="url(#cX)"><g clip-path="url(#cY)"><g clip-path="url(#cZ)"><rect width="1080" height="1350" fill="{TG}"/></g></g></g>'
    for (x, y, ch) in ((330, 620, "X"), (750, 620, "Y"), (540, 1040, "Z")):
        art += f'<text x="{x}" y="{y+52}" text-anchor="middle" font-family="BS" font-weight="700" font-size="170" fill="{PL}">{ch}</text>'
    body = (num(4, PL) + T(84, 130, "XYZ IS", "bs", 190, PL, "line-height:.86") + T(84, 300, "NOT MAGIC.", "bs", 190, CR, "line-height:.86")
            + T(90, 1180, "The format only works when X, Y", "bg", 42, PL) + T(90, 1232, "and Z are all real.", "bg", 42, PL))
    return page(TG, body, art)


def b5():
    art, body = "", ""
    items = [("Real production", "numbers, not demo ones."), ("Name the technique,", "like RAG. Not just a %."), ("Short and sharp.", "One line per project.")]
    y0, rh = 540, 250
    for i, (a, b) in enumerate(items):
        y = y0 + i * rh
        gx, gy = 90, y - 18
        if i == 0:   # measured: ordered bars
            for k in range(5):
                art += f'<rect x="{gx+k*28}" y="{gy+130-(k+1)*22}" width="20" height="{(k+1)*22}" fill="{CY}"/>'
        if i == 1:   # a ring set
            for k in range(3):
                art += f'<circle cx="{gx+65}" cy="{gy+65}" r="{62-k*20}" fill="none" stroke="{CY}" stroke-width="9"/>'
        if i == 2:   # one short line
            art += f'<rect x="{gx}" y="{gy+54}" width="130" height="22" fill="{CY}"/>'
        body += T(280, y + 6, a, "bg", 52, CR) + T(280, y + 66, b, "bg", 44, CR, "color:%s" % CR + ";opacity:.78")
        art += f'<line x1="90" y1="{y+rh-48}" x2="990" y2="{y+rh-48}" stroke="{CR}" stroke-opacity=".2" stroke-width="2"/>'
    body = num(5, CR) + T(84, 130, "USE THIS", "bs", 190, CR, "line-height:.86") + T(84, 300, "INSTEAD.", "bs", 190, CY, "line-height:.86") + body
    return page(PL, body, art)


def b6():
    art = (f'<rect x="0" y="0" width="540" height="1000" fill="{MG}"/><rect x="540" y="0" width="540" height="1000" fill="{CY}"/>'
           f'<rect x="0" y="1000" width="1080" height="350" fill="{PL}"/>')
    # sliced edge between the two halves: the same glitch as the cover
    rnd = random.Random(8)
    for i in range(14):
        y = i * 71.4
        art += f'<rect x="{540 - rnd.choice([0, 16, 34, 52])}" y="{y:.1f}" width="{rnd.choice([0,0,18,36])+1}" height="{71.4:.1f}" fill="{PL}" fill-opacity="0"/>'
    left = ["Big claims like<br>\"4 months\"", "Fake 95% metrics", "XYZ as a trick"]
    right = ["Real production<br>numbers", "Name the technique", "Short and sharp"]
    body = num(6, PL, 90, 84)
    body += T(80, 160, "DON'T", "bs", 190, PL, "line-height:.86") + T(584, 160, "DO", "bs", 190, PL, "line-height:.86")
    for i, (l, r_) in enumerate(zip(left, right)):
        y = 380 + i * 200
        body += T(80, y, l, "bg", 44, PL, "white-space:normal;width:420px;line-height:1.1")
        body += T(584, y, r_, "bg", 44, PL, "white-space:normal;width:420px;line-height:1.1")
    art += f'<path d="M90 1175 H430 M370 1135 L430 1175 L370 1215" fill="none" stroke="{TG}" stroke-width="10" stroke-linecap="square"/>'
    body += T(480, 1060, "SAVE", "bs", 120, CR, "line-height:1") + T(480, 1170, "THIS.", "bs", 120, TG, "line-height:1")
    return page(MG, body, art)


JOBS = {
    "ai_job_titles": [a1, a2, a3, a4, a5, a6],
    "ai_resume_numbers": [b1, b2, b3, b4, b5, b6],
}

RENDER_JS = r"""
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(process.argv[1]);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
for(const j of jobs){await p.goto('file://'+j.html);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(250);
await p.screenshot({path:j.png});}
await b.close();})();
"""


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    todo = []
    for slug, fns in JOBS.items():
        if only and not slug.startswith({"a": "ai_job", "b": "ai_resume"}.get(only, only)):
            continue
        work = HERE / slug / "work"
        out = ROOT / "media/upload_ready/carousels" / slug
        work.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
        for i, fn in enumerate(fns, 1):
            h = work / f"s{i}.html"
            h.write_text(fn(), encoding="utf-8")
            todo.append(dict(html=str(h), png=str(out / f"slide-{i:02d}.png")))
    r = subprocess.run(["node", "-e", RENDER_JS, json.dumps(todo)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    print("rendered", len(todo))


if __name__ == "__main__":
    main()
