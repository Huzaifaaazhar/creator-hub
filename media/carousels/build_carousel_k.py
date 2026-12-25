"""Carousel K: "Embeddings, explained" (slug embeddings_explained). FIRST ANIMATED CAROUSEL (user rule: slides must move).

Look: Frutiger Aero. A bright sky-to-mint gradient, floating glossy aqua / lime / white / blue 3D spheres and cubes,
frosted-glass cards with a moving sheen, translucent drifting bubbles, twinkling sparkles. Outfit Bold headlines with
a lime accent phrase, Jura labels, Instrument Sans body. Different from A..J.

Animation: every slide is an HTML page with a deterministic window.seek(t) timeline (4 s seamless loop). Playwright
captures frames, ffmpeg encodes one 1080x1350 H.264 MP4 per slide; a PNG still (t = 3.0 s) is kept too.
Rules: no date, no issue number, no hashtags, handle on every slide, real logos only.

Setup: cd media/carousels && npm i three opentype.js simple-icons @lobehub/icons-static-svg ; ffmpeg on PATH
       fonts in media/carousels/fonts: Outfit-Bold, Jura-Medium, InstrumentSans-Regular/Bold, JetBrainsMono-Bold
Usage (repo root): NODE_PATH=$(npm root -g) python3 media/carousels/build_carousel_k.py [--no3d] [--stills]
Output: media/upload_ready/carousels/embeddings_explained/slide-0N.mp4 and slide-0N.png
"""
import json, random, shutil, subprocess, sys, threading, http.server, socketserver, functools
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_carousel_e as E

HERE, ROOT = E.HERE, E.ROOT
SLUG = "embeddings_explained"
HANDLE = "@chainofthoughts.ai"
TOTAL = 6
PORT = 8774
FPS, DUR, STILL_T = 24, 4.0, 3.0
AQUA, LIME, BLUEC, NAVY = "#19C3E6", "#9BE564", "#0A6EBD", "#06284D"
SI = ["qdrant", "postgresql"]
E.SI = SI
LOGOS = {}


# ------------------------------------------------------------------------------------------------ 3D sprites
RIM = [{"c": "#ffffff", "d": [6, 6, -4], "i": 4}, {"c": "#b6f5ff", "d": [-6, -2, -5], "i": 3}]
TILT = [0.18, -0.35, 0.06]


def sphere(c):
    return dict(w=320, h=320, cam=[0, 0, 13], rim=RIM, env=1.0, items=[dict(kind="sphere", r=2.3, m=c, p=[0, 0, 0])])


def cubeS(c):
    return dict(w=320, h=320, cam=[0, 0, 13], rim=RIM, env=1.0,
                items=[dict(kind="cube", m=c, w=3.4, h=3.4, d=3.0, rad=.8, p=[0, 0, 0], rot=TILT)])


def tileS(slug):
    l = LOGOS[slug]
    return dict(w=320, h=320, cam=[0, 0, 11], rim=RIM, env=1.0,
                items=[dict(kind="logo", p=[0, 0, 0], s=1.5, rot=TILT, tile="white", d=l["d"], hex=l["hex"])])


def assets():
    return {"k_aqua": sphere(AQUA), "k_lime": sphere(LIME), "k_white": sphere("#FFFFFF"), "k_blue": sphere(BLUEC),
            "k_cube_aqua": cubeS(AQUA), "k_cube_lime": cubeS(LIME),
            "k_t_openai": tileS("openai"), "k_t_qdrant": tileS("qdrant"), "k_t_postgresql": tileS("postgresql")}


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


# ------------------------------------------------------------------------------------------------ page chrome
CSS = """
@font-face{font-family:OF;src:url(../../fonts/Outfit-Bold.ttf);font-weight:700}
@font-face{font-family:JU;src:url(../../fonts/Jura-Medium.ttf)}
@font-face{font-family:IS;src:url(../../fonts/InstrumentSans-Regular.ttf);font-weight:400}
@font-face{font-family:ISB;src:url(../../fonts/InstrumentSans-Bold.ttf);font-weight:700}
@font-face{font-family:JB;src:url(../../fonts/JetBrainsMono-Bold.ttf);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#0B7FE0}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;color:#06284D;font-family:IS;
 background:linear-gradient(180deg,#0B7FE0 0%,#2BB7F0 36%,#8EE7C8 72%,#C8F58A 100%)}
.a{position:absolute}
.lab{font-family:JU;font-weight:700;font-size:23px;letter-spacing:.2em;text-transform:uppercase;color:#fff}
.hd{position:absolute;left:52px;width:976px;z-index:5}
.l{font-family:OF;font-weight:700;line-height:.98;white-space:nowrap;letter-spacing:-.04em;color:#fff;text-shadow:0 5px 0 rgba(4,70,150,.45)}
.l em{font-style:normal;color:#E4FF7A}
.sub{position:absolute;left:54px;width:900px;font-family:IS;font-size:37px;line-height:1.24;color:#fff;letter-spacing:-.01em;z-index:5;text-shadow:0 2px 0 rgba(4,70,150,.35)}
.glass{position:absolute;border-radius:46px;overflow:hidden;color:#06284D;z-index:3;
 background:linear-gradient(165deg,rgba(255,255,255,.86),rgba(255,255,255,.52));border:3px solid rgba(255,255,255,.96);
 box-shadow:0 26px 50px rgba(6,60,120,.30),inset 0 2px 0 #fff,inset 0 -22px 34px rgba(255,255,255,.35);backdrop-filter:blur(14px)}
.glass:before{content:"";position:absolute;left:0;right:0;top:0;height:46%;background:linear-gradient(180deg,rgba(255,255,255,.55),rgba(255,255,255,0));pointer-events:none}
.sheen{position:absolute;top:-30%;width:170px;height:160%;background:linear-gradient(90deg,transparent,rgba(255,255,255,.75),transparent);transform:rotate(18deg);pointer-events:none;z-index:9}
.pill{display:inline-flex;align-items:center;border-radius:999px;background:linear-gradient(180deg,#fff,#d9f3ff);border:3px solid #fff;box-shadow:0 8px 16px rgba(6,60,120,.25),inset 0 -6px 10px rgba(25,195,230,.25);font-family:OF;font-weight:700;color:#06284D;letter-spacing:-.02em}
.cap{font-family:IS;font-size:31px;line-height:1.22;color:#2a5075;letter-spacing:-.01em}
.spr{position:absolute;pointer-events:none;filter:drop-shadow(0 22px 18px rgba(4,60,130,.38))}
.bub{position:absolute;border-radius:50%;background:radial-gradient(circle at 30% 28%,rgba(255,255,255,.95),rgba(255,255,255,.25) 38%,rgba(255,255,255,.10) 70%);border:2px solid rgba(255,255,255,.65);z-index:1}
.spk{position:absolute;z-index:2}
.swipe{position:absolute;left:52px;right:52px;top:1196px;display:flex;justify-content:space-between;align-items:center;z-index:6}
.foot{position:absolute;left:52px;right:52px;top:1282px;display:flex;justify-content:space-between;color:rgba(255,255,255,.85);z-index:6}
.save{display:flex;align-items:center;gap:14px;height:68px;padding:0 34px;border-radius:34px;background:linear-gradient(180deg,#E4FF7A,#9BE564);color:#06284D;font-family:OF;font-weight:700;font-size:30px;letter-spacing:-.01em;box-shadow:0 8px 16px rgba(6,60,120,.3),inset 0 3px 0 rgba(255,255,255,.7)}
.mono{font-family:JB;font-weight:700}
"""

FIT_JS = """
document.fonts.ready.then(()=>{const els=[...document.querySelectorAll('[data-fit]')];let fs=999;
 els.forEach(e=>{e.style.fontSize='100px';const r=document.createRange();r.selectNodeContents(e);fs=Math.min(fs,+e.dataset.cap,100*(+e.dataset.fit)/r.getBoundingClientRect().width)});
 els.forEach(e=>e.style.fontSize=fs+'px');
 Promise.all([...document.images].map(i=>i.decode().catch(()=>{}))).then(()=>{window.seek(%STILL%);window.__ready=true;});});
"""

RUNTIME = """
const P=4,TAU=Math.PI*2,H=1350;
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const sm=(a,b,t)=>{const x=clamp((t-a)/(b-a));return x*x*(3-2*x)};
const frac=x=>x-Math.floor(x);
const reg=[];window.seek=t=>{reg.forEach(f=>f(t))};
const OUT=t=>1-sm(3.62,3.98,t);          // global fade-out so reveals loop cleanly
document.querySelectorAll('.fl').forEach(e=>{const a=+e.dataset.a||10,p=+e.dataset.p||0,r=+e.dataset.r||0,k=+e.dataset.k||1;
 reg.push(t=>{const ph=TAU*(t/P*k+p);e.__dx=Math.cos(ph)*a*.45;e.__dy=Math.sin(ph)*a;
  e.style.transform='translate('+e.__dx+'px,'+e.__dy+'px) rotate('+(Math.sin(ph+1)*r)+'deg)'})});
document.querySelectorAll('.bub').forEach(e=>{const s=+e.dataset.s,x=+e.dataset.x,v=+e.dataset.v,ph=+e.dataset.p;
 reg.push(t=>{const y=H+s-frac(t/P*v+ph)*(H+2*s);e.style.transform='translate('+(Math.sin(TAU*(t/P*v+ph))*18)+'px,'+y+'px)'})});
document.querySelectorAll('.spk').forEach(e=>{const ph=+e.dataset.p;reg.push(t=>{const s=Math.sin(Math.PI*(t/P*2+ph));const o=.15+.85*s*s;e.style.opacity=o;e.style.transform='scale('+(.6+.5*o)+') rotate('+(o*20)+'deg)'})});
document.querySelectorAll('.glass').forEach(g=>{const sh=g.querySelector('.sheen');if(sh){const w=g.offsetWidth;reg.push(t=>{sh.style.left=(-300+frac(t/P)*(w+600))+'px'})}});
document.querySelectorAll('.arr').forEach(e=>{reg.push(t=>{e.style.transform='translateX('+(Math.sin(TAU*t/P*2)*9+6)+'px)'})});
"""


def deco(seed):
    r = random.Random(seed)
    out = ""
    for i in range(12):
        s = r.choice([40, 60, 90, 130, 170, 60, 90])
        out += (f'<div class="bub" data-s="{s}" data-x="{r.randint(-20, 1000)}" data-v="{r.choice([1, 1, 2])}" data-p="{r.random():.3f}" '
                f'style="left:{r.randint(-20, 1000)}px;top:0;width:{s}px;height:{s}px;opacity:{r.uniform(.35, .75):.2f}"></div>')
    for i in range(7):
        x, y = r.randint(40, 1030), r.randint(120, 1180)
        out += (f'<svg class="spk" data-p="{r.random():.3f}" style="left:{x}px;top:{y}px" width="38" height="38" viewBox="0 0 38 38"><path fill="#fff" d="M19 0C20 12 26 18 38 19C26 20 20 26 19 38C18 26 12 20 0 19C12 18 18 12 19 0Z"/></svg>')
    return out


def logo(slug, s=44):
    l = LOGOS[slug]
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" style="flex:none"><path fill="{l["hex"]}" fill-rule="evenodd" d="{l["d"]}"/></svg>'


def spr(name, x, y, w, z=4, a=12, p=0.0, r=3, k=1, extra=""):
    return (f'<div class="spr" style="left:{x}px;top:{y}px;width:{w}px;height:{w}px;z-index:{z}"><img class="fl" data-a="{a}" data-p="{p}" data-r="{r}" data-k="{k}" '
            f'src="../../assets/{name}.png" style="width:100%;height:100%;display:block;{extra}"></div>')


ARROW = ('<svg class="arr" width="150" height="34" viewBox="0 0 150 34" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">'
         '<path d="M3 17H145M124 3L145 17L124 31"/></svg>')
BOOK = '<svg width="26" height="32" viewBox="0 0 34 40" fill="currentColor"><path d="M5 2H29V38L17 28L5 38Z"/></svg>'


def shell(n, body, script, *, last=False, cover=False, part=None, seed=1):
    meta = (f'<div class="a lab" style="left:52px;top:46px;font-size:22px;z-index:6">Embeddings</div>'
            f'<div class="a lab" style="right:52px;top:46px;font-size:22px;z-index:6;color:#E4FF7A">AI basics</div>')
    if cover:
        meta += f'<div class="a lab" style="left:0;right:0;top:92px;text-align:center;font-size:22px;z-index:6;color:rgba(255,255,255,.85)">{HANDLE}</div>'
    if part:
        meta += (f'<div class="a pill" style="left:54px;top:92px;height:46px;padding:0 20px;font-size:25px;z-index:6;letter-spacing:.02em">Part {part} of 5</div>')
    right = f'<div class="save">{BOOK} Save</div>' if last else ARROW
    swipe = f'<div class="swipe"><span class="lab" style="font-size:23px">{"Save for later" if last else "Swipe"}</span>{right}</div>'
    foot = f'<div class="foot lab" style="font-size:22px"><span>{HANDLE}</span><span>{n:02d} / {TOTAL:02d}</span></div>'
    fit = FIT_JS.replace("%STILL%", str(STILL_T))
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="s">{deco(seed)}{meta}{body}{swipe}{foot}</div>'
            f'<script>{RUNTIME}{script}{fit}</script>')


def head(l1, l2, top, cap):
    return (f'<div class="hd" style="top:{top}px"><div class="l" data-fit="960" data-cap="{cap}">{l1}</div>'
            f'<div class="l" data-fit="960" data-cap="{cap}">{l2}</div></div>')


def glass(x, y, w, h, inner, extra=""):
    return f'<div class="glass" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{extra}">{inner}<i class="sheen"></i></div>'


def inner_slide(n, part, l1, l2, sub, card, decor, script, last=False, seed=1):
    body = head(l1, l2, 140, 142) + f'<div class="sub" style="top:442px;width:730px">{sub}</div>' + card + decor
    return shell(n, body, script, last=last, part=part, seed=seed)


# ------------------------------------------------------------------------------------------------ slides
def s1():
    nodes = [("cat", "k_aqua", 230, 935, 300, 0.00), ("kitten", "k_lime", 455, 1062, 210, 0.30),
             ("king", "k_blue", 655, 770, 250, 0.55), ("queen", "k_white", 880, 915, 210, 0.80)]
    g = ""
    for i, (word, name, cx, cy, sz, ph) in enumerate(nodes):
        g += (f'<div class="a fl" id="n{i}" data-a="16" data-p="{ph}" data-r="2" style="left:{cx - sz // 2}px;top:{cy - sz // 2}px;width:{sz}px;height:{sz}px;z-index:4">'
              f'<img src="../../assets/{name}.png" style="width:100%;height:100%;display:block;filter:drop-shadow(0 22px 18px rgba(4,60,130,.38))">'
              f'<div class="pill" style="position:absolute;left:50%;top:{sz - 6}px;transform:translateX(-50%);height:58px;padding:0 26px;font-size:36px;white-space:nowrap">{word}</div></div>')
    lines = ('<svg class="a" width="1080" height="1350" style="left:0;top:0;z-index:2"><line id="l0" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-dasharray="14 14"/>'
             '<line id="l1" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-dasharray="14 14"/></svg>')
    note = ('<div class="a pill" style="left:52px;top:688px;height:64px;padding:0 28px;font-size:34px;z-index:5">close = similar meaning</div>')
    body = head("Embeddings,", f"<em>explained.</em>", 150, 200)
    body += f'<div class="sub" style="top:560px">How AI turns meaning into numbers.</div>' + note + lines + g
    body += spr("k_cube_aqua", 800, 560, 130, 4, 10, .2, 6) + spr("k_cube_lime", 70, 1090, 120, 4, 10, .6, 6)
    script = """
const pairs=[['n0','n1','l0'],['n2','n3','l1']];
reg.push(t=>{pairs.forEach(([a,b,l])=>{const A=document.getElementById(a),B=document.getElementById(b),L=document.getElementById(l);
 const ax=A.offsetLeft+A.offsetWidth/2+A.__dx,ay=A.offsetTop+A.offsetHeight/2+A.__dy,bx=B.offsetLeft+B.offsetWidth/2+B.__dx,by=B.offsetTop+B.offsetHeight/2+B.__dy;
 L.setAttribute('x1',ax);L.setAttribute('y1',ay);L.setAttribute('x2',bx);L.setAttribute('y2',by);L.setAttribute('stroke-dashoffset',-(t/P)*28)})});
"""
    return shell(1, body, script, cover=True, seed=11)


def s2():
    rows = [("cat", ["0.81", "-0.12", "0.44", "0.07"]), ("kitten", ["0.79", "-0.10", "0.47", "0.05"]), ("car", ["-0.35", "0.62", "-0.20", "0.91"])]
    inner = ""
    for i, (w, nums) in enumerate(rows):
        y = 34 + i * 138
        cells = "".join(f'<span class="mn" data-r="{i}" data-c="{j}" style="margin-right:22px">{v}</span>' for j, v in enumerate(nums))
        inner += (f'<div class="hl" data-r="{i}" style="position:absolute;left:24px;top:{y - 8}px;width:928px;height:122px;border-radius:28px;background:rgba(155,229,100,.0)"></div>'
                  f'<div class="pill rw" data-r="{i}" style="position:absolute;left:44px;top:{y + 12}px;height:76px;padding:0 34px;font-size:42px;min-width:210px;justify-content:center">{w}</div>'
                  f'<div class="mono rw" data-r="{i}" style="position:absolute;left:300px;top:{y + 20}px;font-size:36px;white-space:nowrap;color:#06284D">'
                  f'<span style="color:#19A9D0;margin-right:14px">[</span>{cells}<span style="color:#19A9D0">…]</span></div>')
    inner += '<div class="cap" style="position:absolute;left:44px;top:462px;width:890px">Close numbers, close meaning. Example values: real ones run to hundreds of numbers.</div>'
    card = glass(52, 568, 976, 560, inner)
    decor = spr("k_aqua", 800, 400, 250, 4, 16, 0.1, 4) + spr("k_lime", -70, 1060, 150, 4, 12, 0.5, 4)
    script = """
reg.push(t=>{const o=OUT(t);
 document.querySelectorAll('.rw').forEach(e=>{const r=+e.dataset.r;const a=sm(.2+r*.35,.7+r*.35,t)*o;e.style.opacity=a;e.style.transform='translateX('+((1-a)*-30)+'px)'});
 document.querySelectorAll('.mn').forEach(e=>{const r=+e.dataset.r,c=+e.dataset.c;e.style.opacity=sm(.8+r*.35+c*.18,1.0+r*.35+c*.18,t)*o});
 const g=sm(2.3,2.7,t)*o,pulse=.65+.35*Math.sin(TAU*t/P*2);
 document.querySelectorAll('.hl').forEach(e=>{const r=+e.dataset.r;e.style.background='rgba(155,229,100,'+((r<2?.5*pulse:0)*g)+')'});
});"""
    return inner_slide(2, 1, "Words become", "<em>numbers.</em>", "A model turns text into a list of numbers called a vector.", card, decor, script, seed=12)


def s3():
    pts = [("cat", 190, 130, "a"), ("kitten", 330, 215, "a"), ("puppy", 160, 290, "a"), ("dog", 320, 345, "a"),
           ("car", 620, 380, "v"), ("truck", 780, 300, "v"), ("bus", 690, 190, "v"), ("banana", 520, 60, "o")]
    inner = ('<svg class="a" width="976" height="560" style="left:0;top:0"><ellipse class="halo" cx="255" cy="235" rx="215" ry="170" fill="rgba(25,195,230,.18)" stroke="#19C3E6" stroke-width="4" stroke-dasharray="12 10"/>'
             '<ellipse class="halo" cx="700" cy="290" rx="200" ry="150" fill="rgba(155,229,100,.25)" stroke="#6FCB3A" stroke-width="4" stroke-dasharray="12 10"/></svg>')
    for i, (w, x, y, k) in enumerate(pts):
        col = {"a": "#19C3E6", "v": "#7BD43E", "o": "#ffffff"}[k]
        inner += (f'<div class="a dot" data-p="{i * .13:.2f}" style="left:{x}px;top:{y}px"><div style="position:absolute;left:-22px;top:-22px;width:44px;height:44px;border-radius:50%;'
                  f'background:radial-gradient(circle at 32% 28%,#fff,{col} 45%,rgba(6,40,77,.35));box-shadow:0 8px 14px rgba(6,60,120,.35)"></div>'
                  f'<div style="position:absolute;left:30px;top:-24px;font-family:OF;font-weight:700;font-size:36px;letter-spacing:-.02em;white-space:nowrap">{w}</div></div>')
    inner += '<div class="cap" style="position:absolute;left:44px;top:480px;width:890px">Closer on the map means closer in meaning. Simplified to 2D.</div>'
    card = glass(52, 568, 976, 560, inner)
    decor = spr("k_lime", 806, 420, 220, 4, 16, 0.2, 4) + spr("k_blue", -70, 1060, 150, 4, 12, 0.7, 4)
    script = """
const dots=[...document.querySelectorAll('.dot')];dots.forEach(e=>{e.__x=e.offsetLeft;e.__y=e.offsetTop});
reg.push(t=>{dots.forEach(e=>{const ph=TAU*(t/P+(+e.dataset.p));e.style.left=(e.__x+Math.cos(ph)*10)+'px';e.style.top=(e.__y+Math.sin(ph)*10)+'px'});
 document.querySelectorAll('.halo').forEach((e,i)=>{e.style.opacity=.75+.25*Math.sin(TAU*(t/P+i*.5))});});"""
    return inner_slide(3, 2, "Similar meaning", "sits <em>close.</em>", "Texts about the same thing end up near each other.", card, decor, script, seed=13)


def s4():
    mag = '<svg width="46" height="46" viewBox="0 0 46 46" fill="none" stroke="#06284D" stroke-width="6" stroke-linecap="round"><circle cx="20" cy="20" r="13"/><path d="M30 30L41 41"/></svg>'
    inner = (f'<div class="a" style="left:32px;top:30px;width:912px;height:100px;border-radius:50px;background:#fff;border:3px solid #BFE9FF;box-shadow:inset 0 4px 10px rgba(6,60,120,.12)"></div>'
             f'<div class="a" style="left:62px;top:52px">{mag}</div>'
             '<div class="a" id="q" style="left:128px;top:52px;font-family:OF;font-weight:700;font-size:46px;letter-spacing:-.02em;white-space:nowrap"></div>'
             '<div class="a" id="cur" style="left:128px;top:52px;width:5px;height:54px;background:#19C3E6"></div>')
    res = [("Budget airfare deals", 91), ("Cheap hotels near me", 54), ("Flight delays today", 38)]
    for i, (t, sc) in enumerate(res):
        y = 160 + i * 124
        bg = "rgba(155,229,100,.55)" if i == 0 else "rgba(255,255,255,.55)"
        inner += (f'<div class="a rs" data-i="{i}" style="left:32px;top:{y}px;width:912px;height:108px;border-radius:30px;background:{bg};border:3px solid rgba(255,255,255,.9)">'
                  f'<div style="position:absolute;left:28px;top:14px;font-family:OF;font-weight:700;font-size:38px;letter-spacing:-.02em">{t}</div>'
                  f'<div style="position:absolute;left:28px;top:68px;width:560px;height:20px;border-radius:10px;background:rgba(6,40,77,.12)"><div class="fillbar" data-s="{sc}" style="height:20px;border-radius:10px;width:0;background:linear-gradient(90deg,#19C3E6,#0A6EBD)"></div></div>'
                  f'<div class="sc mono" data-s="{sc}" style="position:absolute;right:30px;top:30px;font-size:40px">0.00</div></div>')
    inner += ('<div class="a pill" id="tg" style="left:560px;top:176px;height:50px;padding:0 20px;font-size:27px;background:#06284D;color:#fff;border-color:#06284D">no shared words</div>'
              '<div class="cap" style="position:absolute;left:44px;top:536px;width:890px;font-size:29px">Example scores. It matches meaning, not exact words.</div>')
    card = glass(52, 568, 976, 590, inner)
    decor = spr("k_aqua", 810, 400, 230, 4, 16, 0.3, 4) + spr("k_cube_lime", -64, 1075, 140, 4, 12, 0.1, 6)
    script = """
const Q='cheap flights',qe=document.getElementById('q'),cu=document.getElementById('cur');
reg.push(t=>{const o=OUT(t);const n=Math.round(clamp((t-.3)/1.0)*Q.length);qe.textContent=Q.slice(0,n);qe.style.opacity=o;
 cu.style.left=(128+qe.offsetWidth+4)+'px';cu.style.opacity=o*(Math.floor(t*4)%2?.2:1);
 document.querySelectorAll('.rs').forEach(e=>{const i=+e.dataset.i;const a=sm(1.5+i*.25,1.9+i*.25,t)*o;e.style.opacity=a;e.style.transform='translateY('+((1-a)*26)+'px)'});
 document.querySelectorAll('.fillbar').forEach(e=>{const s=+e.dataset.s;e.style.width=(s*clamp((t-1.9)/.9)*1)+'%'});
 document.querySelectorAll('.sc').forEach(e=>{const s=+e.dataset.s;e.textContent=(s/100*clamp((t-1.9)/.9)).toFixed(2)});
 const tg=document.getElementById('tg');tg.style.opacity=sm(2.9,3.2,t)*o;tg.style.transform='scale('+(.9+.1*sm(2.9,3.2,t))+')';});"""
    return inner_slide(4, 3, "Search by", "<em>meaning.</em>", "The query becomes a vector too. Closest vectors win.", card, decor, script, seed=14)


def s5():
    items = [("k_aqua", "RAG chatbots", "Find the right paragraph before the model answers."),
             ("k_lime", "Semantic search", "Match meaning, not exact words."),
             ("k_blue", "Recommendations", "Show items close to what you liked.")]
    inner = ""
    for i, (sp, t, sb) in enumerate(items):
        y = 28 + i * 176
        inner += (f'<div class="a it" data-i="{i}" style="left:28px;top:{y}px;width:920px;height:156px;border-radius:36px;background:rgba(255,255,255,.6);border:3px solid rgba(255,255,255,.95)">'
                  f'<img class="fl" data-a="7" data-p="{i * .3}" data-r="3" src="../../assets/{sp}.png" style="position:absolute;left:22px;top:18px;width:120px;height:120px;filter:drop-shadow(0 10px 8px rgba(4,60,130,.3))">'
                  f'<div style="position:absolute;left:170px;top:26px;font-family:OF;font-weight:700;font-size:46px;letter-spacing:-.03em">{t}</div>'
                  f'<div style="position:absolute;left:170px;top:88px;width:730px;font-family:IS;font-size:31px;line-height:1.2;color:#2a5075">{sb}</div></div>')
    card = glass(52, 568, 976, 560, inner)
    decor = spr("k_cube_aqua", 820, 410, 170, 4, 14, 0.2, 6) + spr("k_white", -66, 1060, 150, 4, 12, 0.6, 4)
    script = """
reg.push(t=>{const o=OUT(t);document.querySelectorAll('.it').forEach(e=>{const i=+e.dataset.i;const a=sm(.3+i*.45,.8+i*.45,t)*o;e.style.opacity=a;e.style.transform='translateX('+((1-a)*90)+'px)'})});"""
    return inner_slide(5, 4, "Where you'll", "see <em>them.</em>", "Most AI search and retrieval runs on embeddings.", card, decor, script, seed=15)


def s6():
    steps = [("1", "Embed your text", "Send it to an embedding model.", ["k_t_openai"]),
             ("2", "Store the vectors", "Qdrant, or Postgres with pgvector.", ["k_t_qdrant", "k_t_postgresql"]),
             ("3", "Search the nearest", "Embed the question, find the closest.", [])]
    inner = '<div class="a" style="left:88px;top:92px;width:8px;height:328px;border-radius:4px;background:rgba(6,40,77,.14)"></div><div class="a" id="prog" style="left:88px;top:92px;width:8px;height:0;border-radius:4px;background:#6FCB3A"></div>'
    for i, (n, t, sb, tiles) in enumerate(steps):
        y = 24 + i * 176
        tl = "".join(f'<img class="fl" data-a="6" data-p="{i * .3 + j * .2}" data-r="3" src="../../assets/{s}.png" style="width:150px;height:150px;margin:-20px 0 -20px {-24 if j else 0}px;filter:drop-shadow(0 10px 8px rgba(4,60,130,.3))">' for j, s in enumerate(tiles))
        if not tiles:
            tl = ('<svg width="96" height="96" viewBox="0 0 46 46" fill="none" stroke="#0A6EBD" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><circle cx="20" cy="20" r="12"/><path d="M29 29L40 40"/></svg>')
        inner += (f'<div class="a st" data-i="{i}" style="left:28px;top:{y}px;width:920px;height:156px;border-radius:36px;background:rgba(255,255,255,.6);border:3px solid rgba(255,255,255,.95)">'
                  f'<div class="bubn" data-i="{i}" style="position:absolute;left:30px;top:36px;width:84px;height:84px;border-radius:50%;background:#fff;border:4px solid #19C3E6;display:flex;align-items:center;justify-content:center;font-family:OF;font-weight:700;font-size:46px;color:#06284D">{n}</div>'
                  f'<div style="position:absolute;left:146px;top:26px;font-family:OF;font-weight:700;font-size:44px;letter-spacing:-.03em">{t}</div>'
                  f'<div style="position:absolute;left:146px;top:88px;width:560px;font-family:IS;font-size:31px;line-height:1.2;color:#2a5075">{sb}</div>'
                  f'<div style="position:absolute;right:30px;top:22px;height:110px;display:flex;align-items:center">{tl}</div></div>')
    card = glass(52, 568, 976, 560, inner)
    decor = spr("k_lime", 826, 410, 190, 4, 14, 0.4, 4) + spr("k_cube_aqua", -64, 1075, 140, 4, 12, 0.8, 6)
    script = """
reg.push(t=>{const o=OUT(t);
 document.querySelectorAll('.st').forEach(e=>{const i=+e.dataset.i;const a=sm(.25+i*.7,.65+i*.7,t);const pop=1+.04*Math.sin(Math.PI*clamp((t-(.25+i*.7))/.5));
  e.style.opacity=(.55+.45*a)*Math.max(o,0.0)+(1-o)*0;e.style.transform='scale('+pop+')'});
 document.querySelectorAll('.bubn').forEach(e=>{const i=+e.dataset.i;const a=sm(.35+i*.7,.65+i*.7,t)*o;
  e.style.background='rgb('+(255-a*(255-155))+','+(255-a*(255-229))+','+(255-a*(255-100))+')';e.style.borderColor=a>.5?'#6FCB3A':'#19C3E6'});
 document.getElementById('prog').style.height=(328*clamp((t-.4)/1.8)*o)+'px';});"""
    return inner_slide(6, 5, "Try it in", "three <em>steps.</em>", "No heavy setup. Start with a few paragraphs.", card, decor, script, last=True, seed=16)


SLIDES = [s1, s2, s3, s4, s5, s6]

CAPTURE_JS = r"""
const {chromium}=require('playwright');
(async()=>{const jobs=JSON.parse(process.argv[1]);const fps=+process.argv[2],dur=+process.argv[3],still=+process.argv[4],doVideo=process.argv[5]==='1';
const b=await chromium.launch();
for(const j of jobs){const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
 p.on('pageerror',e=>console.log('PAGEERR',j.html,e.message));
 await p.goto('file://'+j.html);await p.waitForFunction('window.__ready===true',null,{timeout:60000});
 await p.evaluate(t=>window.seek(t),still);await p.screenshot({path:j.png});
 if(doVideo){const n=Math.round(fps*dur);for(let i=0;i<n;i++){await p.evaluate(t=>window.seek(t),i/fps);
  await p.screenshot({path:j.frames+'/f'+String(i).padStart(3,'0')+'.jpg',type:'jpeg',quality:93});}}
 await p.close();console.log('done',j.html);}
await b.close();})();
"""


def main():
    global LOGOS
    E.LOGOS = LOGOS = E.load_logos()
    if "--no3d" not in sys.argv:
        render_assets()
    video = "--stills" not in sys.argv
    work = HERE / SLUG / "work"; out = ROOT / "media/upload_ready/carousels" / SLUG
    work.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
    jobs = []
    for i, fn in enumerate(SLIDES, 1):
        h = work / f"s{i}.html"; h.write_text(fn(), encoding="utf-8")
        fr = work / f"frames{i}"
        if video:
            shutil.rmtree(fr, ignore_errors=True); fr.mkdir()
        jobs.append(dict(html=str(h), png=str(out / f"slide-{i:02d}.png"), frames=str(fr)))
    r = subprocess.run(["node", "-e", CAPTURE_JS, json.dumps(jobs), str(FPS), str(DUR), str(STILL_T), "1" if video else "0"], capture_output=True, text=True)
    print(r.stdout[-600:])
    if r.returncode or "PAGEERR" in r.stdout:
        sys.exit(r.stderr[-2000:])
    if video:
        for i in range(1, TOTAL + 1):
            fr = work / f"frames{i}"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(fr / "f%03d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                            "-crf", "18", "-preset", "medium", "-movflags", "+faststart", str(out / f"slide-{i:02d}.mp4")], check=True)
            shutil.rmtree(fr, ignore_errors=True)
        print("encoded", TOTAL)


if __name__ == "__main__":
    main()
