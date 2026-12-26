"""Carousel L: "5 parts of a good prompt" (slug good_prompt_parts). Animated (MP4 per slide), no hashtags.

Look: claymorphism bakery. Dark chocolate-brown page, soft matte clay bricks in candy colours (pink, mint, peach,
butter, sky) that drop and squash into a stack, cream paper cards with soft clay shadows, drifting sprinkles, a prompt
that is built part by part (the new part types in while its brick drops). Young Serif headlines, Instrument Sans body,
Red Hat Mono labels. Different from A..K.

Animation: deterministic window.seek(t) timeline, 4 s seamless loop; frames captured with Playwright, MP4 via ffmpeg.
Rules: no date, no issue number, no hashtags, handle on every slide.

Reuses K's runtime/capture and E's 3D page (patched here to a matte clay material).
Setup: cd media/carousels && npm i three opentype.js simple-icons @lobehub/icons-static-svg ; ffmpeg on PATH
       fonts in media/carousels/fonts: YoungSerif-Regular, InstrumentSans-Regular/Bold, RedHatMono-Bold
Usage (repo root): NODE_PATH=$(npm root -g) python3 media/carousels/build_carousel_l.py [--no3d] [--stills]
Output: media/upload_ready/carousels/good_prompt_parts/slide-0N.mp4 and slide-0N.png
"""
import json, random, shutil, subprocess, sys, threading, http.server, socketserver, functools
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_carousel_e as E
import build_carousel_k as K

HERE, ROOT = E.HERE, E.ROOT
SLUG = "good_prompt_parts"
HANDLE = "@chainofthoughts.ai"
TOTAL = 6
PORT = 8775
FPS, DUR, STILL_T = K.FPS, K.DUR, K.STILL_T
CREAM, CHOC, INKB = "#FFF4E2", "#2E1B14", "#2E1B14"
COL = {"pink": "#FF9EBB", "mint": "#8FE3C0", "peach": "#FFB88A", "butter": "#FFE07A", "sky": "#9CCBFF"}
PARTS = [("pink", "Role", "You are a senior code reviewer."),
         ("mint", "Task", "Review this pull request for bugs."),
         ("peach", "Context", "The team is new to Python."),
         ("butter", "Format", "Reply as a bullet list, five items at most."),
         ("sky", "Example", "Example: Line 12 is missing a null check.")]


# ------------------------------------------------------------------------------------------------ 3D clay sprites
OLD_MAT = "roughness: m === 'white' ? 0.16 : 0.2, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.04, reflectivity: 0.7"
NEW_MAT = "roughness: 0.82, metalness: 0, clearcoat: 0.22, clearcoatRoughness: 0.65, reflectivity: 0.15"
assert OLD_MAT in E.GL_JS
GL_JS = E.GL_JS.replace(OLD_MAT, NEW_MAT)
GL_HTML = E.GL_HTML.replace("/3d/tiles.js", "/3d/clay.js")
R3D_JS = E.R3D_JS.replace("/3d/tiles.html", "/3d/clay.html")
RIM = [{"c": "#fff1e0", "d": [6, 5, -4], "i": 2.4}, {"c": "#ffc9a8", "d": [-6, -2, -5], "i": 1.8}]


def brick(c):
    return dict(w=320, h=320, cam=[0, 0, 13], rim=RIM, env=.75,
                items=[dict(kind="cube", m=c, w=5.2, h=1.9, d=3.0, rad=.85, p=[0, 0, 0], rot=[0.42, -0.1, 0.03])])


def blob(c):
    return dict(w=320, h=320, cam=[0, 0, 13], rim=RIM, env=.75, items=[dict(kind="sphere", r=2.3, m=c, p=[0, 0, 0])])


def assets():
    A = {f"l_brick_{k}": brick(v) for k, v in COL.items()}
    A.update({f"l_blob_{k}": blob(COL[k]) for k in ("pink", "mint", "butter", "peach")})
    return A


def render_assets():
    (HERE / "3d").mkdir(exist_ok=True); (HERE / "assets").mkdir(exist_ok=True)
    (HERE / "3d/clay.html").write_text(GL_HTML); (HERE / "3d/clay.js").write_text(GL_JS)
    jobs = [dict(out=str(HERE / "assets" / f"{n}.png"), spec=s) for n, s in assets().items()]

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k): pass
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=str(HERE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    r = subprocess.run(["node", "-e", R3D_JS, json.dumps(jobs), str(PORT)], capture_output=True, text=True)
    srv.shutdown()
    if r.returncode or "PAGEERR" in r.stdout:
        sys.exit(r.stdout[-1500:] + r.stderr[-1500:])


# ------------------------------------------------------------------------------------------------ page chrome
CSS = """
@font-face{font-family:YS;src:url(../../fonts/YoungSerif-Regular.ttf)}
@font-face{font-family:IS;src:url(../../fonts/InstrumentSans-Regular.ttf);font-weight:400}
@font-face{font-family:ISB;src:url(../../fonts/InstrumentSans-Bold.ttf);font-weight:700}
@font-face{font-family:RM;src:url(../../fonts/RedHatMono-Bold.ttf);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#2E1B14}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;color:#FFF1DC;font-family:IS;background:#2E1B14}
.a{position:absolute}
.lab{font-family:RM;font-weight:700;font-size:22px;letter-spacing:.18em;text-transform:uppercase;color:#FFF1DC}
.hd{position:absolute;left:52px;width:976px;z-index:6}
.l{font-family:YS;line-height:1.0;white-space:nowrap;letter-spacing:-.02em;color:#FFF1DC}
.l em{font-style:normal;color:#FF9EBB}
.sub{position:absolute;left:54px;width:730px;font-family:IS;font-size:37px;line-height:1.24;color:#E9D3BC;letter-spacing:-.01em;z-index:6}
.card{position:absolute;left:52px;width:976px;border-radius:52px;background:#FFF4E2;color:#2E1B14;z-index:3;
 box-shadow:0 22px 0 rgba(0,0,0,.38),inset 0 10px 0 rgba(255,255,255,.85),inset 0 -12px 0 rgba(120,70,30,.10)}
.pl{position:absolute;left:44px;top:40px;width:620px;display:flex;flex-direction:column;gap:14px;z-index:4}
.pt{font-family:IS;font-size:34px;line-height:1.28;letter-spacing:-.012em;color:#2E1B14}
.pt span.hl{padding:2px 8px;border-radius:12px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.spr{position:absolute;pointer-events:none;filter:drop-shadow(0 18px 12px rgba(0,0,0,.45))}
.brk{position:absolute;z-index:5;width:340px;height:340px;filter:drop-shadow(0 16px 10px rgba(0,0,0,.4))}
.brk img{width:100%;height:100%;display:block}
.brk b{position:absolute;left:0;right:0;top:136px;text-align:center;font-family:YS;font-weight:400;font-size:40px;color:#2E1B14;letter-spacing:-.01em;transform:rotate(-1.5deg)}
.sp{position:absolute;border-radius:8px;z-index:2}
.swipe{position:absolute;left:52px;right:52px;top:1196px;display:flex;justify-content:space-between;align-items:center;z-index:7}
.foot{position:absolute;left:52px;right:52px;top:1282px;display:flex;justify-content:space-between;color:#c9ac95;z-index:7}
.save{display:flex;align-items:center;gap:14px;height:68px;padding:0 34px;border-radius:34px;background:#FF9EBB;color:#2E1B14;font-family:YS;font-size:32px;box-shadow:0 8px 0 rgba(0,0,0,.4),inset 0 4px 0 rgba(255,255,255,.55)}
"""

RUNTIME = K.RUNTIME + """
document.querySelectorAll('.sp').forEach(e=>{const s=+e.dataset.s,v=+e.dataset.v,ph=+e.dataset.p,r=+e.dataset.r;
 reg.push(t=>{const u=t/P*v+ph;const y=-s+frac(u)*(H+2*s);e.style.transform='translate('+(Math.sin(TAU*u)*22)+'px,'+y+'px) rotate('+(ph*360+t/P*360*r)+'deg)'})});
const drop=(t,ts)=>{const u=clamp((t-ts)/.5);let y=-(1-u*u)*640;let sy=1,sx=1;
 if(t>ts+.5){const v=clamp((t-ts-.5)/.4);y=-Math.sin(Math.PI*v)*46*(1-v);const q=Math.sin(Math.PI*clamp(v*1.6));sy=1-.16*q*(1-v);sx=1+.07*q*(1-v)}
 return {y:y,sx:sx,sy:sy,a:clamp((t-ts)/.08)}};
"""

FIT_JS = K.FIT_JS


def sprinkles(seed):
    r = random.Random(seed)
    cols = list(COL.values())
    out = ""
    for i in range(18):
        w, h = r.choice([(34, 12), (40, 13), (28, 10)])
        out += (f'<div class="sp" data-s="{h + 30}" data-v="{r.choice([1, 1, 1, 2])}" data-p="{r.random():.3f}" data-r="{r.choice([1, 2, -1])}" '
                f'style="left:{r.randint(10, 1040)}px;top:0;width:{w}px;height:{h}px;background:{r.choice(cols)};opacity:{r.uniform(.3, .6):.2f}"></div>')
    return out


def spr(name, x, y, w, z=4, a=12, p=0.0, r=3, k=1):
    return (f'<div class="spr" style="left:{x}px;top:{y}px;width:{w}px;height:{w}px;z-index:{z}"><img class="fl" data-a="{a}" data-p="{p}" data-r="{r}" data-k="{k}" '
            f'src="../../assets/{name}.png" style="width:100%;height:100%;display:block"></div>')


ARROW = ('<svg class="arr" width="150" height="34" viewBox="0 0 150 34" fill="none" stroke="#FF9EBB" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">'
         '<path d="M3 17H145M124 3L145 17L124 31"/></svg>')
BOOK = '<svg width="26" height="32" viewBox="0 0 34 40" fill="currentColor"><path d="M5 2H29V38L17 28L5 38Z"/></svg>'


def shell(n, body, script, *, last=False, cover=False, seed=1):
    meta = (f'<div class="a lab" style="left:52px;top:46px;z-index:7">Prompting</div>'
            f'<div class="a lab" style="right:52px;top:46px;z-index:7;color:#FFB88A">AI basics</div>')
    if cover:
        meta += f'<div class="a lab" style="left:0;right:0;top:92px;text-align:center;z-index:7;color:#c9ac95">{HANDLE}</div>'
    right = f'<div class="save">{BOOK} Save</div>' if last else ARROW
    swipe = f'<div class="swipe"><span class="lab" style="color:#FF9EBB">{"Save for later" if last else "Swipe"}</span>{right}</div>'
    foot = f'<div class="foot lab" style="font-size:21px"><span>{HANDLE}</span><span>{n:02d} / {TOTAL:02d}</span></div>'
    glow = ('<div class="a" style="inset:0;background:radial-gradient(circle at 15% 8%,rgba(255,158,187,.20),transparent 45%),'
            'radial-gradient(circle at 92% 70%,rgba(255,224,122,.14),transparent 50%)"></div>')
    fit = FIT_JS.replace("%STILL%", str(STILL_T))
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="s">{glow}{sprinkles(seed)}{meta}{body}{swipe}{foot}</div>'
            f'<script>{RUNTIME}{script}{fit}</script>')


def head(l1, l2, top, cap):
    return (f'<div class="hd" style="top:{top}px"><div class="l" data-fit="960" data-cap="{cap}">{l1}</div>'
            f'<div class="l" data-fit="960" data-cap="{cap}">{l2}</div></div>')


def brk(i, x, y, w, label, cls=""):
    return (f'<div class="brk {cls}" id="b{i}" data-i="{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{w}px">'
            f'<img src="../../assets/l_brick_{PARTS[i][0]}.png"><b style="top:{w * .40:.0f}px;font-size:{w * .118:.0f}px">{label}</b></div>')


# ------------------------------------------------------------------------------------------------ slides
def s1():
    w = 430
    cx, base = 540, 1100
    pitch = 114
    stack = ""
    for i, (c, name, _) in enumerate(PARTS):
        x = cx - w // 2 + (-14 if i % 2 else 14)
        y = base - w // 2 - i * pitch
        stack += brk(i, x, y, w, name)
    body = head("5 parts of", "a <em>good prompt.</em>", 150, 160)
    body += '<div class="sub" style="top:466px;width:900px">Build one block at a time.</div>' + stack
    body += spr("l_blob_pink", -50, 760, 220, 4, 14, .1, 4) + spr("l_blob_butter", 850, 700, 210, 4, 14, .5, 4) + spr("l_blob_mint", 880, 1020, 170, 4, 12, .8, 4)
    script = """
const bs=[...document.querySelectorAll('.brk')];bs.forEach(e=>{e.__r=(+e.dataset.i%2?-2.2:2.2)});
reg.push(t=>{bs.forEach(e=>{const i=+e.dataset.i;const d=drop(t,.2+i*.5);const o=OUT(t);
 e.style.opacity=d.a*o;e.style.transform='translateY('+(d.y+(1-o)*40)+'px) rotate('+e.__r+'deg) scale('+(d.sx*(.9+.1*o))+','+(d.sy*(.9+.1*o))+')'})});"""
    return shell(1, body, script, cover=True, seed=21)


def inner(n, l1, l2, sub, last=False):
    k = n - 2  # index of the new part
    lines = ""
    for i in range(k + 1):
        c, name, text = PARTS[i]
        lines += f'<div class="pt" data-i="{i}"><span class="hl" style="background:{COL[c]}">{text}</span></div>'
    card = (f'<div class="card" style="top:566px;height:560px"><div class="pl" id="pl">{lines}</div></div>')
    # brick stack on the right
    w = 300
    stack = ""
    for i in range(k + 1):
        x = 1028 - w + 14 - 20 + (-10 if i % 2 else 8)
        y = 1075 - w // 2 - i * 88
        stack += brk(i, x, y, w, PARTS[i][1], "st")
    body = head(l1, l2, 132, 150) + f'<div class="sub" style="top:478px">{sub}</div>' + card + stack
    body += spr("l_blob_pink" if k % 2 else "l_blob_mint", 830, 380, 190, 4, 14, .2, 4)
    script = ("const K_NEW=%d;" % k) + """
const pts=[...document.querySelectorAll('.pt')];const full=pts.map(e=>e.querySelector('.hl').textContent);
const sts=[...document.querySelectorAll('.brk')];
reg.push(t=>{const o=OUT(t);
 pts.forEach((e,i)=>{const h=e.querySelector('.hl');if(i<K_NEW){h.textContent=full[i];e.style.opacity=1}
  else{const n=Math.round(clamp((t-.6)/1.5)*full[i].length);h.textContent=full[i].slice(0,n)||'\\u00a0';e.style.opacity=o;h.style.opacity=o}});
 sts.forEach(e=>{const i=+e.dataset.i;if(i<K_NEW){e.style.transform='rotate('+(i%2?-2:2)+'deg)';e.style.opacity=1}
  else{const d=drop(t,.15);const o2=OUT(t);e.style.opacity=d.a*o2;e.style.transform='translateY('+(d.y+(1-o2)*30)+'px) rotate('+(i%2?-2:2)+'deg) scale('+d.sx+','+d.sy+')'}});
});"""
    return shell(n, body, script, last=last, seed=20 + n)


def s2(): return inner(2, "Give it", "a <em>role.</em>", "Tell the model who it should be.")
def s3(): return inner(3, "State the", "<em>task.</em>", "Say exactly what to do, with a verb.")
def s4(): return inner(4, "Add the", "<em>context.</em>", "Who it's for, and why it matters.")
def s5(): return inner(5, "Set the", "<em>format.</em>", "Say what the answer should look like.")
def s6(): return inner(6, "Show an", "<em>example.</em>", "One sample beats a paragraph of rules.", last=True)


SLIDES = [s1, s2, s3, s4, s5, s6]


def main():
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
    r = subprocess.run(["node", "-e", K.CAPTURE_JS, json.dumps(jobs), str(FPS), str(DUR), str(STILL_T), "1" if video else "0"], capture_output=True, text=True)
    print(r.stdout[-400:])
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
