"""Carousel I: "AI makes things up: 5 ways to catch it" (slug ai_hallucinations).

Look: risograph zine. Cool newsprint-grey paper with grain, fluorescent pink + riso blue + black ink, halftone dot
blobs, misregistered (offset, multiplied) headline in Erica One, torn paper scraps held with pink tape, typewriter-mono
labels, glossy 3D objects (magnifier, paper stack, giant extruded quote mark, question mark, "OK").
Different from A/B (navy/plum glossy), C (cream voxel), D (yellow poster), E (lilac tiles), F (black + orange blocks),
G (white split compare), H (teal serif film strip). Rules: no date, no issue number, handle on every slide, real logos only.

Reuses the 3D page + renderer from build_carousel_e.py (cube, sphere, cable, logo, text kinds, any hex colour).
Setup: cd media/carousels && npm i three opentype.js simple-icons @lobehub/icons-static-svg
       fonts in media/carousels/fonts: EricaOne-Regular, WorkSans-Regular/Bold, RedHatMono-Bold, Gloock-flat
Usage (repo root): NODE_PATH=$(npm root -g) python3 media/carousels/build_carousel_i.py [--no3d]
Output: media/upload_ready/carousels/ai_hallucinations/slide-01.png ...
"""
import json, math, random, subprocess, sys, threading, http.server, socketserver, functools
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_carousel_e as E

HERE, ROOT = E.HERE, E.ROOT
SLUG = "ai_hallucinations"
HANDLE = "@chainofthoughts.ai"
TOTAL = 6
PORT = 8772
PINK, BLUE, INK, PAPER, SCRAP = "#FF4DA6", "#3255A4", "#16162A", "#D9DAD4", "#FBFAF6"
SI = ["claude", "googlegemini"]
E.SI = SI
LOGOS = {}


# ------------------------------------------------------------------------------------------------ 3D
RIM = [{"c": "#ffffff", "d": [6, 3, -5], "i": 4}, {"c": "#ffb3d9", "d": [-6, -2, -5], "i": 3}]
TILT = [0.14, -0.3, 0.05]


def cube(x, y, m, w, h, d, rot=None, z=0):
    return dict(kind="cube", m=m, w=w, h=h, d=d, rad=min(w, h) * .2, p=[x, y, z], rot=rot or TILT)


def ball(x, y, r, m, z=0):
    return dict(kind="sphere", m=m, r=r, p=[x, y, z])


def cab(a, b, m, r=.12):
    return dict(kind="cable", a=a + [0], b=b + [0], r=r, m=m)


def lg(slug, x, y, s=1.0, rot=None):
    l = LOGOS[slug]
    return dict(kind="logo", p=[x, y, .3], s=s, rot=rot or TILT, tile="white", d=l["d"], hex=l["hex"])


def txt(t, x, y, m, size, rot=None, depth=.9):
    return dict(kind="text", text=t, m=m, size=size, depth=depth, bevel=.14, p=[x, y, 0], rot=rot or TILT)


def assets():
    A = {}
    A["i_logos"] = dict(w=700, h=300, cam=[0, 0, 15.5], rim=RIM, items=[
        lg("claude", -4.6, 0, 1.5, [0.1, -0.3, 0.12]), lg("openai", 0, 0.2, 1.5, [0.12, 0.05, -0.06]), lg("googlegemini", 4.6, 0, 1.5, [0.1, 0.3, 0.1]),
        ball(-2.3, 2.1, .5, PINK), ball(2.3, -2.0, .42, BLUE)])
    ring = [(2.05 * math.cos(math.radians(k * 15)), 2.05 * math.sin(math.radians(k * 15))) for k in range(24)]
    A["i_glass"] = dict(w=380, h=380, cam=[0, 0, 16], rim=RIM, items=
        [ball(x - .6, y + .6, .3, BLUE) for x, y in ring] + [cab([.9, -.9], [3.5, -3.5], PINK, .34)])
    A["i_pages"] = dict(w=380, h=380, cam=[0, 0, 15], rim=RIM, items=[
        cube(0, -2.0, BLUE, 5.0, .55, 3.6, [0.35, -0.5, 0.0]), cube(0, -.6, "#FFFFFF", 5.0, .55, 3.6, [0.35, -0.2, 0.0]),
        cube(0, .8, PINK, 5.0, .55, 3.6, [0.35, 0.1, 0.0]), cube(0, 2.2, "#FFFFFF", 5.0, .55, 3.6, [0.35, 0.4, 0.0])])
    A["i_quote"] = dict(w=380, h=380, cam=[0, 0, 15], rim=RIM, items=[txt("“", 0, -2.0, PINK, 13, [0.1, -0.25, 0.04])])
    A["i_q"] = dict(w=380, h=380, cam=[0, 0, 15], rim=RIM, items=[txt("?", 0, 0, BLUE, 8, [0.1, -0.3, 0.04]), ball(2.8, -3.0, .5, PINK)])
    A["i_ok"] = dict(w=380, h=380, cam=[0, 0, 15], rim=RIM, items=[txt("OK", 0, 0, PINK, 5.2, [0.1, -0.3, 0.04]), ball(-3.0, 3.0, .45, BLUE)])
    return A


def render_assets():
    (HERE / "3d").mkdir(exist_ok=True); (HERE / "assets").mkdir(exist_ok=True)
    (HERE / "3d/tiles.html").write_text(E.GL_HTML); (HERE / "3d/tiles.js").write_text(E.GL_JS)
    jobs = [dict(out=str(HERE / "assets" / f"{n}.png"), spec=s) for n, s in assets().items()]

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k): pass
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=str(HERE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    r = subprocess.run(["node", "-e", E.R3D_JS, json.dumps(jobs), str(PORT)], capture_output=True, text=True)
    srv.shutdown()
    if r.returncode or "PAGEERR" in r.stdout:
        sys.exit(r.stdout[-1500:] + r.stderr[-1500:])


# ------------------------------------------------------------------------------------------------ chrome
CSS = """
@font-face{font-family:EO;src:url(../../fonts/EricaOne-Regular.ttf)}
@font-face{font-family:WS;src:url(../../fonts/WorkSans-Regular.ttf);font-weight:400}
@font-face{font-family:WSB;src:url(../../fonts/WorkSans-Bold.ttf);font-weight:700}
@font-face{font-family:RM;src:url(../../fonts/RedHatMono-Bold.ttf);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#D9DAD4}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;background:#D9DAD4;color:#16162A;font-family:WS}
.a{position:absolute}
.mono{font-family:RM;font-weight:700;font-size:22px;letter-spacing:.14em;text-transform:uppercase}
.hd{position:absolute;left:52px;width:976px}
.l{font-family:EO;text-transform:uppercase;line-height:.98;white-space:nowrap;letter-spacing:-.005em}
.l.k{color:#16162A;text-shadow:6px 5px 0 #FF4DA6}
.l.p{color:#FF4DA6;text-shadow:6px 5px 0 #3255A4}
.sub{position:absolute;left:54px;width:930px;font-family:WS;font-size:37px;line-height:1.25;color:#16162A;letter-spacing:-.01em}
.sub b{font-family:WSB;font-weight:700;background:linear-gradient(transparent 58%,#FF4DA6 58% 92%,transparent 92%);padding:0 3px}
.scrap{position:absolute;filter:drop-shadow(0 12px 12px rgba(22,22,42,.28))}
.scrap>div{background:#FBFAF6;width:100%;height:100%;position:relative;overflow:hidden}
.tape{position:absolute;width:150px;height:46px;background:rgba(255,77,166,.72);mix-blend-mode:multiply;z-index:4}
.take{position:absolute;left:54px;width:960px;font-family:WSB;font-weight:700;font-size:42px;line-height:1.1;letter-spacing:-.02em;color:#16162A}
.bub{border-radius:26px;padding:16px 22px;font-family:WS;font-size:33px;line-height:1.2;letter-spacing:-.01em}
.ai{background:#E7EAF6;color:#16162A;border-bottom-left-radius:6px}
.me{background:#16162A;color:#fff;border-bottom-right-radius:6px;margin-left:auto}
.tag{font-family:RM;font-weight:700;font-size:21px;letter-spacing:.12em;text-transform:uppercase;color:#3255A4}
.stamp{position:absolute;font-family:EO;color:#FF4DA6;border:5px solid #FF4DA6;padding:2px 14px;font-size:48px;text-transform:uppercase;transform:rotate(-9deg);mix-blend-mode:multiply;background:rgba(255,255,255,.35)}
.mnk{font-family:RM;font-weight:700;font-size:29px;line-height:1.45;color:#16162A}
.swipe{position:absolute;left:52px;right:52px;top:1196px;display:flex;justify-content:space-between;align-items:center}
.foot{position:absolute;left:52px;right:52px;top:1282px;display:flex;justify-content:space-between;color:#4b4b63}
.save{display:flex;align-items:center;gap:14px;height:68px;padding:0 34px;background:#FF4DA6;color:#16162A;font-family:EO;font-size:30px;letter-spacing:.06em;text-transform:uppercase;transform:rotate(-2deg);box-shadow:6px 6px 0 #3255A4}
img.p3{position:absolute;filter:drop-shadow(0 20px 16px rgba(22,22,42,.30))}
"""

FIT_JS = """
document.fonts.ready.then(()=>{const els=[...document.querySelectorAll('[data-fit]')];let fs=999;
 els.forEach(e=>{e.style.fontSize='100px';const r=document.createRange();r.selectNodeContents(e);fs=Math.min(fs,+e.dataset.cap,100*(+e.dataset.fit)/r.getBoundingClientRect().width)});
 els.forEach(e=>e.style.fontSize=fs+'px');});
"""

GRAIN = ('<svg width="100%" height="100%"><filter id="gg"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="3" seed="11"/>'
         '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0"/></filter><rect width="100%" height="100%" filter="url(#gg)"/></svg>')


def halftone(x, y, w, h, color, mask, size=16, dot=2.7, op=1):
    return (f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;opacity:{op};mix-blend-mode:multiply;'
            f'background:radial-gradient({color} {dot}px,transparent {dot + .7}px) 0 0/{size}px {size}px;'
            f'-webkit-mask-image:{mask};mask-image:{mask}"></div>')


BG = (halftone(-80, -80, 700, 620, PINK, "radial-gradient(circle at 20% 20%,#000,transparent 68%)", 16, 3.3, .7)
      + halftone(500, 760, 680, 640, BLUE, "radial-gradient(circle at 100% 70%,#000,transparent 55%)", 16, 3.0, .5)
      + f'<div class="a" style="inset:0;mix-blend-mode:multiply;opacity:.20;pointer-events:none">{GRAIN}</div>')
ARROW = f'<svg width="150" height="34" viewBox="0 0 150 34" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17H145M124 3L145 17L124 31"/></svg>'
BOOK = '<svg width="26" height="32" viewBox="0 0 34 40" fill="currentColor"><path d="M5 2H29V38L17 28L5 38Z"/></svg>'


def logo(slug, s=44):
    l = LOGOS[slug]
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" style="flex:none"><path fill="{l["hex"]}" fill-rule="evenodd" d="{l["d"]}"/></svg>'


def torn(w, h, seed):
    r = random.Random(seed)
    pts = []
    n = max(6, int(w / 26))
    for i in range(n + 1): pts.append((w * i / n, r.uniform(0, 9)))
    m = max(4, int(h / 30))
    for i in range(1, m + 1): pts.append((w - r.uniform(0, 7), h * i / m))
    for i in range(n - 1, -1, -1): pts.append((w * i / n, h - r.uniform(0, 9)))
    for i in range(m - 1, 0, -1): pts.append((r.uniform(0, 7), h * i / m))
    return "polygon(" + ",".join(f"{x:.1f}px {y:.1f}px" for x, y in pts) + ")"


def scrap(x, y, w, h, inner, rot=0, seed=1, tape=("tl",), z=2):
    out = (f'<div class="scrap" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({rot}deg);z-index:{z}">'
           f'<div style="clip-path:{torn(w, h, seed)}">{inner}</div></div>')
    for t in tape:
        tx = x + (-30 if t == "tl" else w - 120)
        out += f'<div class="tape" style="left:{tx}px;top:{y - 20}px;transform:rotate({-8 if t == "tl" else 7}deg)"></div>'
    return out


def img3(name, x, y, w):
    return f'<img class="p3" src="../../assets/{name}.png" style="left:{x}px;top:{y}px;width:{w}px">'


def shell(n, body, *, last=False, cover=False, kicker="AI hallucinations", tag="Fact check"):
    meta = (f'<div class="a mono" style="left:52px;top:46px;font-size:21px">{kicker}</div>'
            f'<div class="a mono" style="right:52px;top:46px;font-size:21px;color:{BLUE}">{tag}</div>')
    if cover:
        meta += f'<div class="a mono" style="left:0;right:0;top:92px;text-align:center;font-size:22px;color:#4b4b63">{HANDLE}</div>'
    right = f'<div class="save">{BOOK} Save</div>' if last else ARROW
    swipe = f'<div class="swipe"><span class="mono" style="font-size:23px;color:{BLUE}">{"Save for later" if last else "Swipe"}</span>{right}</div>'
    foot = f'<div class="foot mono" style="font-size:22px"><span>{HANDLE}</span><span>{n:02d} / {TOTAL:02d}</span></div>'
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="s">{BG}{meta}{body}{swipe}{foot}</div><script>{FIT_JS}</script>')


def head(l1, l2, top, cap):
    return (f'<div class="hd" style="top:{top}px"><div class="l k" data-fit="950" data-cap="{cap}">{l1}</div>'
            f'<div class="l p" data-fit="950" data-cap="{cap}">{l2}</div></div>')


def ck(n, num, l1, l2, sub, hero, cards, take, last=False):
    body = (f'<div class="a mono" style="left:58px;top:100px;background:{PINK};color:{INK};padding:5px 14px;transform:rotate(-2deg);font-size:21px">Check {num} of 5</div>')
    body += head(l1, l2, 156, 128)
    body += f'<div class="sub" style="top:446px">{sub}</div>'
    body += hero + cards
    body += f'<div class="take" style="top:1108px">{take}</div>'
    return shell(n, body, last=last)


# ------------------------------------------------------------------------------------------------ slides
def chat(rows):
    return "".join(f'<div style="display:flex;margin-bottom:12px"><div class="bub {c}" style="max-width:92%">{t}</div></div>' for c, t in rows)


def s1():
    body = head("AI MAKES", "THINGS UP.", 150, 190)
    body += f'<div class="sub" style="top:560px;width:960px">Five ways to <b>catch it</b> before you post it.</div>'
    body += img3("i_logos", 190, 600, 700)
    inner = (f'<div style="padding:26px 34px"><div class="tag" style="margin-bottom:10px">Example chat</div>'
             f'{chat([("me", "Give me a source."), ("ai", "Smith et al. (2021), Journal of AI Facts.")])}</div>')
    body += scrap(110, 888, 860, 252, inner, rot=-1.2, seed=3, tape=("tl", "tr"))
    body += f'<div class="stamp" style="left:772px;top:1066px;z-index:6">Not real</div>'
    return shell(1, body, cover=True)


def s2():
    c1 = (f'<div style="padding:24px 30px"><div class="tag" style="margin-bottom:8px">Example</div>'
          f'{chat([("ai", "Source: nature.com/ai-study-2021")])}</div>')
    c2 = ('<div style="padding:22px 30px"><div class="tag" style="margin-bottom:8px">You open the link</div>'
          '<div style="font-family:EO;font-size:100px;color:#3255A4;line-height:1">404</div>'
          '<div style="font-family:WS;font-size:33px;margin-top:2px">Page not found.</div></div>')
    cards = scrap(330, 600, 698, 200, c1, rot=1.2, seed=5) + scrap(390, 836, 600, 250, c2, rot=-1.6, seed=9, tape=("tr",))
    return ck(2, "01", "OPEN THE", "SOURCE.", "It can invent a citation that <b>looks</b> real. Click it.", img3("i_glass", 20, 650, 340), cards,
              "Can't open it? Don't post it.")


def s3():
    c1 = ('<div style="padding:22px 30px"><div style="display:flex;align-items:center;gap:16px">'
          '<div style="width:62px;height:76px;background:#3255A4;border-radius:6px;color:#fff;font-family:RM;font-weight:700;font-size:20px;display:flex;align-items:flex-end;justify-content:center;padding-bottom:8px">PDF</div>'
          '<div style="font-family:WSB;font-weight:700;font-size:36px">leave-policy.pdf</div></div></div>')
    c2 = (f'<div style="padding:24px 30px"><div class="tag" style="margin-bottom:8px">Example</div>'
          f'{chat([("me", "How many sick days?"), ("ai", "10 days a year (page 3).")])}</div>')
    cards = scrap(340, 600, 640, 130, c1, rot=-1.4, seed=2, tape=("tl",)) + scrap(380, 770, 640, 300, c2, rot=1.1, seed=8, tape=("tr",))
    return ck(3, "02", "HAND IT THE", "DOCUMENT.", "Facts from your file beat facts from its <b>memory</b>.", img3("i_pages", 10, 690, 340), cards,
              "Paste it in. Then ask.")


def s4():
    c1 = ('<div style="padding:26px 34px"><div class="tag" style="margin-bottom:12px">Two-step prompt</div>'
          '<div style="display:flex;gap:16px;align-items:flex-start;margin-bottom:14px"><span style="flex:none;width:46px;height:46px;border-radius:50%;background:#FF4DA6;font-family:WSB;font-weight:700;font-size:28px;display:flex;align-items:center;justify-content:center">1</span>'
          '<span style="font-family:WS;font-size:34px;line-height:1.2">Quote the lines that answer this.</span></div>'
          '<div style="display:flex;gap:16px;align-items:flex-start"><span style="flex:none;width:46px;height:46px;border-radius:50%;background:#3255A4;color:#fff;font-family:WSB;font-weight:700;font-size:28px;display:flex;align-items:center;justify-content:center">2</span>'
          '<span style="font-family:WS;font-size:34px;line-height:1.2">Answer using only those quotes.</span></div></div>')
    c2 = ('<div style="padding:22px 30px"><div class="tag" style="margin-bottom:8px">Example quote</div>'
          '<div style="font-family:WS;font-size:34px;line-height:1.2"><span style="background:#FF4DA6;padding:0 5px">Staff get 10 sick days a year.</span> (page 3)</div></div>')
    cards = scrap(330, 600, 698, 270, c1, rot=-1.0, seed=4, tape=("tl", "tr")) + scrap(400, 890, 620, 180, c2, rot=1.2, seed=10, tape=("tr",))
    return ck(4, "03", "MAKE IT", "QUOTE FIRST.", "Quotes tie the answer to your text, not to <b>guesses</b>.", img3("i_quote", 10, 640, 340), cards,
              "Quote first. Answer second.")


def s5():
    c1 = ('<div style="padding:24px 32px"><div class="tag" style="margin-bottom:10px">Add to your prompt</div>'
          '<div style="font-family:WS;font-size:35px;line-height:1.22">If you\'re not sure, say <b style="font-family:WSB;background:#FF4DA6;padding:0 6px">"I don\'t know."</b></div></div>')
    c2 = (f'<div style="padding:24px 30px"><div class="tag" style="margin-bottom:8px">Example reply</div>'
          f'{chat([("ai", "I don\'t know. The file doesn\'t say.")])}</div>')
    cards = scrap(330, 610, 698, 220, c1, rot=1.2, seed=6, tape=("tr",)) + scrap(400, 868, 600, 190, c2, rot=-1.4, seed=12, tape=("tl",))
    return ck(5, "04", "ALLOW", "\"I DON'T KNOW.\"", "Forced to answer, a model will <b>guess</b>.", img3("i_q", 10, 680, 330), cards,
              "A blank beats a confident guess.")


def s6():
    c1 = ('<div style="padding:24px 32px"><div class="tag" style="margin-bottom:8px">Run the code</div>'
          '<div class="mnk"><span style="color:#3255A4">$</span> python check.py<br>3 passed, 0 failed</div></div>')
    c2 = ('<div style="padding:24px 32px"><div class="tag" style="margin-bottom:8px">Check the math</div>'
          '<div class="mnk">12.5% of 480 = <span style="background:#FF4DA6;padding:0 6px">60</span></div></div>')
    cards = scrap(340, 610, 660, 200, c1, rot=-1.2, seed=7, tape=("tl",)) + scrap(400, 850, 600, 190, c2, rot=1.3, seed=14, tape=("tr",))
    return ck(6, "05", "RUN IT,", "DON'T TRUST IT.", "Numbers and code can be wrong. <b>Test</b> them.", img3("i_ok", 10, 680, 330), cards,
              "Save this before your next prompt.", last=True)


SLIDES = [s1, s2, s3, s4, s5, s6]


def main():
    global LOGOS
    E.LOGOS = LOGOS = E.load_logos()
    if "--no3d" not in sys.argv:
        render_assets()
    work = HERE / SLUG / "work"; out = ROOT / "media/upload_ready/carousels" / SLUG
    work.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
    todo = []
    for i, fn in enumerate(SLIDES, 1):
        h = work / f"s{i}.html"; h.write_text(fn(), encoding="utf-8")
        todo.append(dict(html=str(h), png=str(out / f"slide-{i:02d}.png")))
    r = subprocess.run(["node", "-e", E.SHOT_JS, json.dumps(todo)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    print("rendered", len(todo))


if __name__ == "__main__":
    main()
