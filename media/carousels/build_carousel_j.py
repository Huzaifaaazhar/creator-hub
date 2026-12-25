"""Carousel J: "How AI writes an answer" (slug how_llms_answer).

Look: isometric city-block diagram on solid vermillion red. A faint isometric grid, glossy white / ink / sky-blue
isometric towers (a camera at (1,1,1) with a narrow field of view), numbered roofs, road cables between stations,
cream "blueprint" cards with the UI widgets (prompt box, token chips, context bar, probability bars, token loop),
National Park Bold headlines, Instrument Sans body, Jura labels.
Different from A/B (navy/plum glossy), C (cream voxel), D (yellow poster), E (lilac tiles), F (black + orange blocks),
G (white split compare), H (teal serif film strip), I (grey risograph zine).
Rules: no date, no issue number, handle on every slide, real logos only.

Reuses the 3D page + renderer from build_carousel_e.py (cube, sphere, cable, logo, text kinds, any hex colour).
Setup: cd media/carousels && npm i three opentype.js simple-icons @lobehub/icons-static-svg
       fonts in media/carousels/fonts: NationalPark-Bold, InstrumentSans-Regular/Bold, Jura-Medium, Gloock-flat
Usage (repo root): NODE_PATH=$(npm root -g) python3 media/carousels/build_carousel_j.py [--no3d]
Output: media/upload_ready/carousels/how_llms_answer/slide-01.png ...
"""
import json, math, subprocess, sys, threading, http.server, socketserver, functools
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_carousel_e as E

HERE, ROOT = E.HERE, E.ROOT
SLUG = "how_llms_answer"
HANDLE = "@chainofthoughts.ai"
TOTAL = 6
PORT = 8773
RED, RED2, CREAM, INK, SKY, WHITE = "#E5322B", "#C42620", "#FFF3E3", "#14110F", "#9FD3FF", "#FFFFFF"
SI = ["claude", "googlegemini"]
E.SI = SI
LOGOS = {}


# ------------------------------------------------------------------------------------------------ 3D (isometric)
RIM = [{"c": "#ffffff", "d": [6, 4, -5], "i": 3}, {"c": "#ffb3a8", "d": [-6, -2, -5], "i": 3}]
CAM = [40, 40, 40]


def box(x, y, z, w, h, d, m):
    return dict(kind="cube", m=m, w=w, h=h, d=d, rad=min(w, h, d) * .12, p=[x, y + h / 2, z])


def road(a, b, m=WHITE, r=.12):
    return dict(kind="cable", a=a, b=b, r=r, m=m)


def flat_text(t, x, y, z, size, m, depth=.35):
    return dict(kind="text", text=t, m=m, size=size, depth=depth, bevel=.05, p=[x, y, z], rot=[-math.pi / 2, 0, 0])


def scene(items, w=976, h=400, look=(0, 1.8, 0), fov=11):
    return dict(w=w, h=h, cam=CAM, look=list(look), fov=fov, rim=RIM, env=.9, items=items)


def assets():
    A = {}
    towers = []
    xs = [-5.6, -2.8, 0, 2.8, 5.6]
    hs = [1.3, 1.9, 2.5, 3.2, 4.0]
    cols = [WHITE, SKY, WHITE, SKY, WHITE]
    for i, (x, hh, c) in enumerate(zip(xs, hs, cols)):
        towers.append(box(x, 0, 0, 1.8, hh, 1.8, c))
        towers.append(flat_text(str(i + 1), x, hh + .2, .15, 1.5, INK))
        if i < 4:
            towers.append(road([x + .9, .1, 0], [xs[i + 1] - .9, .1, 0]))
    towers += [box(-4.2, 0, -3.2, 1.2, .8, 1.2, INK), box(-1.2, 0, -3.4, 1.2, 1.4, 1.2, INK), box(2.0, 0, -3.2, 1.2, 1.0, 1.2, INK), box(4.8, 0, -3.3, 1.2, 1.7, 1.2, INK),
               box(-3.4, 0, 3.2, 1.2, .9, 1.2, CREAM), box(.6, 0, 3.3, 1.2, 1.5, 1.2, CREAM), box(4.2, 0, 3.2, 1.2, 1.1, 1.2, CREAM)]
    A["j_city"] = scene(towers, 976, 560, (0, 1.0, 0), 7.0)
    A["j_prompt"] = scene([box(0, 0, 0, 6.4, .6, 4.2, CREAM), box(-2.2, .6, .5, 1.2, 1.2, 1.2, SKY), box(0, .6, .5, 1.2, 1.8, 1.2, WHITE), box(2.2, .6, .5, 1.2, .8, 1.2, INK),
                           flat_text("Aa", -.6, .66, -1.1, 1.3, INK)], look=(0, .8, 0), fov=5.2)
    wd = [1.2, 2.6, 1.6, 2.2, .9]
    cs = [WHITE, SKY, INK, WHITE, SKY]
    x0, toks = -4.4, []
    for w_, c in zip(wd, cs):
        toks.append(box(x0 + w_ / 2, 0, 0, w_, 1.3, 1.6, c)); x0 += w_ + .35
    A["j_tokens"] = scene(toks, look=(0, .6, 0), fov=5.4)
    e = []
    sx, sy, sz = 6.2, 3.2, 3.6
    for a in (-1, 1):
        for b in (0, 1):
            e.append(road([-sx / 2, b * sy, a * sz / 2], [sx / 2, b * sy, a * sz / 2], WHITE, .08))
            e.append(road([a * sx / 2, b * sy, -sz / 2], [a * sx / 2, b * sy, sz / 2], WHITE, .08))
        for c in (-1, 1):
            e.append(road([a * sx / 2, 0, c * sz / 2], [a * sx / 2, sy, c * sz / 2], WHITE, .08))
    e += [box(-1.6, 0, -.4, 1.1, .9, 1.1, SKY), box(0, 0, .6, 1.1, 1.5, 1.1, WHITE), box(1.6, 0, -.3, 1.1, .7, 1.1, INK)]
    A["j_window"] = scene(e, look=(0, 1.0, 0), fov=7.0)
    bars = [(4.2, SKY), (2.3, WHITE), (1.2, WHITE), (.6, WHITE)]
    A["j_predict"] = scene([box(-3.6 + i * 2.4, 0, 0, 1.5, h_, 1.5, c) for i, (h_, c) in enumerate(bars)], look=(0, 1.5, 0), fov=7.4)
    ring = [(3.0 * math.cos(math.radians(k * 60)), 3.0 * math.sin(math.radians(k * 60))) for k in range(6)]
    loop = [road([ring[k][0], .1, ring[k][1]], [ring[(k + 1) % 6][0], .1, ring[(k + 1) % 6][1]]) for k in range(6)]
    loop += [box(x, 0, z, 1.3, 1.0 + .0 * k, 1.3, SKY if k == 0 else (INK if k % 2 else WHITE)) for k, (x, z) in enumerate(ring)]
    loop.append(dict(kind="sphere", r=.55, m=SKY, p=[ring[0][0], 2.1, ring[0][1]]))
    A["j_loop"] = scene(loop, look=(0, .8, 0), fov=7.0)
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
@font-face{font-family:NP;src:url(../../fonts/NationalPark-Bold.ttf);font-weight:700}
@font-face{font-family:IS;src:url(../../fonts/InstrumentSans-Regular.ttf);font-weight:400}
@font-face{font-family:ISB;src:url(../../fonts/InstrumentSans-Bold.ttf);font-weight:700}
@font-face{font-family:JU;src:url(../../fonts/Jura-Medium.ttf)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#E5322B}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;background:#E5322B;color:#fff;font-family:IS}
.a{position:absolute}
.lab{font-family:JU;font-weight:700;font-size:24px;letter-spacing:.2em;text-transform:uppercase}
.hd{position:absolute;left:52px;width:976px}
.l{font-family:NP;font-weight:700;text-transform:uppercase;line-height:1;white-space:nowrap;letter-spacing:-.012em}
.l em{font-style:normal;color:#14110F;background:#fff;display:inline-block;line-height:.98;padding:.07em .14em .02em;margin:.1em 0 0 -.05em}
.sub{position:absolute;left:54px;width:930px;font-family:IS;font-size:37px;line-height:1.24;color:#fff;letter-spacing:-.01em}
.card{position:absolute;left:52px;width:976px;background:#FFF3E3;color:#14110F;border-radius:34px;overflow:hidden;box-shadow:0 14px 0 #A81C17}
.cap{font-family:JU;font-weight:700;font-size:22px;letter-spacing:.16em;text-transform:uppercase;color:#8a6a5a}
.tk{display:inline-flex;align-items:center;height:78px;padding:0 20px;border-radius:14px;font-family:ISB;font-weight:700;font-size:40px;letter-spacing:-.02em;margin-right:8px}
.swipe{position:absolute;left:52px;right:52px;top:1196px;display:flex;justify-content:space-between;align-items:center}
.foot{position:absolute;left:52px;right:52px;top:1282px;display:flex;justify-content:space-between;color:#ffd0cb}
.save{display:flex;align-items:center;gap:14px;height:68px;padding:0 34px;border-radius:34px;background:#14110F;color:#fff;font-family:JU;font-weight:700;font-size:26px;letter-spacing:.16em;text-transform:uppercase}
img.p3{position:absolute;filter:drop-shadow(0 22px 14px rgba(120,10,6,.45))}
"""

FIT_JS = """
document.fonts.ready.then(()=>{const els=[...document.querySelectorAll('[data-fit]')];let fs=999;
 els.forEach(e=>{e.style.fontSize='100px';const r=document.createRange();r.selectNodeContents(e);fs=Math.min(fs,+e.dataset.cap,100*(+e.dataset.fit)/r.getBoundingClientRect().width)});
 els.forEach(e=>e.style.fontSize=fs+'px');});
"""

GRAIN = ('<svg width="100%" height="100%"><filter id="gg"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="4"/>'
         '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0"/></filter><rect width="100%" height="100%" filter="url(#gg)"/></svg>')
# isometric grid: lines at +-30 degrees
GRID = ('<svg class="a" width="1080" height="1350" style="inset:0"><defs><pattern id="iso" width="104" height="60" patternUnits="userSpaceOnUse">'
        '<path d="M0 0L104 60M104 0L0 60M0 30H104" stroke="#14110F" stroke-opacity=".10" stroke-width="2" fill="none"/></pattern></defs>'
        '<rect width="1080" height="1350" fill="url(#iso)"/></svg>')
BG = (GRID + '<div class="a" style="inset:0;background:radial-gradient(circle at 50% 38%,rgba(255,255,255,.18),transparent 55%)"></div>'
      f'<div class="a" style="inset:0;mix-blend-mode:multiply;opacity:.16;pointer-events:none">{GRAIN}</div>')
ARROW = '<svg width="150" height="34" viewBox="0 0 150 34" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17H145M124 3L145 17L124 31"/></svg>'
BOOK = '<svg width="26" height="32" viewBox="0 0 34 40" fill="currentColor"><path d="M5 2H29V38L17 28L5 38Z"/></svg>'


def logo(slug, s=48):
    l = LOGOS[slug]
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" style="flex:none"><path fill="{l["hex"]}" fill-rule="evenodd" d="{l["d"]}"/></svg>'


def ltile(slug, s=92):
    return (f'<div style="width:{s}px;height:{s}px;border-radius:24px;background:#fff;display:flex;align-items:center;justify-content:center;flex:none;'
            f'box-shadow:0 8px 0 #A81C17">{logo(slug, int(s * .56))}</div>')


def img3(name, x, y, w):
    return f'<img class="p3" src="../../assets/{name}.png" style="left:{x}px;top:{y}px;width:{w}px">'


def shell(n, body, *, last=False, cover=False, kicker="How LLMs work", tag="AI basics"):
    meta = (f'<div class="a lab" style="left:52px;top:46px;font-size:22px">{kicker}</div>'
            f'<div class="a lab" style="right:52px;top:46px;font-size:22px;color:#14110F">{tag}</div>')
    if cover:
        meta += f'<div class="a lab" style="left:0;right:0;top:92px;text-align:center;font-size:22px;color:#ffd0cb">{HANDLE}</div>'
    right = f'<div class="save">{BOOK} Save</div>' if last else ARROW
    swipe = f'<div class="swipe"><span class="lab" style="font-size:23px">{"Save for later" if last else "Swipe"}</span>{right}</div>'
    foot = f'<div class="foot lab" style="font-size:22px"><span>{HANDLE}</span><span>{n:02d} / {TOTAL:02d}</span></div>'
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="s">{BG}{meta}{body}{swipe}{foot}</div><script>{FIT_JS}</script>')


def head(l1, l2, top, cap):
    return (f'<div class="hd" style="top:{top}px"><div class="l" data-fit="960" data-cap="{cap}">{l1}</div>'
            f'<div class="l" data-fit="960" data-cap="{cap}">{l2}</div></div>')


def step(n, num, l1, l2, sub, hero, card_html, card_h):
    body = f'<div class="a lab" style="left:54px;top:100px;color:#14110F;background:#fff;padding:5px 16px;font-size:21px">Step {num} of 5</div>'
    body += head(l1, l2, 142, 150)
    body += f'<div class="sub" style="top:492px">{sub}</div>'
    body += img3(hero, 52, 548, 976)
    body += f'<div class="card" style="top:{1160 - card_h - 14}px;height:{card_h}px">{card_html}</div>'
    return shell(n, body, last=(n == 6))


# ------------------------------------------------------------------------------------------------ slides
def s1():
    body = head("HOW AI WRITES", "<em>AN ANSWER.</em>", 140, 160)
    body += f'<div class="sub" style="top:470px">Five steps, one token at a time.</div>'
    body += img3("j_city", 52, 520, 976)
    card = ('<div style="display:flex;align-items:center;gap:20px;padding:26px 32px">'
            f'{ltile("claude", 84)}{ltile("openai", 84)}{ltile("googlegemini", 84)}'
            '<div style="font-family:ISB;font-weight:700;font-size:34px;line-height:1.12;letter-spacing:-.02em">Same loop inside<br>Claude, ChatGPT and Gemini.</div></div>')
    body += f'<div class="card" style="top:1020px;height:138px">{card}</div>'
    return shell(1, body, cover=True)


def s2():
    card = ('<div style="padding:24px 34px"><div class="cap" style="margin-bottom:10px">Example prompt</div>'
            '<div style="display:flex;align-items:center;gap:18px"><div style="flex:1;height:84px;border-radius:42px;background:#fff;border:3px solid #14110F;display:flex;align-items:center;padding:0 30px;font-family:IS;font-size:36px;letter-spacing:-.01em">Explain RAG in one line.</div>'
            '<div style="width:84px;height:84px;border-radius:50%;background:#E5322B;display:flex;align-items:center;justify-content:center"><svg width="40" height="40" viewBox="0 0 40 40" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M20 33V8M9 19L20 8L31 19"/></svg></div></div></div>')
    return step(2, "01", "YOU SEND", "<em>A PROMPT.</em>", "Your message goes in with the app's instructions.", "j_prompt", card, 190)


def s3():
    toks = [("Explain", "#fff"), (" RAG", "#9FD3FF"), (" in", "#fff"), (" one", "#9FD3FF"), (" line", "#fff"), (".", "#9FD3FF")]
    chips = "".join(f'<span class="tk" style="background:{c};border:3px solid #14110F">{t.replace(" ", "&nbsp;")}</span>' for t, c in toks)
    card = f'<div style="padding:24px 34px"><div class="cap" style="margin-bottom:12px">Example split (real tokenizers differ)</div><div style="display:flex;flex-wrap:wrap;row-gap:10px">{chips}</div></div>'
    return step(3, "02", "TEXT BECOMES", "<em>TOKENS.</em>", "The model reads small chunks of text, not whole words.", "j_tokens", card, 205)


def s4():
    seg = lambda w, bg, t, c="#14110F": f'<div style="width:{w}%;background:{bg};color:{c};display:flex;align-items:center;justify-content:center;font-family:ISB;font-weight:700;font-size:28px;letter-spacing:-.01em">{t}</div>'
    bar = ('<div style="display:flex;height:84px;border-radius:20px;overflow:hidden;border:3px solid #14110F">'
           f'{seg(17, "#14110F", "Rules", "#fff")}{seg(33, "#9FD3FF", "Chat so far")}{seg(20, "#fff", "Prompt")}{seg(30, "repeating-linear-gradient(45deg,#FFF3E3,#FFF3E3 10px,#f1dcc6 10px,#f1dcc6 20px)", "Free")}</div>')
    card = f'<div style="padding:24px 34px"><div class="cap" style="margin-bottom:12px">Context window (example)</div>{bar}<div style="font-family:IS;font-size:32px;margin-top:12px;color:#5a463c">Past the limit, older text falls out of view.</div></div>'
    return step(4, "03", "TOKENS FILL", "<em>THE WINDOW.</em>", "The model only sees what fits in its context window.", "j_window", card, 240)


def s5():
    rows = [(" the", 41, "#9FD3FF"), (" a", 18, "#fff"), (" this", 7, "#fff")]
    r = "".join(f'<div style="display:flex;align-items:center;gap:18px;margin-bottom:8px"><div style="width:130px;font-family:ISB;font-weight:700;font-size:34px">{t.replace(" ", "&nbsp;")}</div>'
                f'<div style="flex:1;height:34px;border-radius:17px;background:#f1dcc6"><div style="width:{p * 2}%;height:34px;border-radius:17px;background:{c};border:3px solid #14110F"></div></div>'
                f'<div style="width:90px;font-family:ISB;font-weight:700;font-size:34px;text-align:right">{p}%</div></div>' for t, p, c in rows)
    card = f'<div style="padding:22px 34px"><div class="cap" style="margin-bottom:10px">Next word after "The cat sat on" (example)</div>{r}</div>'
    return step(5, "04", "IT PREDICTS THE", "<em>NEXT TOKEN.</em>", "It scores the likely next tokens, then picks one.", "j_predict", card, 250)


def s6():
    seq = ["The", " cat", " sat", " on", " the"]
    ch = "".join(f'<span class="tk" style="background:{"#9FD3FF" if i == len(seq) - 1 else "#fff"};border:3px solid #14110F;height:72px;font-size:38px">{t.replace(" ", "&nbsp;")}</span>' for i, t in enumerate(seq))
    card = (f'<div style="padding:24px 34px"><div class="cap" style="margin-bottom:12px">Each new token joins the input (example)</div><div style="display:flex;flex-wrap:wrap;row-gap:10px">{ch}'
            '<span class="tk" style="background:#E5322B;color:#fff;height:72px;font-size:38px;border:3px solid #14110F">?</span></div></div>')
    return step(6, "05", "REPEAT UNTIL", "<em>IT STOPS.</em>", "The new token joins the input, then the loop runs again.", "j_loop", card, 195)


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
