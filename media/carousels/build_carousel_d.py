"""Carousel D: "RAG or fine-tuning?" (slug rag_vs_finetuning).

Look: acid-yellow poster, off-white rounded panel with a dot grid, piano-black + chrome glossy 3D, a very wide
display face (Boldonse) in caps, black sticker highlight, hazard-tape edges. Deliberately NOT like A/B (dark glossy),
C (cream paper + voxel robot). User rules: every carousel differs in design AND colour; real logos; handle on every
slide; NO date and NO issue number ("Nº 01") on any carousel from D onward.

Logos: simple-icons (npm); OpenAI mark from @lobehub/icons-static-svg (simple-icons dropped it). Never hand-draw one.
Setup:  cd media/carousels && npm i three opentype.js simple-icons @lobehub/icons-static-svg
        fonts needed in media/carousels/fonts: Boldonse-flat.ttf (Boldonse with overlaps removed via fontTools),
        WorkSans-Regular/Bold.ttf, JetBrainsMono-Bold.ttf (OFL, from the canvas-design skill's canvas-fonts)
Usage (repo root): NODE_PATH=$(npm root -g) python3 media/carousels/build_carousel_d.py [--no3d]
Output: media/upload_ready/carousels/rag_vs_finetuning/slide-01.png ...
"""
import json, re, subprocess, sys, threading, http.server, socketserver, functools
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SLUG = "rag_vs_finetuning"
HANDLE = "@chainofthoughts.ai"
TOTAL = 6
PORT = 8767
Y, K, W, RED = "#FFE600", "#0A0A0A", "#FAFAF5", "#E8341C"

# ------------------------------------------------------------------------------------------------ 3D
GL_HTML = ('<!doctype html><meta charset="utf-8"><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js",'
           '"three/examples/jsm/":"/node_modules/three/examples/jsm/","opentype.js":"/node_modules/opentype.js/dist/opentype.mjs"}}</script>'
           '<script type="module" src="/3d/poster.js"></script>')

GL_JS = r"""
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import * as opentype from 'opentype.js';
const spec = JSON.parse(decodeURIComponent(location.search.slice(1)));
const W = spec.w, H = spec.h;
const renderer = new THREE.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true});
renderer.setSize(W, H); renderer.setPixelRatio(1); renderer.setClearColor(0x000000, 0);
renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
document.body.style.margin = 0; document.body.style.background = 'transparent'; document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture;
scene.environmentIntensity = spec.env ?? 1.0;
const cam = new THREE.PerspectiveCamera(spec.fov || 28, W / H, 0.1, 200);
cam.position.set(...spec.cam); cam.lookAt(...(spec.look || [0, 0, 0]));
const key = new THREE.DirectionalLight(0xffffff, 2.4); key.position.set(-5, 7, 9); scene.add(key);
for (const r of spec.rim || []) { const l = new THREE.DirectionalLight(r.c, r.i); l.position.set(...r.d); scene.add(l); }
const PAL = {black: '#0B0B0B', yellow: '#FFE600', white: '#F4F4EE', red: '#E8341C'};
function material(m) {
  if (m === 'chrome') return new THREE.MeshStandardMaterial({color: 0xffffff, metalness: 1, roughness: 0.12});
  return new THREE.MeshPhysicalMaterial({color: new THREE.Color(PAL[m] || m), roughness: m === 'black' ? 0.1 : 0.2, metalness: 0,
    clearcoat: 1, clearcoatRoughness: 0.03, reflectivity: 0.8});
}
function place(o, it) { o.position.set(...(it.p || [0, 0, 0])); o.rotation.set(...(it.rot || [0, 0, 0])); o.scale.setScalar(it.s ?? 1); scene.add(o); }
const fontCache = {};
async function loadFont(url) { return fontCache[url] || (fontCache[url] = opentype.parse(await (await fetch(url)).arrayBuffer())); }
function textShapes(font, str, size) {
  const sp = new THREE.ShapePath();
  for (const c of font.getPath(str, 0, 0, size).commands) {
    if (c.type === 'M') sp.moveTo(c.x, -c.y); else if (c.type === 'L') sp.lineTo(c.x, -c.y);
    else if (c.type === 'Q') sp.quadraticCurveTo(c.x1, -c.y1, c.x, -c.y); else if (c.type === 'C') sp.bezierCurveTo(c.x1, -c.y1, c.x2, -c.y2, c.x, -c.y);
  }
  return sp.toShapes();
}
for (const it of spec.items) {
  const mat = material(it.m || 'black');
  if (it.kind === 'cube') place(new THREE.Mesh(new RoundedBoxGeometry(it.w, it.h, it.d, 10, it.rad ?? .25), mat), it);
  else if (it.kind === 'sphere') place(new THREE.Mesh(new THREE.SphereGeometry(it.r, 96, 96), mat), it);
  else if (it.kind === 'torus') place(new THREE.Mesh(new THREE.TorusGeometry(it.r, it.t, 48, 160), mat), it);
  else if (it.kind === 'cyl') { const g = new THREE.CylinderGeometry(it.r, it.r, it.h, 96, 1); place(new THREE.Mesh(g, mat), it); }
  else if (it.kind === 'tri') {
    const s = new THREE.Shape(); s.moveTo(-1.25, -.9); s.lineTo(1.25, -.9); s.lineTo(0, 1.3); s.closePath();
    const g = new THREE.ExtrudeGeometry(s, {depth: .5, bevelEnabled: true, bevelThickness: .18, bevelSize: .22, bevelSegments: 8}); g.center(); place(new THREE.Mesh(g, mat), it);
  } else if (it.kind === 'text') {
    const font = await loadFont('/fonts/Boldonse-flat.ttf');
    const g = new THREE.ExtrudeGeometry(textShapes(font, it.text, it.size), {depth: it.depth ?? 1.4, bevelEnabled: true, bevelThickness: it.bevel ?? .3, bevelSize: it.bevel ?? .3, bevelSegments: 8, curveSegments: 18});
    g.center(); place(new THREE.Mesh(g, mat), it);
  }
}
renderer.render(scene, cam); renderer.render(scene, cam); window.__done = true;
"""

RIM = [{"c": "#ffffff", "d": [6, 3, -5], "i": 6}, {"c": "#FFE600", "d": [-6, -2, -5], "i": 5}]
ASSETS = {
    "d_cover": dict(w=1040, h=640, cam=[0, 0.3, 21], rim=RIM, items=[
        dict(kind="text", text="RAG", m="black", size=3.0, p=[-3.6, 0.6, 0], rot=[0.14, 0.28, 0.03]),
        dict(kind="text", text="FT", m="chrome", size=3.0, p=[4.9, -0.6, 0.6], rot=[0.1, -0.3, -0.03]),
        dict(kind="sphere", m="yellow", r=0.75, p=[0.7, -3.3, 1.4])]),
    "d_search": dict(w=640, h=640, cam=[0, 0, 15], rim=RIM, items=[
        dict(kind="torus", m="black", r=2.1, t=.62, p=[-.5, .6, 0], rot=[0.1, -0.35, 0]),
        dict(kind="sphere", m="yellow", r=1.55, p=[-.5, .6, -.35], rot=[0, 0, 0]),
        dict(kind="cube", m="black", w=.95, h=3.0, d=.95, rad=.3, p=[1.95, -1.85, 0], rot=[0.1, -0.35, 0.78])]),
    "d_knob": dict(w=640, h=640, cam=[0, 1.6, 15], rim=RIM, items=[
        dict(kind="cyl", m="black", r=2.8, h=1.2, p=[0, -.9, 0], rot=[0.55, 0.3, 0]),
        dict(kind="cyl", m="yellow", r=2.3, h=.7, p=[0, -.1, 0], rot=[0.55, 0.3, 0]),
        dict(kind="cube", m="black", w=.5, h=2.0, d=.5, rad=.2, p=[.45, .7, .55], rot=[0.55, 0.3, 0.45])]),
    "d_vs": dict(w=520, h=520, cam=[0, 0, 13], rim=RIM, items=[
        dict(kind="sphere", m="black", r=2.5, p=[0, 0, 0]),
        dict(kind="text", text="VS", m="yellow", size=1.7, depth=.5, bevel=.1, p=[0, 0, 2.5])]),
    "d_warn": dict(w=640, h=640, cam=[0, 0, 14], rim=RIM, items=[
        dict(kind="tri", m="yellow", p=[0, 0, 0], rot=[0.12, -0.3, 0.06], s=1.45),
        dict(kind="text", text="!", m="black", size=2.3, depth=.4, bevel=.1, p=[.38, -.35, 1.0], rot=[0.12, -0.3, 0.06])]),
    "d_stairs": dict(w=1000, h=560, cam=[0, 1.2, 19], rim=RIM, items=[
        dict(kind="cube", m="black", w=3.6, h=1.6, d=3.4, p=[-4.2, -2.6, 0], rot=[0.1, 0.3, 0]),
        dict(kind="cube", m="white", w=3.6, h=3.2, d=3.4, p=[0, -1.8, 0], rot=[0.1, 0.3, 0]),
        dict(kind="cube", m="yellow", w=3.6, h=4.8, d=3.4, p=[4.2, -1.0, 0], rot=[0.1, 0.3, 0])]),
}

R3D_JS = r"""
const {chromium}=require('playwright');
(async()=>{const jobs=JSON.parse(process.argv[1]);const port=process.argv[2];
const b=await chromium.launch({args:['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']});
for(const j of jobs){const p=await b.newPage({viewport:{width:j.spec.w,height:j.spec.h},deviceScaleFactor:1});
p.on('pageerror',e=>console.log('PAGEERR',e.message));
await p.goto(`http://localhost:${port}/3d/poster.html?${encodeURIComponent(JSON.stringify(j.spec))}`);
await p.waitForFunction('window.__done===true',null,{timeout:180000});
await p.screenshot({path:j.out,omitBackground:true});await p.close();}
await b.close()})();
"""
SHOT_JS = r"""
const {chromium}=require('playwright');
(async()=>{const jobs=JSON.parse(process.argv[1]);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
for(const j of jobs){await p.goto('file://'+j.html);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);await p.screenshot({path:j.png});}
await b.close();})();
"""


def render_assets():
    (HERE / "3d").mkdir(exist_ok=True); (HERE / "assets").mkdir(exist_ok=True)
    (HERE / "3d/poster.html").write_text(GL_HTML); (HERE / "3d/poster.js").write_text(GL_JS)
    jobs = [dict(out=str(HERE / "assets" / f"{n}.png"), spec=s) for n, s in ASSETS.items()]

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k): pass
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=str(HERE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    r = subprocess.run(["node", "-e", R3D_JS, json.dumps(jobs), str(PORT)], capture_output=True, text=True)
    srv.shutdown()
    if r.returncode or "PAGEERR" in r.stdout:
        sys.exit(r.stdout[-1500:] + r.stderr[-1500:])


# ------------------------------------------------------------------------------------------------ logos
SI = ["qdrant", "postgresql", "langchain", "huggingface", "pytorch", "claude"]
DARK = {"langchain", "huggingface"}      # pale marks sit on a black chip
LOGOS = {}


def load_logos():
    js = ("const si=require('simple-icons');const o={};for(const k of process.argv[1].split(',')){"
          "const i=si['si'+k[0].toUpperCase()+k.slice(1)];o[k]={d:i.path,hex:i.hex}};console.log(JSON.stringify(o))")
    r = subprocess.run(["node", "-e", js, ",".join(SI)], cwd=HERE, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    logos = json.loads(r.stdout)
    svg = (HERE / "node_modules/@lobehub/icons-static-svg/icons/openai.svg").read_text()
    logos["openai"] = dict(d=" ".join(re.findall(r'<path d="([^"]+)"', svg)), hex="0A0A0A")
    return logos


def logo(slug, s=50):
    l = LOGOS[slug]
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" style="flex:none"><path fill="#{l["hex"]}" fill-rule="evenodd" d="{l["d"]}"/></svg>'


def chip(slug, label):
    d = slug in DARK
    return f'<div class="chip" style="{"background:%s;color:#fff" % K if d else ""}">{logo(slug, 46)}<span>{label}</span></div>'


# ------------------------------------------------------------------------------------------------ chrome
CSS = """
@font-face{font-family:BD;src:url(../../fonts/Boldonse-flat.ttf)}
@font-face{font-family:WS;src:url(../../fonts/WorkSans-Regular.ttf);font-weight:400}
@font-face{font-family:WSB;src:url(../../fonts/WorkSans-Bold.ttf);font-weight:700}
@font-face{font-family:JB;src:url(../../fonts/JetBrainsMono-Bold.ttf);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#FFE600}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;background:#FFE600;color:#0A0A0A;font-family:WS}
.a{position:absolute}
.haz{position:absolute;left:0;right:0;height:24px;background:repeating-linear-gradient(135deg,#0A0A0A 0 22px,#FFE600 22px 44px)}
.mono{font-family:JB;font-weight:700;font-size:27px;letter-spacing:.05em;text-transform:uppercase}
.pk{position:absolute;top:50px;height:54px;padding:0 24px;border-radius:30px;display:flex;align-items:center;font-family:JB;font-weight:700;font-size:26px;letter-spacing:.05em;text-transform:uppercase;white-space:nowrap}
.panel{position:absolute;left:40px;top:118px;width:1000px;height:690px;border-radius:46px;background:#FAFAF5;box-shadow:0 36px 70px rgba(10,10,10,.28);overflow:hidden}
.panel:before{content:"";position:absolute;inset:0;background-image:radial-gradient(#0A0A0A26 2.2px,transparent 2.7px);background-size:34px 34px}
.h{position:absolute;left:44px;top:846px;width:992px}
.l1,.l2{font-family:BD;text-transform:uppercase;white-space:nowrap;line-height:1.3}
.l2 span{display:inline-block;background:#0A0A0A;color:#FFE600;padding:0 22px .02em 22px;transform:rotate(-1.4deg);margin-top:4px}
.sub{position:absolute;left:52px;width:976px;font-family:WS;font-size:40px;line-height:1.22;letter-spacing:-.01em;color:#0A0A0A}
.sub b{font-family:WSB;font-weight:700;background:#0A0A0A;color:#FFE600;padding:0 10px;border-radius:8px}
.swipe{position:absolute;left:52px;right:52px;top:1214px;display:flex;justify-content:space-between;align-items:center}
.foot{position:absolute;left:52px;right:52px;top:1282px;display:flex;justify-content:space-between}
.card{position:absolute;background:#fff;border:3px solid #0A0A0A;border-radius:26px}
.blk{background:#0A0A0A;color:#FFE600}
.chip{display:flex;align-items:center;gap:12px;height:76px;padding:0 24px 0 16px;border-radius:22px;background:#fff;border:3px solid #0A0A0A;font-family:WSB;font-weight:700;font-size:33px;letter-spacing:-.01em;white-space:nowrap}
.tag{display:inline-block;font-family:JB;font-weight:700;font-size:24px;letter-spacing:.06em;padding:3px 12px;border-radius:8px;background:#FFE600;border:2px solid #0A0A0A;color:#0A0A0A}
.save{display:flex;align-items:center;gap:14px;height:66px;padding:0 30px;border-radius:40px;background:#0A0A0A;color:#FFE600;font-family:JB;font-weight:700;font-size:30px;letter-spacing:.05em;text-transform:uppercase}
img.t3{position:absolute;filter:drop-shadow(0 26px 30px rgba(10,10,10,.3))}
"""

FIT_JS = """
document.fonts.ready.then(()=>{const g={};document.querySelectorAll('[data-fit]').forEach(e=>{
  const w=+e.dataset.fit,cap=+e.dataset.cap||999;e.style.fontSize='100px';
  const r=document.createRange();r.selectNodeContents(e);const bw=r.getBoundingClientRect().width;
  (g[e.dataset.g||'x']=g[e.dataset.g||'x']||[]).push([e,Math.min(cap,100*w/bw)]);});
  for(const k in g){const fs=Math.min(...g[k].map(x=>x[1]));g[k].forEach(x=>x[0].style.fontSize=fs+'px');}});
"""

GRAIN = ('<svg class="a" width="1080" height="1350" style="mix-blend-mode:multiply;opacity:.3"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="5"/>'
         '<feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1350" filter="url(#g)"/></svg>')
ARROW = '<svg width="150" height="34" viewBox="0 0 150 34" fill="none" stroke="#0A0A0A" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17H145M126 3L145 17L126 31"/></svg>'
BOOK = '<svg width="28" height="34" viewBox="0 0 34 40" fill="currentColor"><path d="M5 2H29V38L17 28L5 38Z"/></svg>'
TICK = lambda c="#0A0A0A": f'<svg width="34" height="34" viewBox="0 0 34 34" fill="none" stroke="{c}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" style="flex:none"><path d="M5 18L13 26L29 7"/></svg>'
CROSS = lambda c=RED: f'<svg width="34" height="34" viewBox="0 0 34 34" fill="none" stroke="{c}" stroke-width="6" stroke-linecap="round" style="flex:none"><path d="M7 7L27 27M27 7L7 27"/></svg>'
DOWN = '<svg width="40" height="50" viewBox="0 0 40 50" fill="none" stroke="#0A0A0A" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M20 3V45M5 30L20 46L35 30"/></svg>'


def t3(name, x, y, w):
    return f'<img class="t3" src="../../assets/{name}.png" style="left:{x}px;top:{y}px;width:{w}px">'


def mk(t):
    return f"<b>{t}</b>"


def slide(n, l1, l2, sub, hero, *, cover=False, last=False, tag="AI engineering", kicker="RAG vs fine-tuning", cap=84):
    top = (f'<div class="haz" style="top:0"></div><div class="haz" style="bottom:0"></div>'
           f'<div class="pk" style="left:52px;background:#0A0A0A;color:#FFE600">{kicker}</div>'
           f'<div class="pk" style="right:52px;border:3px solid #0A0A0A">{tag}</div>')
    head = (f'<div class="h" style="top:{190 if cover else 828}px"><div class="l1" data-fit="930" data-cap="{cap}" data-g="h">{l1}</div>'
            f'<div class="l2" data-fit="900" data-cap="{cap}" data-g="h"><span>{l2}</span></div></div>')
    subh = f'<div class="sub" style="top:{sub[0]}px">{sub[1]}</div>'
    right = f'<div class="save">{BOOK} Save</div>' if last else ARROW
    swipe = f'<div class="swipe"><span class="mono">{"Save for later" if last else "Swipe"}</span>{right}</div>'
    foot = f'<div class="foot mono"><span>{HANDLE}</span><span>{n:02d} / {TOTAL:02d}</span></div>'
    panel = "" if cover else '<div class="panel"></div>'
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="s">{top}{panel}{hero}{head}{subh}{swipe}{foot}{GRAIN}</div><script>{FIT_JS}</script>')


# ------------------------------------------------------------------------------------------------ slides
def d1():
    sticker = (f'<div class="a" style="left:60px;top:1112px;transform:rotate(-3deg);background:#fff;border:3px solid {K};border-radius:16px;padding:10px 24px;'
               f'font-family:JB;font-weight:700;font-size:30px;letter-spacing:.05em;text-transform:uppercase">Pick before you build</div>')
    hero = t3("d_cover", 30, 570, 1020) + sticker
    return slide(1, "RAG OR", "FINE-TUNING?", (500, "One question decides how your AI app works."), hero, cover=True, cap=118)


def d2():
    q = (f'<div class="card" style="left:76px;top:146px;width:440px;height:172px;padding:16px 24px"><span class="tag">Question</span>'
         f'<div style="margin-top:10px;font-family:WSB;font-weight:700;font-size:35px;line-height:1.1;letter-spacing:-.015em">How do I reset my password?</div></div>')
    docs = ""
    for i, (nm, hit) in enumerate([("help.md", True), ("faq.pdf", False), ("terms.docx", False)]):
        bg = f"background:{Y};" if hit else ""
        docs += (f'<div class="card" style="left:76px;top:{384 + i * 92}px;width:440px;height:78px;{bg}display:flex;align-items:center;gap:16px;padding:0 24px;border-radius:20px">'
                 f'<svg width="30" height="38" viewBox="0 0 30 38" fill="none" stroke="{K}" stroke-width="3.5"><path d="M4 2H18L27 11V36H4Z"/><path d="M9 20H22M9 27H22"/></svg>'
                 f'<span style="font-family:WSB;font-weight:700;font-size:35px">{nm}</span>{"<span class=tag style=margin-left:auto>match</span>" if hit else ""}</div>')
    lab = f'<div class="a mono" style="left:76px;top:340px;font-size:26px">Retrieved from your docs</div>'
    arrow = f'<div class="a" style="left:276px;top:300px;display:none">{DOWN}</div>'
    ans = (f'<div class="card blk" style="left:552px;top:532px;width:452px;height:248px;padding:18px 26px"><span class="tag">Answer</span>'
           f'<div style="margin-top:12px;font-family:WSB;font-weight:700;font-size:35px;line-height:1.14;letter-spacing:-.015em">Settings, then Security, then Reset.</div>'
           f'<div style="margin-top:10px;font-family:JB;font-weight:700;font-size:26px;color:#fff">source: help.md</div></div>')
    chips = f'<div class="a" style="left:76px;top:696px;display:flex;gap:14px">{chip("qdrant", "Qdrant")}{chip("postgresql", "Postgres")}</div>'
    lc = f'<div class="a" style="left:552px;top:430px;display:none"></div>'
    hero = q + lab + docs + t3("d_search", 600, 130, 400) + chips + ans
    return slide(2, "RAG IS AN", "OPEN BOOK.", (1066, f"The model reads {mk('your docs')} first."), hero)


def d3():
    ex = ""
    pairs = [("Customer says the app crashes on login", "Issue: login | Priority: high"),
             ("Refund request, order arrived broken", "Issue: refund | Priority: low")]
    for i, (a, b) in enumerate(pairs):
        ex += (f'<div class="card" style="left:470px;top:{146 + i * 222}px;width:520px;height:206px;padding:14px 22px;border-radius:22px">'
               f'<div style="font-family:JB;font-weight:700;font-size:23px;letter-spacing:.05em;color:#555">IN</div>'
               f'<div style="font-family:WSB;font-weight:700;font-size:32px;line-height:1.05;letter-spacing:-.015em">{a}</div>'
               f'<div style="margin-top:6px;font-family:JB;font-weight:700;font-size:23px;letter-spacing:.05em;color:{K}"><span class="tag" style="font-size:22px">OUT</span></div>'
               f'<div style="font-family:JB;font-weight:700;font-size:26px;line-height:1.1">{b}</div></div>')
    head = f'<div class="a mono" style="left:470px;top:126px;display:none"></div>'
    more = f'<div class="a" style="left:470px;top:604px;font-family:WSB;font-weight:700;font-size:34px">+ hundreds more like these</div>'
    chips = f'<div class="a" style="left:70px;top:610px;display:none"></div>'
    row = f'<div class="a" style="left:70px;top:528px;display:flex;gap:14px;flex-direction:column">{chip("huggingface", "Hugging Face")}{chip("pytorch", "PyTorch")}{chip("openai", "OpenAI")}</div>'
    cap = f'<div class="a mono" style="left:76px;top:150px;font-size:26px">Train on examples</div>'
    hero = cap + t3("d_knob", 40, 168, 380) + ex + more + row
    return slide(3, "FINE-TUNING", "IS PRACTICE.", (1066, f"Examples teach it {mk('how to answer')}."), hero)


def d4():
    def col(x, title, rows, dark):
        bg = f"background:{K};color:#fff;" if dark else "background:#fff;"
        r = "".join(f'<div style="display:flex;align-items:center;gap:14px;margin-top:22px;font-family:WSB;font-weight:700;font-size:37px;letter-spacing:-.015em">{TICK(Y if dark else K)}<span>{t}</span></div>' for t in rows)
        return (f'<div class="card" style="left:{x}px;top:146px;width:400px;height:590px;{bg}padding:30px 30px;border-radius:34px">'
                f'<div style="font-family:BD;font-size:{46 if dark else 62}px;line-height:1.1;color:{Y if dark else K}">{title}</div>'
                f'<div style="margin-top:14px;font-family:JB;font-weight:700;font-size:24px;letter-spacing:.05em;color:{"#bbb" if dark else "#555"}">{"BEHAVIOUR" if dark else "KNOWLEDGE"}</div>{r}'
                f'<div style="position:absolute;left:30px;right:30px;bottom:30px;border-top:3px solid {"#555" if dark else K};padding-top:16px">'
                f'<div class="mono" style="font-size:23px;color:{Y if dark else "#555"}">Use when</div>'
                f'<div style="margin-top:6px;font-family:WSB;font-weight:700;font-size:35px;line-height:1.1;letter-spacing:-.015em">{"Output must stay consistent" if dark else "Your docs keep changing"}</div></div></div>')
    hero = (col(66, "RAG", ["Fresh data", "Private docs", "Cites sources"], False) + col(614, "TUNE", ["Fixed tone", "Strict format", "Task skill"], True)
            + t3("d_vs", 420, 250, 240))
    return slide(4, "FACTS: RAG.", "STYLE: TUNE.", (1066, f"Missing {mk('knowledge')}? Retrieve it. Missing {mk('behaviour')}? Train it."), hero)


def d5():
    bad = (f'<div class="card" style="left:420px;top:150px;width:560px;height:236px;border-color:{RED};padding:20px 28px;background:#fff">'
           f'<div style="display:flex;align-items:center;gap:14px">{CROSS()}<span class="mono" style="color:{RED};font-size:26px">Don\'t</span></div>'
           f'<div style="margin-top:12px;font-family:WSB;font-weight:700;font-size:38px;line-height:1.08;letter-spacing:-.015em">Train facts into the model</div>'
           f'<div style="margin-top:10px;font-family:WS;font-size:32px;line-height:1.15;color:#444">They go stale and it can\'t cite a source.</div></div>')
    good = (f'<div class="card blk" style="left:420px;top:462px;width:560px;height:236px;padding:20px 28px">'
            f'<div style="display:flex;align-items:center;gap:14px">{TICK(Y)}<span class="mono" style="color:{Y};font-size:26px">Do</span></div>'
            f'<div style="margin-top:12px;font-family:WSB;font-weight:700;font-size:38px;line-height:1.08;letter-spacing:-.015em">Retrieve them when asked</div>'
            f'<div style="margin-top:10px;font-family:WS;font-size:32px;line-height:1.15;color:#ddd">Update the docs and answers update too.</div></div>')
    arrow = f'<div class="a" style="left:680px;top:394px;transform:scale(.9)">{DOWN}</div>'
    hero = t3("d_warn", 40, 190, 400) + bad + arrow + good
    return slide(5, "DON'T TUNE", "FOR FACTS.", (1066, f"Tuned-in facts go stale. {mk('Retrieval')} stays fresh."), hero)


def d6():
    labs = [("1", "PROMPT", "claude", 70), ("2", "+ RAG", "qdrant", 384), ("3", "+ TUNE", "huggingface", 700)]
    lab = "".join(f'<div class="a" style="left:{x}px;top:{140 + (i * 0)}px;display:none"></div>' for i, (_, _, _, x) in enumerate(labs))
    pills = (f'<div class="a card" style="left:70px;top:690px;width:270px;height:100px;border-radius:22px;display:flex;align-items:center;gap:12px;padding:0 20px;background:{K};color:#fff;border-color:{K}">'
             f'{logo("claude", 46)}<div><div class="mono" style="font-size:22px;color:{Y}">Step 1</div><div style="font-family:WSB;font-weight:700;font-size:34px">Prompt</div></div></div>'
             f'<div class="a card" style="left:385px;top:690px;width:270px;height:100px;border-radius:22px;display:flex;align-items:center;gap:12px;padding:0 20px">'
             f'{logo("qdrant", 46)}<div><div class="mono" style="font-size:22px;color:#555">Step 2</div><div style="font-family:WSB;font-weight:700;font-size:34px">+ RAG</div></div></div>'
             f'<div class="a card" style="left:700px;top:690px;width:270px;height:100px;border-radius:22px;display:flex;align-items:center;gap:12px;padding:0 20px;background:{Y}">'
             f'{logo("pytorch", 46)}<div><div class="mono" style="font-size:22px;color:#333">Step 3</div><div style="font-family:WSB;font-weight:700;font-size:34px">+ TUNE</div></div></div>')
    hero = t3("d_stairs", 60, 124, 960) + pills
    return slide(6, "START WITH", "THE PROMPT.", (1066, f"Add RAG for missing {mk('knowledge')}. Tune for missing {mk('behaviour')}."), hero, last=True)


SLIDES = [d1, d2, d3, d4, d5, d6]


def main():
    global LOGOS
    if "--no3d" not in sys.argv:
        render_assets()
    LOGOS = load_logos()
    work = HERE / SLUG / "work"; out = ROOT / "media/upload_ready/carousels" / SLUG
    work.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
    todo = []
    for i, fn in enumerate(SLIDES, 1):
        h = work / f"s{i}.html"; h.write_text(fn(), encoding="utf-8")
        todo.append(dict(html=str(h), png=str(out / f"slide-{i:02d}.png")))
    r = subprocess.run(["node", "-e", SHOT_JS, json.dumps(todo)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    print("rendered", len(todo))


if __name__ == "__main__":
    main()
