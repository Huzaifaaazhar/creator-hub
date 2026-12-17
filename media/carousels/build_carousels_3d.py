"""Instagram carousels in the "glossy 3D + app widgets" style (see mds/carousels/instagram-carousels.md, section 0).

  A  ai_job_titles      navy / electric blue / orange / lime
  B  ai_resume_numbers  plum / magenta / cyan / tangerine

Pipeline: three.js renders the 3D hero objects (transparent PNG, headless Chromium + SwiftShader),
HTML/CSS lays out widgets, type and grain, Chromium screenshots each slide at 1080x1350.

One-time setup (repo root):  cd media/carousels && npm i three opentype.js
Usage (repo root):           python3 media/carousels/build_carousels_3d.py [a|b] [--no3d]
Output: media/upload_ready/carousels/<slug>/slide-01.png ...   (scratch: media/carousels/<slug>/work/)
"""
import json, math, subprocess, sys, threading, http.server, socketserver, functools
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATE = "Dec. 17, 2026"
HANDLE = "@chainofthoughts.ai"
PORT = 8765

# ---------------------------------------------------------------------------------------------- 3D assets
RIM_A = [{"c": "#3a5bff", "d": [-6, 2, -5], "i": 8}, {"c": "#ff6a2b", "d": [6, -2, -5], "i": 7}]
RIM_B = [{"c": "#22E5D3", "d": [6, 2, -5], "i": 8}, {"c": "#FF2D87", "d": [-6, -2, -5], "i": 7}]
NAVY = "#0B1030"
TILE_COLS = ["#FF4B1F", "#C6F000", "#F3EFE6", "#FFB000", "#FF7AD0"]
TILE_GLYPH = ["circle", "quarter", "square", "half", "triangle"]


def proj(x, y, spec):
    """world (x,y) on the z=0 plane -> pixel in the rendered image"""
    d = spec["cam"][2]; fov = math.radians(spec.get("fov", 28))
    k = spec["h"] / (2 * d * math.tan(fov / 2))
    return spec["w"] / 2 + x * k, spec["h"] / 2 - y * k


ASSETS = {
    "a_fan": dict(w=1500, h=900, cam=[0, 0.4, 15.5], env=0.45, rim=RIM_A, items=[
        dict(kind="tile", c=TILE_COLS[0], glyph="circle", p=[-5.3, -1.0, -1.6], rot=[0.1, 0.55, 0.16], s=1.05),
        dict(kind="tile", c=TILE_COLS[1], glyph="quarter", p=[-2.7, 0.2, -0.6], rot=[0.1, 0.32, 0.08], s=1.1),
        dict(kind="tile", c=TILE_COLS[2], glyph="square", gc="#2338FF", p=[0, 0.9, 0.6], rot=[0.12, 0, 0], s=1.3),
        dict(kind="tile", c=TILE_COLS[3], glyph="half", p=[2.7, 0.2, -0.6], rot=[0.1, -0.32, -0.08], s=1.1),
        dict(kind="tile", c=TILE_COLS[4], glyph="triangle", p=[5.3, -1.0, -1.6], rot=[0.1, -0.55, -0.16], s=1.05)]),
    "a_spheres": dict(w=800, h=800, cam=[0, 0, 16], env=0.45, rim=RIM_A, items=[
        dict(kind="sphere", c="#2F6BFF", r=2.1, p=[-1.2, 0.6, 0]), dict(kind="sphere", c="#FF6A1F", r=1.35, p=[2.3, -1.4, 0.6]),
        dict(kind="sphere", c="#FF6A1F", r=0.8, p=[-3.2, -2.4, 0.5])]),
    "a_tower": dict(w=900, h=1000, cam=[3, 1.5, 21], env=0.45, rim=RIM_A, items=[
        dict(kind="cube", c="#FF4B1F", w=3.4, h=1.5, d=3.4, p=[0, -3.2, 0], rot=[0, 0.3, 0]),
        dict(kind="cube", c="#C6F000", w=3.0, h=1.5, d=3.0, p=[0.1, -1.6, 0], rot=[0, -0.2, 0]),
        dict(kind="cube", c="#2F6BFF", w=2.6, h=1.5, d=2.6, p=[-0.1, 0, 0], rot=[0, 0.4, 0]),
        dict(kind="cube", c="#FFB000", w=2.2, h=1.5, d=2.2, p=[0.15, 1.6, 0], rot=[0, -0.3, 0]),
        dict(kind="cube", c="#FF7AD0", w=1.8, h=1.5, d=1.8, p=[0, 3.2, 0], rot=[0, 0.2, 0])]),
    "a_bookmark": dict(w=700, h=700, cam=[0, 0, 11], env=0.45, rim=RIM_A, items=[
        dict(kind="tile", c="#C6F000", glyph="bookmark", gc=NAVY, p=[0, 0, 0], rot=[0.25, -0.45, 0.14], s=1.5)]),
    "b_95": dict(w=1500, h=800, cam=[0, 0, 17], env=0.45, rim=RIM_B, items=[
        dict(kind="text", text="95%", c="#FF1F7A", p=[0, 0, 0], rot=[0.14, -0.3, 0.04], size=4.4)]),
    "b_q": dict(w=600, h=800, cam=[0, 0, 15], env=0.45, rim=RIM_B, items=[
        dict(kind="text", text="?", c="#22E5D3", p=[0, 0, 0], rot=[0.12, -0.4, 0.1], size=7.6)]),
    "b_pct": dict(w=800, h=800, cam=[0, 0, 15], env=0.45, rim=RIM_B, items=[
        dict(kind="text", text="%", c="#22E5D3", p=[0, 0, 0], rot=[0.1, -0.4, 0.1], size=6.4)]),
    "b_xyz": dict(w=1100, h=620, cam=[0, 0, 15], env=0.45, rim=RIM_B, items=[
        dict(kind="sphere", c="#FF1F7A", r=2.1, p=[-3.3, 0, 0]), dict(kind="sphere", c="#22E5D3", r=2.1, p=[0, 0, 0.4]),
        dict(kind="sphere", c="#FF8A1F", r=2.1, p=[3.3, 0, 0])]),
    "b_check": dict(w=700, h=700, cam=[0, 0, 11], env=0.45, rim=RIM_B, items=[
        dict(kind="tile", c="#22E5D3", glyph="check", gc=NAVY, p=[0, 0, 0], rot=[0.25, -0.4, 0.14], s=1.5)]),
    "b_bookmark": dict(w=700, h=700, cam=[0, 0, 11], env=0.45, rim=RIM_B, items=[
        dict(kind="tile", c="#FF1F7A", glyph="bookmark", gc="#FFF4E6", p=[0, 0, 0], rot=[0.25, -0.45, 0.14], s=1.5)]),
}

R3D_JS = r"""
const {chromium}=require('playwright');
(async()=>{const jobs=JSON.parse(process.argv[1]);const port=process.argv[2];
const b=await chromium.launch({args:['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']});
for(const j of jobs){const p=await b.newPage({viewport:{width:j.spec.w,height:j.spec.h},deviceScaleFactor:1});
p.on('pageerror',e=>console.log('PAGEERR',e.message));
await p.goto(`http://localhost:${port}/3d/scene.html?${encodeURIComponent(JSON.stringify(j.spec))}`);
await p.waitForFunction('window.__done===true',null,{timeout:120000});
await p.screenshot({path:j.out,omitBackground:true});await p.close();}
await b.close()})();
"""
SHOT_JS = r"""
const {chromium}=require('playwright');
(async()=>{const jobs=JSON.parse(process.argv[1]);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
for(const j of jobs){await p.goto('file://'+j.html);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:j.png});}
await b.close();})();
"""


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(HERE))
    h.log_message = lambda *a, **k: None
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k): pass
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=str(HERE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def render_assets(names):
    out = HERE / "assets"; out.mkdir(exist_ok=True)
    jobs = [dict(out=str(out / f"{n}.png"), spec=ASSETS[n]) for n in names]
    srv = serve()
    r = subprocess.run(["node", "-e", R3D_JS, json.dumps(jobs), str(PORT)], capture_output=True, text=True)
    srv.shutdown()
    if r.returncode or "PAGEERR" in r.stdout:
        sys.exit(r.stdout[-1500:] + r.stderr[-1500:])


# ---------------------------------------------------------------------------------------------- shared CSS
CSS = """
@font-face{font-family:BG;src:url(../../fonts/BricolageGrotesque-Bold-flat.ttf);font-weight:700}
@font-face{font-family:BS;src:url(../../fonts/BigShoulders-Bold-flat.ttf);font-weight:700}
@font-face{font-family:GM;src:url(../../fonts/GeistMono-Bold.ttf);font-weight:700}
@font-face{font-family:IS;src:url(../../fonts/InstrumentSans-Regular.ttf);font-weight:400}
@font-face{font-family:ISB;src:url(../../fonts/InstrumentSans-Bold.ttf);font-weight:700}
@font-face{font-family:SF;src:url(../../fonts/InstrumentSerif-Regular.ttf)}
@font-face{font-family:SFI;src:url(../../fonts/InstrumentSerif-Italic.ttf)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#000}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;color:#F4EEE3;font-family:IS}
.a{position:absolute}
.h{position:absolute;left:56px;top:846px;font-family:BG;font-weight:700;font-size:104px;line-height:.97;letter-spacing:-.046em;-webkit-text-stroke:1.5px currentColor;white-space:nowrap}
.sub{position:absolute;left:56px;font-family:IS;font-size:46px;line-height:1.14;letter-spacing:-.02em;color:rgba(244,238,227,.82);white-space:nowrap}
.swipe{position:absolute;left:56px;right:56px;top:1192px;display:flex;justify-content:space-between;align-items:center;font-family:BG;font-weight:700;font-size:44px;letter-spacing:-.03em}
.foot{position:absolute;left:56px;right:56px;top:1270px;border-top:2px solid rgba(244,238,227,.28);padding-top:14px;display:flex;justify-content:space-between;font-size:32px;color:rgba(244,238,227,.78);letter-spacing:.01em}
.pill{position:absolute;top:44px;height:64px;padding:0 28px;border-radius:40px;background:rgba(0,0,0,.42);display:flex;align-items:center;font-family:ISB;font-weight:700;font-size:34px;letter-spacing:-.01em}
.top{position:absolute;top:56px;font-family:GM;font-weight:700;font-size:32px;letter-spacing:.06em;text-transform:uppercase}
.glass{background:linear-gradient(160deg,rgba(255,255,255,.16),rgba(255,255,255,.05));border:2px solid rgba(255,255,255,.24);border-radius:44px;box-shadow:0 40px 90px rgba(0,0,0,.5),inset 0 1.5px 0 rgba(255,255,255,.4)}
.paper{background:#F6F0E4;color:#14122B;border-radius:40px;box-shadow:0 40px 90px rgba(0,0,0,.55)}
.chip{display:inline-flex;align-items:center;height:56px;padding:0 24px;border-radius:30px;font-family:ISB;font-weight:700;font-size:34px;letter-spacing:-.01em;white-space:nowrap}
.m{border-radius:10px;padding:0 8px;font-family:ISB;font-weight:700}
.grain{position:absolute;inset:0;mix-blend-mode:overlay;opacity:.5;pointer-events:none}
.vig{position:absolute;inset:0;background:radial-gradient(120% 90% at 50% 45%,transparent 55%,rgba(0,0,0,.55) 100%);pointer-events:none}
img.h3{position:absolute;filter:drop-shadow(0 30px 40px rgba(0,0,0,.45))}
"""

GRAIN = ('<svg class="grain" width="1080" height="1350"><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" seed="4"/>'
         '<feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1350" filter="url(#gr)"/></svg><div class="vig"></div>')

STAR = '<path d="M0,-1 C.07,-.12 .12,-.07 1,0 C.12,.07 .07,.12 0,1 C-.07,.12 -.12,.07 -1,0 C-.12,-.07 -.07,-.12 0,-1Z"/>'


def sparkles(pts, color="#fff"):
    s = ""
    for x, y, r in pts:
        s += (f'<svg class="a" style="left:{x-r}px;top:{y-r}px;filter:drop-shadow(0 0 {r/3:.0f}px {color})" width="{2*r}" height="{2*r}" viewBox="-1 -1 2 2" fill="{color}">{STAR}</svg>')
    return s


def bg(theme):
    return (f"background:radial-gradient(900px 760px at 8% 6%,{theme['g1']} 0%,transparent 62%),"
            f"radial-gradient(1000px 900px at 100% 78%,{theme['g2']} 0%,transparent 60%),{theme['base']}")


def img(name, x, y, w, extra=""):
    return f'<img class="h3" src="../../assets/{name}.png" style="left:{x}px;top:{y}px;width:{w}px;{extra}">'


def doc(theme, inner):
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="s" style="{bg(theme)}">{inner}{GRAIN}</div>')


ARROW = '<svg width="150" height="34" viewBox="0 0 150 34" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2 17H146M130 3L146 17L130 31"/></svg>'
BOOK = '<svg width="34" height="40" viewBox="0 0 34 40" fill="currentColor"><path d="M5 2H29V38L17 28L5 38Z"/></svg>'


def inner_slide(theme, n, total, tag, hl_html, sub, teaser, hero, issue="Nº 01", date=DATE, sub_top=None, last=False):
    """standard content slide: hero zone on top, heavy headline, subhead, swipe row, footer"""
    st = sub_top or 1066
    cta = (f'<div class="swipe"><span style="color:{theme["hl"]}">{teaser}</span><span style="display:flex;align-items:center;gap:16px;'
           f'height:64px;padding:0 28px;border-radius:40px;background:{theme["hl"]};color:{theme["ink"]};font-size:36px">{BOOK} Save</span></div>') if last else \
          f'<div class="swipe"><span>{teaser}</span><span style="color:{theme["hl"]}">{ARROW}</span></div>'
    return doc(theme, hero
               + f'<div class="top" style="left:56px;color:{theme["hl"]}">{tag}</div><div class="top" style="right:56px;color:rgba(244,238,227,.8)">{date}</div>'
               + f'<div class="h" style="color:#F4EEE3">{hl_html}</div><div class="sub" style="top:{st}px">{sub}</div>' + cta
               + f'<div class="foot"><span>{issue}  ·  {HANDLE}</span><span>{n:02d} / {total:02d}</span></div>')


def hl(theme, t):
    return f'<span style="color:{theme["hl"]}">{t}</span>'


# ---------------------------------------------------------------------------------------------- theme A
TA = dict(base="#070A1E", g1="rgba(46,91,255,.55)", g2="rgba(255,106,43,.42)", hl="#FF7A3D", ink="#0B1030", c1="#C6F000")


def shapes_svg(kind, c="#0B1030", s=40):
    p = {"circle": '<circle cx="20" cy="20" r="11"/>', "quarter": '<path d="M9 31V9A22 22 0 0 1 31 31Z"/>', "square": '<rect x="9" y="9" width="22" height="22"/>',
         "half": '<path d="M7 27A13 13 0 0 1 33 27Z"/>', "triangle": '<path d="M7 30L20 8L33 30Z"/>'}[kind]
    return f'<svg width="{s}" height="{s}" viewBox="0 0 40 40" fill="{c}">{p}</svg>'


def a1():
    t = TA
    inner = (sparkles([(130, 760, 20), (950, 640, 26), (890, 420, 14), (300, 560, 12), (700, 1010, 14)], "#9db4ff")
             + f'<div class="a" style="left:60px;top:960px;width:960px;height:120px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,122,61,.5),transparent);filter:blur(30px)"></div>'
             + img("a_fan", -6, 380, 1092)
             + f'<div class="top" style="left:56px;color:#FF7A3D">AI JOBS</div><div class="a" style="left:0;right:0;top:46px;text-align:center;font-family:ISB;font-weight:700;font-size:34px;color:#F4EEE3;letter-spacing:-.01em;height:64px;line-height:64px">{HANDLE}</div>'
             + f'<div class="pill" style="right:44px">1/6</div>'
             + '<div class="a" style="left:0;right:0;top:130px;text-align:center;font-family:SF;font-size:116px;line-height:.98;letter-spacing:-.025em;color:#F4EEE3">'
               'Same AI job.<br><span style="font-family:SFI;color:#FF7A3D">Five different titles.</span></div>'
             + '<div class="a" style="left:60px;top:1150px;font-family:ISB;font-weight:700;font-size:58px;letter-spacing:-.03em">Search these 5</div>'
             + '<div class="a" style="left:60px;top:1222px;font-family:ISB;font-weight:700;font-size:34px;color:#FF7A3D">(AI automation titles)</div>'
             + f'<div class="a" style="right:60px;top:1138px;width:118px;height:118px;border-radius:50%;background:#F4EEE3;color:#0B1030;display:flex;align-items:center;justify-content:center"><svg width="64" height="24" viewBox="0 0 64 24" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12H60M48 2L60 12L48 22"/></svg></div>')
    return doc(t, inner)


def a2():
    t = TA
    rows = ["AI Automation<br>Engineer", "Workflow<br>Specialist", "Data Automation<br>Engineer", "AI Integration<br>Specialist", "Business Process<br>Automation Specialist"]
    flat = ["AI Automation Engineer", "Workflow Specialist", "Data Automation Engineer", "AI Integration Specialist", "Business Process Automation Specialist"]
    r = ""
    for i, ttl in enumerate(flat):
        y = 258 + i * 118
        r += (f'<div class="a" style="left:76px;top:{y}px;width:928px;height:104px;border-radius:30px;background:rgba(255,255,255,.07);border:1.5px solid rgba(255,255,255,.12);display:flex;align-items:center;padding:0 22px;gap:22px">'
              f'<div style="width:68px;height:68px;border-radius:20px;background:{TILE_COLS[i]};display:flex;align-items:center;justify-content:center;box-shadow:inset 0 3px 0 rgba(255,255,255,.55),0 8px 18px rgba(0,0,0,.35)">{shapes_svg(TILE_GLYPH[i], "#0B1030", 44)}</div>'
              f'<div style="font-family:ISB;font-weight:700;font-size:35px;letter-spacing:-.02em;flex:1;white-space:nowrap">{ttl}</div>'
              f'<div class="chip" style="height:46px;font-size:30px;background:{TILE_COLS[i]};color:#0B1030;opacity:.95">{i+1}</div></div>')
    hero = (sparkles([(130, 160, 16), (990, 760, 22)], "#9db4ff")
            + '<div class="a glass" style="left:56px;top:150px;width:968px;height:690px;border-radius:52px"></div>'
            + '<div class="a" style="left:76px;top:170px;width:928px;height:76px;border-radius:38px;background:#F6F0E4;color:#14122B;display:flex;align-items:center;gap:18px;padding:0 26px;font-family:ISB;font-weight:700;font-size:34px">'
              '<svg width="34" height="34" viewBox="0 0 34 34" fill="none" stroke="#14122B" stroke-width="4" stroke-linecap="round"><circle cx="14" cy="14" r="10"/><path d="M22 22L31 31"/></svg>AI automation engineer</div>' + r)
    return inner_slide(t, 2, 6, "AI JOBS", f"Search all<br>{hl(t,'5 titles.')}", "Same work, different name.", "Next: read the posts", hero)


def a3():
    t = TA
    cards = ""
    skills = [("Python", 1), ("APIs", 1), ("LLMs", 1), ("Excel", 0)]
    skills2 = [("Python", 1), ("LLMs", 1), ("APIs", 1), ("Docker", 0)]
    skills3 = [("APIs", 1), ("Python", 1), ("LLMs", 1), ("SQL", 0)]
    for i, (sk, x, y, rot) in enumerate(((skills, 56, 140, -4), (skills2, 190, 322, 2), (skills3, 324, 504, -1.5))):
        ch = "".join(f'<span class="chip" style="height:54px;font-size:32px;margin-right:12px;{"background:#C6F000;color:#0B1030;box-shadow:0 0 28px rgba(198,240,0,.55)" if h else "background:rgba(20,18,43,.1);color:rgba(20,18,43,.55)"}">{n}</span>' for n, h in sk)
        cards += (f'<div class="a paper" style="left:{x}px;top:{y}px;width:620px;height:330px;padding:28px 30px;transform:rotate({rot}deg)">'
                  f'<div style="font-family:ISB;font-weight:700;font-size:32px;color:rgba(20,18,43,.6);margin-bottom:16px">JOB POST {i+1}</div><div style="white-space:nowrap">{ch}</div>'
                  '<div style="margin-top:26px;height:14px;width:86%;border-radius:8px;background:rgba(20,18,43,.14)"></div><div style="margin-top:16px;height:14px;width:62%;border-radius:8px;background:rgba(20,18,43,.14)"></div></div>')
    hero = (sparkles([(980, 200, 20), (90, 840, 16)], "#9db4ff") + cards
            + '<div class="a glass" style="left:716px;top:170px;width:290px;padding:24px 26px;border-radius:36px"><div style="display:flex;align-items:center;gap:12px;font-family:ISB;font-weight:700;font-size:36px;line-height:1.1"><span style="width:20px;height:20px;border-radius:50%;background:#C6F000;box-shadow:0 0 18px #C6F000;flex:none"></span>In all 3 posts</div></div>'
            + '<div class="a" style="left:726px;top:322px;font-family:GM;font-weight:700;font-size:32px;color:rgba(244,238,227,.6);letter-spacing:.06em">EXAMPLE</div>')
    return inner_slide(t, 3, 6, "AI JOBS", f"Spot what<br>{hl(t,'repeats.')}", "Skills in every post are what they hire for.", "Next: build proof", hero)


def a4():
    t = TA
    cols = TILE_COLS[::-1][::-1]
    names = [("Python", "#FF7AD0"), ("APIs", "#FFB000"), ("LLMs", "#2F6BFF"), ("SQL", "#C6F000"), ("Workflows", "#FF4B1F")]
    ch = ""
    for i, (n, c) in enumerate(names):
        ch += (f'<div class="a glass" style="left:640px;top:{205 + i * 118}px;width:360px;height:86px;border-radius:44px;display:flex;align-items:center;gap:20px;padding:0 28px;font-family:ISB;font-weight:700;font-size:40px">'
               f'<span style="width:34px;height:34px;border-radius:12px;background:{c};box-shadow:inset 0 3px 0 rgba(255,255,255,.5),0 0 22px {c}"></span>{n}</div>')
    hero = (sparkles([(120, 220, 18), (560, 150, 12), (1000, 800, 22)], "#9db4ff")
            + '<div class="a" style="left:60px;top:780px;width:540px;height:80px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,106,43,.5),transparent);filter:blur(24px)"></div>'
            + img("a_tower", 30, 70, 640) + ch
            + '<div class="a" style="left:640px;top:150px;font-family:GM;font-weight:700;font-size:32px;color:rgba(244,238,227,.7);letter-spacing:.06em">ONE PROJECT EACH</div>')
    return inner_slide(t, 4, 6, "AI JOBS", f"Build the<br>{hl(t,'proof.')}", "One small project per repeated skill.", "Next: speak their language", hero)


def a5():
    t = TA
    M = 'background:#C6F000;color:#0B1030'
    hero = (img("a_spheres", 620, 80, 440) + sparkles([(980, 180, 22), (80, 220, 14), (940, 790, 14)], "#9db4ff")
            + '<div class="a glass" style="left:56px;top:170px;width:580px;height:430px;padding:34px 36px;transform:rotate(-4deg)">'
              '<div style="font-family:GM;font-weight:700;font-size:32px;letter-spacing:.06em;color:rgba(244,238,227,.7)">JOB POST</div>'
              f'<div style="margin-top:22px;font-family:ISB;font-weight:700;font-size:44px;line-height:1.28;letter-spacing:-.02em">Build <span class="m" style="{M}">LLM workflows</span> with <span class="m" style="{M}">Python</span> and <span class="m" style="{M}">APIs</span> for ops teams.</div></div>'
            + '<div class="a paper" style="left:430px;top:400px;width:590px;height:430px;padding:34px 36px;transform:rotate(3deg)">'
              '<div style="font-family:GM;font-weight:700;font-size:32px;letter-spacing:.06em;color:rgba(20,18,43,.6)">YOUR CV</div>'
              f'<div style="margin-top:22px;font-family:ISB;font-weight:700;font-size:44px;line-height:1.28;letter-spacing:-.02em">Built <span class="m" style="{M}">LLM workflows</span> using <span class="m" style="{M}">Python</span> and <span class="m" style="{M}">APIs</span> to cut manual work.</div></div>')
    return inner_slide(t, 5, 6, "AI JOBS", f"Speak their<br>{hl(t,'language.')}", "Match the post's words, then apply.", "Last: the full plan", hero)


def a6():
    t = TA
    steps = ["Search all 5 titles", "Read the posts", "Note repeated skills", "Build projects", "Update your CV"]
    rows = ""
    for i, s in enumerate(steps):
        y = 96 + i * 92
        rows += (f'<div class="a" style="left:40px;top:{y}px;width:790px;display:flex;align-items:center;gap:26px;font-family:ISB;font-weight:700;font-size:44px;letter-spacing:-.02em;color:#14122B">'
                 f'<span style="width:58px;height:58px;border-radius:50%;background:{TILE_COLS[i]};display:flex;align-items:center;justify-content:center;border:3px solid #14122B;flex:none">'
                 '<svg width="30" height="30" viewBox="0 0 30 30" fill="none" stroke="#14122B" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M6 16L13 23L25 8"/></svg></span>'
                 f'{s}</div>')
    hero = (sparkles([(960, 180, 20), (100, 150, 16)], "#9db4ff")
            + '<div class="a paper" style="left:100px;top:200px;width:880px;height:620px;border-radius:56px">'
              '<div class="a" style="left:40px;top:34px;font-family:GM;font-weight:700;font-size:32px;letter-spacing:.06em;color:rgba(20,18,43,.6)">AI JOBS PLAN</div>'
              f'<div class="a" style="left:0;top:50px;width:880px;height:560px">{rows}</div></div>'
            + img("a_bookmark", 660, 500, 400))
    return inner_slide(t, 6, 6, "AI JOBS", f"Save this<br>{hl(t,'plan.')}", "Send it to a friend who's job hunting.", "Save for your next search", hero, last=True)


# ---------------------------------------------------------------------------------------------- theme B
TB = dict(base="#12051F", g1="rgba(255,45,135,.5)", g2="rgba(34,229,211,.36)", hl="#22E5D3", ink="#12051F")


def b1():
    t = TB
    stamp = ('<div class="a" style="left:520px;top:560px;transform:rotate(-9deg);border:10px solid #FF4A3D;border-radius:18px;padding:6px 26px;color:#FF4A3D;'
             'font-family:BS;font-weight:700;font-size:118px;letter-spacing:.04em;line-height:1;mix-blend-mode:normal;background:rgba(18,5,31,.35)">REJECTED</div>')
    hero = (sparkles([(150, 300, 22), (960, 180, 18), (900, 700, 16)], "#7ff6ea")
            + '<div class="a" style="left:100px;top:620px;width:880px;height:110px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,45,135,.55),transparent);filter:blur(30px)"></div>'
            + img("b_95", -90, 70, 1260) + stamp)
    return inner_slide(t, 1, 6, "AI RESUME", f"Fake numbers.<br>{hl(t,'Real rejection.')}", "How to write an AI resume recruiters believe.", "Swipe for the mistakes", hero, issue="Nº 02")


def b2():
    t = TB
    bullets = ('<div style="height:14px;width:78%;border-radius:8px;background:rgba(20,18,43,.14);margin-top:20px"></div>' * 2)
    hero = (img("b_q", 690, 120, 350) + sparkles([(90, 180, 16), (990, 760, 20)], "#7ff6ea")
            + '<div class="a paper" style="left:60px;top:190px;width:620px;height:600px;padding:40px 44px;transform:rotate(-3deg)">'
              '<div style="display:flex;align-items:center;gap:20px"><div style="width:84px;height:84px;border-radius:50%;background:rgba(20,18,43,.16)"></div>'
              '<div><div style="height:20px;width:230px;border-radius:10px;background:rgba(20,18,43,.3)"></div><div style="height:14px;width:160px;border-radius:8px;background:rgba(20,18,43,.14);margin-top:12px"></div></div></div>'
              '<div style="margin-top:30px;font-family:GM;font-weight:700;font-size:32px;letter-spacing:.06em;color:rgba(20,18,43,.55)">EXPERIENCE</div>'
              '<div style="margin-top:18px;font-family:ISB;font-weight:700;font-size:46px;line-height:1.22;letter-spacing:-.02em">Built <span class="m" style="background:#FF8A1F;color:#12051F">12 AI products</span><br>in <span class="m" style="background:#FF8A1F;color:#12051F">4 months</span></div>'
              f'{bullets}<div style="height:14px;width:55%;border-radius:8px;background:rgba(20,18,43,.14);margin-top:20px"></div></div>'
            + '<div class="a" style="left:610px;top:610px;width:400px;height:124px;border-radius:44px 44px 44px 12px;background:#2B1346;border:2px solid rgba(255,255,255,.3);box-shadow:0 30px 60px rgba(0,0,0,.5);display:flex;align-items:center;padding:0 34px;font-family:ISB;font-weight:700;font-size:46px;letter-spacing:-.02em;white-space:nowrap">Hmm. Really?</div>'
            + '<div class="a" style="left:790px;top:748px;font-family:GM;font-weight:700;font-size:32px;color:rgba(244,238,227,.6);letter-spacing:.06em">RECRUITER</div>')
    return inner_slide(t, 2, 6, "AI RESUME", f"In just<br>{hl(t,'4 months?')}", "Too good to be true. Recruiters won't buy it.", "Next: the 95% trap", hero, issue="Nº 02")


def b3():
    t = TB
    hero = (img("b_pct", 690, 130, 340) + sparkles([(100, 200, 16), (980, 780, 22)], "#7ff6ea")
            + '<div class="a glass" style="left:56px;top:170px;width:968px;height:640px;border-radius:52px"></div>'
            + '<div class="a" style="left:96px;top:214px;font-family:GM;font-weight:700;font-size:32px;color:rgba(244,238,227,.65);letter-spacing:.06em">INTERVIEWER</div>'
            + '<div class="a" style="left:96px;top:270px;width:560px;padding:34px 40px;border-radius:44px 44px 44px 12px;background:rgba(255,255,255,.14);border:2px solid rgba(255,255,255,.2);font-family:ISB;font-weight:700;font-size:48px;line-height:1.18;letter-spacing:-.02em">How did you measure the 95%?</div>'
            + '<div class="a" style="right:96px;top:520px;font-family:GM;font-weight:700;font-size:32px;color:rgba(244,238,227,.65);letter-spacing:.06em;text-align:right">YOU</div>'
            + '<div class="a" style="right:96px;top:576px;width:300px;height:130px;border-radius:44px 44px 12px 44px;background:#FF2D87;display:flex;align-items:center;justify-content:center;gap:16px;box-shadow:0 0 50px rgba(255,45,135,.5)">'
              + "".join(f'<span style="width:22px;height:22px;border-radius:50%;background:#fff;opacity:{o}"></span>' for o in (1, .7, .4)) + '</div>')
    return inner_slide(t, 3, 6, "AI RESUME", f"The 95%<br>{hl(t,'trap.')}", "A number you can't explain gets you caught.", "Next: the XYZ myth", hero, issue="Nº 02")


def b4():
    t = TB
    spec = ASSETS["b_xyz"]
    lets = ""
    for ch, (x, c) in zip("XYZ", ((-3.3, "#fff"), (0, "#12051F"), (3.3, "#12051F"))):
        px, py = proj(x, 0, spec)
        lets += f'<div class="a" style="left:{-30 + 60 + px * 960 / spec["w"] - 60}px;top:{380 + py * 960 / spec["w"] - 64}px;width:60px;text-align:center;font-family:BS;font-weight:700;font-size:130px;line-height:1;color:{c}">{ch}</div>'
    chip = lambda l, c, fg: f'<span class="m" style="background:{c};color:{fg};font-size:46px">{l}</span>'
    hero = (sparkles([(100, 200, 16), (990, 380, 20), (90, 840, 14)], "#7ff6ea")
            + '<div class="a paper" style="left:56px;top:150px;width:968px;height:250px;padding:30px 40px">'
              '<div style="font-family:GM;font-weight:700;font-size:32px;letter-spacing:.06em;color:rgba(20,18,43,.55)">THE XYZ FORMULA</div>'
              f'<div style="margin-top:14px;font-family:ISB;font-weight:700;font-size:44px;line-height:1.3;letter-spacing:-.02em">Accomplished {chip("X","#FF2D87","#fff")} as measured by {chip("Y","#22E5D3","#12051F")}, by doing {chip("Z","#FF8A1F","#12051F")}</div></div>'
            + img("b_xyz", 60, 380, 960) + lets.replace("top:440px", "top:440px"))
    return inner_slide(t, 4, 6, "AI RESUME", f"XYZ is<br>{hl(t,'not magic.')}", "It only works when X, Y and Z are real.", "Next: what to write", hero, issue="Nº 02")


def b5():
    t = TB
    hero = (img("b_check", 700, 470, 360) + sparkles([(100, 160, 16), (990, 200, 20)], "#7ff6ea")
            + '<div class="a glass" style="left:56px;top:150px;width:968px;height:230px;padding:30px 40px;border-color:rgba(255,74,61,.6)">'
              '<span class="chip" style="background:#FF4A3D;color:#fff;height:50px;font-size:32px">FAKE</span>'
              '<div style="margin-top:20px;font-family:ISB;font-weight:700;font-size:48px;line-height:1.2;letter-spacing:-.02em;text-decoration:line-through;text-decoration-thickness:5px;text-decoration-color:#FF4A3D;color:rgba(244,238,227,.7)">Improved model accuracy by 95%</div></div>'
            + '<div class="a glass" style="left:56px;top:420px;width:968px;height:380px;padding:30px 40px;border-color:rgba(34,229,211,.7);box-shadow:0 0 70px rgba(34,229,211,.25),0 40px 90px rgba(0,0,0,.5)">'
              '<span class="chip" style="background:#22E5D3;color:#12051F;height:50px;font-size:32px">REAL</span>'
              '<div style="margin-top:20px;max-width:660px;font-family:ISB;font-weight:700;font-size:48px;line-height:1.22;letter-spacing:-.02em">Built a <span class="m" style="background:#FF8A1F;color:#12051F">RAG</span> support bot handling <span class="m" style="background:#22E5D3;color:#12051F">[N]</span> real queries a day</div></div>')
    return inner_slide(t, 5, 6, "AI RESUME", f"Use this<br>{hl(t,'instead.')}", "Real production numbers. Name the technique.", "Last: the checklist", hero, issue="Nº 02")


def b6():
    t = TB
    ico_x = '<svg width="40" height="40" viewBox="0 0 40 40" fill="none" stroke="#FF4A3D" stroke-width="6" stroke-linecap="round"><path d="M8 8L32 32M32 8L8 32"/></svg>'
    ico_c = '<svg width="40" height="40" viewBox="0 0 40 40" fill="none" stroke="#22E5D3" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M7 21L16 30L34 10"/></svg>'
    def card(x, title, col, border, items, ico):
        rows = "".join(f'<div style="display:flex;gap:18px;align-items:flex-start;margin-top:26px;font-family:ISB;font-weight:700;font-size:38px;line-height:1.18;letter-spacing:-.02em"><span style="flex:none;margin-top:4px">{ico}</span><span>{i}</span></div>' for i in items)
        return (f'<div class="a glass" style="left:{x}px;top:290px;width:470px;height:500px;padding:34px 34px;border-color:{border}">'
                f'<div style="font-family:BS;font-weight:700;font-size:92px;line-height:1;color:{col}">{title}</div>{rows}</div>')
    hero = (sparkles([(90, 190, 16), (990, 840, 18)], "#7ff6ea") + img("b_bookmark", 370, 10, 340)
            + card(56, "DON'T", "#FF4A3D", "rgba(255,74,61,.55)", ["Big claims like “4 months”", "Fake 95% metrics", "XYZ as a trick"], ico_x)
            + card(554, "DO", "#22E5D3", "rgba(34,229,211,.65)", ["Real production numbers", "Name the technique", "Short and sharp"], ico_c))
    return inner_slide(t, 6, 6, "AI RESUME", f"Save this<br>{hl(t,'CV checklist.')}", "Save it before you edit your CV.", "Save for later", hero, issue="Nº 02", last=True)


JOBS = {"ai_job_titles": [a1, a2, a3, a4, a5, a6], "ai_resume_numbers": [b1, b2, b3, b4, b5, b6]}
NEED = {"ai_job_titles": ["a_fan", "a_spheres", "a_tower", "a_bookmark"], "ai_resume_numbers": ["b_95", "b_q", "b_pct", "b_xyz", "b_check", "b_bookmark"]}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = args[0] if args else ""
    slugs = [s for s in JOBS if not only or s.startswith({"a": "ai_job", "b": "ai_resume"}.get(only, only))]
    if "--no3d" not in sys.argv:
        render_assets([n for s in slugs for n in NEED[s]])
    todo = []
    for slug in slugs:
        work = HERE / slug / "work"; out = ROOT / "media/upload_ready/carousels" / slug
        work.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
        for i, fn in enumerate(JOBS[slug], 1):
            h = work / f"s{i}.html"; h.write_text(fn(), encoding="utf-8")
            todo.append(dict(html=str(h), png=str(out / f"slide-{i:02d}.png")))
    r = subprocess.run(["node", "-e", SHOT_JS, json.dumps(todo)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    print("rendered", len(todo))


if __name__ == "__main__":
    main()
