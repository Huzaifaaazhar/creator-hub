"""Carousel F: "AI engineer roadmap, built like a building" (slug ai_engineer_roadmap).

Look: black / safety-orange / concrete-white construction-brutalist. Slides alternate black and off-white, a huge
condensed headline (Big Shoulders), Tektur labels, an orange diagonal + halftone corner, a 3D slab stack where the
current layer glows orange, brand logos on white tiles. Not like A/B (navy/plum glossy), C (cream voxel), D (yellow
poster), E (lilac tiles). Rules: no date, no issue number, handle on every slide, real logos only.

Reuses the glossy 3D page from build_carousel_d.py (cube kind, any hex colour).
Setup: cd media/carousels && npm i three opentype.js simple-icons @lobehub/icons-static-svg
       fonts in media/carousels/fonts: BigShoulders-Bold-flat.ttf, Tektur-Medium.ttf, InstrumentSans-Regular/Bold.ttf
Usage (repo root): NODE_PATH=$(npm root -g) python3 media/carousels/build_carousel_f.py [--no3d]
Output: media/upload_ready/carousels/ai_engineer_roadmap/slide-01.png ...
"""
import json, subprocess, sys, threading, http.server, socketserver, functools
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_carousel_d as D

HERE = D.HERE
ROOT = D.ROOT
SLUG = "ai_engineer_roadmap"
HANDLE = "@chainofthoughts.ai"
TOTAL = 6
PORT = 8769
OR, BLK, WHT = "#FF5A00", "#0B0B0B", "#F1F0EA"

# ------------------------------------------------------------------------------------------------ logos
SI = ["python", "git", "postgresql", "claude", "googlegemini", "qdrant", "langchain", "n8n", "modelcontextprotocol", "langgraph", "docker", "vercel", "github"]
DARKTILE = {"n8n", "langchain", "langgraph"}
D.SI = SI
LOGOS = {}


def logo(slug, s=50):
    l = LOGOS[slug]
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" style="flex:none"><path fill="#{l["hex"]}" fill-rule="evenodd" d="{l["d"]}"/></svg>'


def tile(slug, s=96):
    bg = BLK if slug in DARKTILE else "#fff"
    return (f'<div style="width:{s}px;height:{s}px;border-radius:22px;background:{bg};display:flex;align-items:center;justify-content:center;flex:none;'
            f'box-shadow:0 10px 24px rgba(0,0,0,.28);{'border:3px solid #444;' if slug in DARKTILE else ''}">{logo(slug, int(s * .56))}</div>')


# ------------------------------------------------------------------------------------------------ 3D slab stacks
RIM = [{"c": "#ffffff", "d": [6, 3, -5], "i": 5}, {"c": "#FF5A00", "d": [-6, -2, -5], "i": 6}]


def stack(active, theme):
    """active: 1..5 = that slab is orange, 0 = alternate orange/black (cover), 6 = none"""
    off = "#2C2C2C" if theme == "dark" else "#CFCEC5"
    items = []
    for i in range(5):
        layer = i + 1
        if active == 0:
            c = OR if layer % 2 else "#111111"
        else:
            c = OR if layer == active else off
        items.append(dict(kind="cube", m=c, w=7.6 - i * 0.95, h=1.25, d=5.4 - i * 0.55, rad=.28, p=[0, -3.2 + i * 1.4, 0], rot=[0, -0.55, 0]))
    return dict(w=700, h=720, cam=[0, 4.6, 22], look=[0, 0.2, 0], rim=RIM, env=0.95, items=items)


ASSET_SPECS = {"f_cover": stack(0, "dark"), "f_l1": stack(1, "light"), "f_l2": stack(2, "dark"),
               "f_l3": stack(3, "light"), "f_l4": stack(4, "dark"), "f_l5": stack(5, "light")}


def render_assets():
    (HERE / "3d").mkdir(exist_ok=True); (HERE / "assets").mkdir(exist_ok=True)
    (HERE / "3d/poster.html").write_text(D.GL_HTML); (HERE / "3d/poster.js").write_text(D.GL_JS)
    jobs = [dict(out=str(HERE / "assets" / f"{n}.png"), spec=s) for n, s in ASSET_SPECS.items()]

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k): pass
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=str(HERE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    r = subprocess.run(["node", "-e", D.R3D_JS, json.dumps(jobs), str(PORT)], capture_output=True, text=True)
    srv.shutdown()
    if r.returncode or "PAGEERR" in r.stdout:
        sys.exit(r.stdout[-1500:] + r.stderr[-1500:])


# ------------------------------------------------------------------------------------------------ chrome
CSS = """
@font-face{font-family:BS;src:url(../../fonts/BigShoulders-Bold-flat.ttf);font-weight:700}
@font-face{font-family:TK;src:url(../../fonts/Tektur-Medium.ttf)}
@font-face{font-family:IS;src:url(../../fonts/InstrumentSans-Regular.ttf);font-weight:400}
@font-face{font-family:ISB;src:url(../../fonts/InstrumentSans-Bold.ttf);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#0B0B0B}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:IS}
.s.dark{background:#0B0B0B;color:#fff}
.s.light{background:#F1F0EA;color:#0B0B0B}
.a{position:absolute}
.tk{font-family:TK;font-size:27px;letter-spacing:.22em;text-transform:uppercase}
.h{position:absolute;left:52px;top:118px;width:976px}
.l{font-family:BS;font-weight:700;text-transform:uppercase;line-height:.88;white-space:nowrap;letter-spacing:.004em}
.l.o{color:#FF5A00}
.sub{position:absolute;left:54px;width:700px;font-family:IS;font-size:38px;line-height:1.22;letter-spacing:-.005em}
.dark .sub{color:#d6d6d0}.light .sub{color:#2b2b28}
.row{display:flex;align-items:center;gap:22px;height:108px;border-top:3px solid currentColor}
.row span{font-family:ISB;font-weight:700;font-size:42px;letter-spacing:-.02em;line-height:1.05}
.num{font-family:BS;font-weight:700;font-size:210px;line-height:.8;color:transparent;-webkit-text-stroke:5px #FF5A00}
.swipe{position:absolute;left:52px;right:52px;top:1196px;display:flex;justify-content:space-between;align-items:center}
.foot{position:absolute;left:52px;right:52px;top:1282px;display:flex;justify-content:space-between}
.dark .foot{color:#9a9a94}.light .foot{color:#55554f}
.save{display:flex;align-items:center;gap:14px;height:68px;padding:0 32px;background:#FF5A00;color:#0B0B0B;font-family:TK;font-size:28px;letter-spacing:.14em;text-transform:uppercase}
img.t3{position:absolute;filter:drop-shadow(0 30px 34px rgba(0,0,0,.4))}
"""

FIT_JS = """
document.fonts.ready.then(()=>{const els=[...document.querySelectorAll('[data-fit]')];let fs=999;
 els.forEach(e=>{e.style.fontSize='100px';const r=document.createRange();r.selectNodeContents(e);fs=Math.min(fs,+e.dataset.cap,100*(+e.dataset.fit)/r.getBoundingClientRect().width)});
 els.forEach(e=>e.style.fontSize=fs+'px');});
"""


def deco(theme):
    dots = "#fff" if theme == "dark" else "#0B0B0B"
    return (f'<div class="a" style="right:0;top:0;width:520px;height:330px;background:{OR};clip-path:polygon(100% 0,100% 62%,38% 0)"></div>'
            f'<div class="a" style="right:0;top:0;width:560px;height:360px;opacity:.28;background-image:radial-gradient({dots} 2.4px,transparent 2.9px);background-size:20px 20px;'
            f'-webkit-mask-image:linear-gradient(200deg,#000 0%,transparent 60%);mask-image:linear-gradient(200deg,#000 0%,transparent 60%)"></div>'
            f'<svg class="a" style="left:-230px;bottom:-250px;opacity:.55" width="520" height="520" viewBox="0 0 520 520" fill="none" stroke="{OR}" stroke-width="6"><circle cx="260" cy="260" r="250"/><circle cx="260" cy="260" r="205"/><circle cx="260" cy="260" r="160" stroke-width="3"/></svg>')


ARROW = f'<svg width="150" height="34" viewBox="0 0 150 34" fill="none" stroke="{OR}" stroke-width="6" stroke-linecap="square"><path d="M3 17H145M124 2L145 17L124 32"/></svg>'
BOOK = '<svg width="26" height="32" viewBox="0 0 34 40" fill="currentColor"><path d="M5 2H29V38L17 28L5 38Z"/></svg>'


def t3(name, x, y, w):
    return f'<img class="t3" src="../../assets/{name}.png" style="left:{x}px;top:{y}px;width:{w}px">'


def slide(n, theme, l1, l2, sub, hero, *, cover=False, last=False, cap=190):
    top = (f'<div class="a tk" style="left:0;right:0;top:56px;text-align:center;z-index:5;{"color:#0B0B0B" if False else ""}">{HANDLE if cover else ""}</div>'
           f'<div class="a tk" style="left:52px;top:56px;font-size:24px;z-index:5;color:{"#fff" if theme == "dark" else "#0B0B0B"}">AI engineer roadmap</div>' if not cover else
           f'<div class="a tk" style="left:52px;top:56px;font-size:24px;z-index:5">AI engineer roadmap</div>'
           f'<div class="a tk" style="left:0;right:0;top:100px;text-align:center;font-size:25px;color:#9a9a94">{HANDLE}</div>')
    head = (f'<div class="h" style="top:{170 if cover else 168}px"><div class="l" data-fit="960" data-cap="{cap}">{l1}</div>'
            f'<div class="l o" data-fit="960" data-cap="{cap}">{l2}</div></div>')
    sb = f'<div class="sub" style="top:{sub[0]}px">{sub[1]}</div>'
    right = f'<div class="save">{BOOK} Save</div>' if last else ARROW
    swipe = f'<div class="swipe"><span class="tk" style="font-size:24px;color:{OR}">{"Save for later" if last else "Swipe"}</span>{right}</div>'
    foot = f'<div class="foot tk" style="font-size:24px"><span>{HANDLE}</span><span>{n:02d} / {TOTAL:02d}</span></div>'
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="s {theme}">{deco(theme)}{top}{head}{sb}{hero}{swipe}{foot}</div><script>{FIT_JS}</script>')


# ------------------------------------------------------------------------------------------------ slides
LAYERS = [
    ("THE FOUNDATION.", "Code, version control and data. Skip this and everything wobbles.", [("python", "Python"), ("git", "Git"), ("postgresql", "SQL")]),
    ("THE STRUCTURE.", "Call models through APIs and learn to prompt them well.", [("claude", "Claude API"), ("openai", "OpenAI API"), ("googlegemini", "Gemini API")]),
    ("THE WALLS.", "Give the model your data: embeddings, search and RAG.", [("qdrant", "Vector database"), ("postgresql", "pgvector"), ("langchain", "RAG pipelines")]),
    ("THE WIRING.", "Connect tools so the AI can act: automations, MCP, agents.", [("n8n", "Automation flows"), ("modelcontextprotocol", "MCP servers"), ("langgraph", "Agent loops")]),
    ("SHIP IT.", "Deploy it, watch it, show it. A live project beats a certificate.", [("docker", "Containers"), ("vercel", "Deploy"), ("github", "Public repo")]),
]
THEMES = ["light", "dark", "light", "dark", "light"]


def layer_slide(i):
    title, sub, rows = LAYERS[i]
    theme = THEMES[i]
    rr = "".join(f'<div class="row">{tile(s)}<span>{t}</span></div>' for s, t in rows)
    rr = f'<div class="a" style="left:52px;top:806px;width:520px">{rr}<div style="border-top:3px solid currentColor"></div></div>'
    num = f'<div class="a num" style="left:46px;top:580px">0{i + 1}</div>'
    lab = f'<div class="a tk" style="left:54px;top:756px;font-size:24px;color:{OR}">Layer {i + 1} of 5</div>'
    hero = num + lab + rr + t3(f"f_l{i + 1}", 410, 450, 680)
    return slide(i + 2, theme, f"LAYER 0{i + 1}:", title, (448, sub), hero, last=(i == 4), cap=150)


def f1():
    hero = t3("f_cover", 390, 440, 700)
    chips = (f'<div class="a" style="left:52px;top:730px;font-family:BS;font-weight:700;font-size:150px;line-height:.9;color:#fff;text-transform:uppercase">5<br>layers</div>'
             f'<div class="a tk" style="left:54px;top:1070px;font-size:25px;color:#9a9a94;width:340px;line-height:1.6">Build them<br>in order</div>')
    return slide(1, "dark", "AI ENGINEER", "ROADMAP.", (560, "Build your career like a building: foundation first, roof last."), hero + chips, cover=True, cap=210)


SLIDES = [f1] + [lambda i=i: layer_slide(i) for i in range(5)]


def main():
    global LOGOS
    D.LOGOS = LOGOS = D.load_logos()
    if "--no3d" not in sys.argv:
        render_assets()
    work = HERE / SLUG / "work"; out = ROOT / "media/upload_ready/carousels" / SLUG
    work.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
    todo = []
    for i, fn in enumerate(SLIDES, 1):
        h = work / f"s{i}.html"; h.write_text(fn(), encoding="utf-8")
        todo.append(dict(html=str(h), png=str(out / f"slide-{i:02d}.png")))
    r = subprocess.run(["node", "-e", D.SHOT_JS, json.dumps(todo)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    print("rendered", len(todo))


if __name__ == "__main__":
    main()
