"""Carousel E: "MCP, explained" (slug mcp_explained).

Look: soft lilac background with peach/lilac blobs, indigo ink, one hot-orange accent, a high-contrast display serif
(Gloock) + Outfit, white glossy 3D app tiles that carry the REAL brand logos (logo path drawn onto the tile face),
glossy orange cables, white UI cards with soft shadows. Not like A/B (dark glossy), C (cream + voxel), D (yellow poster).
Rules: no date, no issue number, handle on every slide, real logos only (simple-icons; OpenAI from @lobehub).

Setup:  cd media/carousels && npm i three opentype.js simple-icons @lobehub/icons-static-svg
        fonts in media/carousels/fonts: Gloock-flat.ttf (Gloock with overlaps removed via fontTools), Outfit-Regular/Bold.ttf, DMMono-Regular.ttf
Usage (repo root): NODE_PATH=$(npm root -g) python3 media/carousels/build_carousel_e.py [--no3d]
Output: media/upload_ready/carousels/mcp_explained/slide-01.png ...
"""
import json, re, subprocess, sys, threading, http.server, socketserver, functools
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SLUG = "mcp_explained"
HANDLE = "@chainofthoughts.ai"
TOTAL = 6
PORT = 8768
BG, INK, OR, LIL = "#E6DEFF", "#1A1245", "#FF5B1F", "#CDBDFF"

# ------------------------------------------------------------------------------------------------ logos
SI = ["claude", "cursor", "github", "notion", "postgresql", "python", "gmail"]
LOGOS = {}


def load_logos():
    js = ("const si=require('simple-icons');const o={};for(const k of process.argv[1].split(',')){"
          "const i=si['si'+k[0].toUpperCase()+k.slice(1)];o[k]={d:i.path,hex:'#'+i.hex}};console.log(JSON.stringify(o))")
    r = subprocess.run(["node", "-e", js, ",".join(SI)], cwd=HERE, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    logos = json.loads(r.stdout)
    svg = (HERE / "node_modules/@lobehub/icons-static-svg/icons/openai.svg").read_text()
    logos["openai"] = dict(d=" ".join(re.findall(r'<path d="([^"]+)"', svg)), hex="#0A0A0A")
    return logos


def logo(slug, s=48):
    l = LOGOS[slug]
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" style="flex:none"><path fill="{l["hex"]}" fill-rule="evenodd" d="{l["d"]}"/></svg>'


# ------------------------------------------------------------------------------------------------ 3D
GL_HTML = ('<!doctype html><meta charset="utf-8"><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js",'
           '"three/examples/jsm/":"/node_modules/three/examples/jsm/","opentype.js":"/node_modules/opentype.js/dist/opentype.mjs"}}</script>'
           '<script type="module" src="/3d/tiles.js"></script>')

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
scene.environmentIntensity = spec.env ?? 0.9;
const cam = new THREE.PerspectiveCamera(spec.fov || 28, W / H, 0.1, 200);
cam.position.set(...spec.cam); cam.lookAt(...(spec.look || [0, 0, 0]));
const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(-5, 7, 9); scene.add(key);
for (const r of spec.rim || []) { const l = new THREE.DirectionalLight(r.c, r.i); l.position.set(...r.d); scene.add(l); }
const PAL = {white: '#FFFFFF', orange: '#FF5B1F', ink: '#1A1245', lilac: '#CDBDFF'};
const material = m => new THREE.MeshPhysicalMaterial({color: new THREE.Color(PAL[m] || m), roughness: m === 'white' ? 0.16 : 0.2, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.04, reflectivity: 0.7});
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
  if (it.kind === 'cable') {
    const a = new THREE.Vector3(...it.a), b = new THREE.Vector3(...it.b), d = b.clone().sub(a), len = d.length();
    const m = new THREE.Mesh(new THREE.CylinderGeometry(it.r || .1, it.r || .1, len, 32), material(it.m || 'orange'));
    m.position.copy(a.clone().add(b).multiplyScalar(.5)); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); scene.add(m);
  } else if (it.kind === 'cube') place(new THREE.Mesh(new RoundedBoxGeometry(it.w, it.h, it.d, 10, it.rad ?? .3), material(it.m || 'orange')), it);
  else if (it.kind === 'sphere') place(new THREE.Mesh(new THREE.SphereGeometry(it.r, 96, 96), material(it.m || 'orange')), it);
  else if (it.kind === 'logo') {
    const g = new THREE.Group(); g.add(new THREE.Mesh(new RoundedBoxGeometry(2, 2, .6, 10, .42), material(it.tile || 'white')));
    const cv = document.createElement('canvas'); cv.width = cv.height = 512; const x = cv.getContext('2d');
    x.translate(256, 256); const k = 512 * (it.scale || .54) / 24; x.scale(k, k); x.translate(-12, -12); x.fillStyle = it.hex; x.fill(new Path2D(it.d), 'evenodd');
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({map: tex, transparent: true, toneMapped: false}));
    pl.position.z = .305; g.add(pl); place(g, it);
  } else if (it.kind === 'text') {
    const font = await loadFont('/fonts/Gloock-flat.ttf');
    const g = new THREE.ExtrudeGeometry(textShapes(font, it.text, it.size), {depth: it.depth ?? .5, bevelEnabled: true, bevelThickness: it.bevel ?? .1, bevelSize: it.bevel ?? .1, bevelSegments: 6, curveSegments: 16});
    g.center(); place(new THREE.Mesh(g, material(it.m || 'white')), it);
  }
}
renderer.render(scene, cam); renderer.render(scene, cam); window.__done = true;
"""

RIM = [{"c": "#ffffff", "d": [6, 3, -5], "i": 5}, {"c": "#9d8bff", "d": [-6, -2, -5], "i": 5}]
TILT = [0.1, -0.22, 0.03]


def lg(slug, p, s, rot=None, tile="white"):
    return dict(kind="logo", slug=slug, p=p, s=s, rot=rot or TILT, tile=tile)


def cab(a, b, r=.11, m="orange"):
    return dict(kind="cable", a=a, b=b, r=r, m=m)


def assets():
    A = {}
    A["e_hub"] = dict(w=1080, h=620, cam=[0, 0, 21], rim=RIM, items=[
        cab([0, 0, 0.3], [-5.6, 2.3, 0]), cab([0, 0, 0.3], [5.6, 2.3, 0]), cab([0, 0, 0.3], [-5.6, -2.4, 0]), cab([0, 0, 0.3], [5.6, -2.4, 0]),
        lg("claude", [0, 0, 0.6], 1.75), lg("github", [-5.6, 2.3, 0], 1.0), lg("notion", [5.6, 2.3, 0], 1.0),
        lg("gmail", [-5.6, -2.4, 0], 1.0), lg("postgresql", [5.6, -2.4, 0], 1.0)])
    left, right = ["claude", "cursor", "openai"], ["github", "notion", "postgresql"]
    ys = [3.4, 0, -3.4]
    tangle = [cab([-6.2, ya, -.5], [6.2, yb, -.5], .06, "ink" if (i + j) % 2 else "orange") for i, ya in enumerate(ys) for j, yb in enumerate(ys)]
    A["e_tangle"] = dict(w=1000, h=620, cam=[0, 0, 22], rim=RIM, items=tangle
        + [lg(s, [-6.2, y, 0], .95) for s, y in zip(left, ys)] + [lg(s, [6.2, y, 0], .95) for s, y in zip(right, ys)])
    A["e_hub2"] = dict(w=1000, h=620, cam=[0, 0, 22], rim=RIM, items=
        [cab([-6.2, y, 0], [0, 0, 0]) for y in ys] + [cab([6.2, y, 0], [0, 0, 0]) for y in ys]
        + [dict(kind="cube", m="orange", w=3.4, h=3.4, d=1.3, rad=.5, p=[0, 0, 0], rot=[0.1, -0.22, 0.03]),
           dict(kind="text", text="MCP", m="white", size=1.1, depth=.4, bevel=.08, p=[0.0, 0.0, 0.8], rot=[0.1, -0.22, 0.03])]
        + [lg(s, [-6.2, y, 0], .95) for s, y in zip(left, ys)] + [lg(s, [6.2, y, 0], .95) for s, y in zip(right, ys)])
    A["e_server"] = dict(w=1000, h=520, cam=[0, 0, 21], rim=RIM, items=[
        cab([0, 2.2, 0], [-5, -2.6, 0]), cab([0, 2.2, 0], [0, -2.6, 0]), cab([0, 2.2, 0], [5, -2.6, 0]),
        lg("github", [0, 2.2, 0.3], 1.25),
        dict(kind="cube", m="orange", w=2.6, h=2.0, d=1.6, rad=.45, p=[-5, -2.6, 0], rot=TILT),
        dict(kind="cube", m="ink", w=2.6, h=2.0, d=1.6, rad=.45, p=[0, -2.6, 0], rot=TILT),
        dict(kind="cube", m="lilac", w=2.6, h=2.0, d=1.6, rad=.45, p=[5, -2.6, 0], rot=TILT)])
    A["e_pair"] = dict(w=520, h=380, cam=[0, 0, 15], rim=RIM, items=[
        cab([-2.6, 0, 0], [2.6, 0, 0], .12), lg("claude", [-2.6, 0, 0.2], 1.0), lg("github", [2.6, 0, 0.2], 1.0)])
    A["e_py"] = dict(w=520, h=520, cam=[0, 0, 11], rim=RIM, items=[lg("python", [0, 0, 0], 1.55, [0.22, -0.4, 0.1])])
    for a in A.values():
        for it in a["items"]:
            if it["kind"] == "logo":
                l = LOGOS[it["slug"]]; it["d"], it["hex"] = l["d"], l["hex"]
    return A


R3D_JS = r"""
const {chromium}=require('playwright');
(async()=>{const jobs=JSON.parse(process.argv[1]);const port=process.argv[2];
const b=await chromium.launch({args:['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']});
for(const j of jobs){const p=await b.newPage({viewport:{width:j.spec.w,height:j.spec.h},deviceScaleFactor:1});
p.on('pageerror',e=>console.log('PAGEERR',e.message));
await p.goto(`http://localhost:${port}/3d/tiles.html?${encodeURIComponent(JSON.stringify(j.spec))}`);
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
    (HERE / "3d/tiles.html").write_text(GL_HTML); (HERE / "3d/tiles.js").write_text(GL_JS)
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
@font-face{font-family:GL;src:url(../../fonts/Gloock-flat.ttf)}
@font-face{font-family:OF;src:url(../../fonts/Outfit-Regular.ttf);font-weight:400}
@font-face{font-family:OFB;src:url(../../fonts/Outfit-Bold.ttf);font-weight:700}
@font-face{font-family:DM;src:url(../../fonts/DMMono-Regular.ttf)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#E6DEFF}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;color:#1A1245;font-family:OF;
 background:radial-gradient(760px 620px at 100% 0%,#FFD3BF 0%,transparent 70%),radial-gradient(900px 800px at 0% 100%,#CDBDFF 0%,transparent 68%),#E6DEFF}
.a{position:absolute}
.mono{font-family:DM;font-size:27px;letter-spacing:.06em;text-transform:uppercase}
.dot{display:inline-block;width:16px;height:16px;border-radius:50%;background:#FF5B1F;margin-right:12px;vertical-align:-1px}
.h{position:absolute;left:52px;top:108px;width:976px}
.l{font-family:GL;line-height:1.02;white-space:nowrap;letter-spacing:-.02em;color:#1A1245}
.l em{font-style:normal;color:#FF5B1F}
.sub{position:absolute;left:54px;width:960px;font-family:OF;font-size:42px;line-height:1.2;letter-spacing:-.01em;color:#3B3270}
.sub b{font-family:OFB;font-weight:700;color:#1A1245}
.swipe{position:absolute;left:52px;right:52px;top:1214px;display:flex;justify-content:space-between;align-items:center}
.foot{position:absolute;left:52px;right:52px;top:1282px;display:flex;justify-content:space-between;color:#3B3270}
.card{position:absolute;background:#fff;border-radius:32px;box-shadow:0 22px 48px rgba(26,18,69,.16)}
.num{position:absolute;width:60px;height:60px;border-radius:50%;background:#FF5B1F;color:#fff;font-family:OFB;font-weight:700;font-size:34px;display:flex;align-items:center;justify-content:center}
.lab{position:absolute;font-family:DM;font-size:26px;letter-spacing:.06em;text-transform:uppercase;color:#3B3270}
.save{display:flex;align-items:center;gap:14px;height:68px;padding:0 32px;border-radius:40px;background:#FF5B1F;color:#fff;font-family:OFB;font-weight:700;font-size:34px}
img.t3{position:absolute;filter:drop-shadow(0 28px 30px rgba(26,18,69,.28))}
"""

FIT_JS = """
document.fonts.ready.then(()=>{const els=[...document.querySelectorAll('[data-fit]')];let fs=999;
 els.forEach(e=>{e.style.fontSize='100px';const r=document.createRange();r.selectNodeContents(e);fs=Math.min(fs,+e.dataset.cap,100*(+e.dataset.fit)/r.getBoundingClientRect().width)});
 els.forEach(e=>e.style.fontSize=fs+'px');});
"""

GRAIN = ('<svg class="a" width="1080" height="1350" style="mix-blend-mode:multiply;opacity:.16"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/>'
         '<feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1350" filter="url(#g)"/></svg>')
ARROW = '<svg width="150" height="34" viewBox="0 0 150 34" fill="none" stroke="#FF5B1F" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17H145M126 3L145 17L126 31"/></svg>'
BOOK = '<svg width="28" height="34" viewBox="0 0 34 40" fill="currentColor"><path d="M5 2H29V38L17 28L5 38Z"/></svg>'
TICK = '<svg width="38" height="38" viewBox="0 0 38 38" fill="none" stroke="#FF5B1F" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" style="flex:none"><path d="M6 20L15 29L32 9"/></svg>'


def t3(name, x, y, w):
    return f'<img class="t3" src="../../assets/{name}.png" style="left:{x}px;top:{y}px;width:{w}px">'


def em(t):
    return f"<em>{t}</em>"


def b(t):
    return f"<b>{t}</b>"


def slide(n, l1, l2, sub, hero, *, cover=False, last=False, cap=118):
    meta = (f'<div class="a mono" style="left:52px;top:52px"><span class="dot"></span>MCP explained</div>'
            f'<div class="a mono" style="right:52px;top:52px;opacity:.7">AI engineering</div>')
    head = (f'<div class="h" style="top:{120 if cover else 112}px"><div class="l" data-fit="960" data-cap="{cap}">{l1}</div>'
            f'<div class="l" data-fit="960" data-cap="{cap}">{l2}</div></div>')
    subh = f'<div class="sub" style="top:{sub[0]}px">{sub[1]}</div>'
    right = f'<div class="save">{BOOK} Save</div>' if last else ARROW
    swipe = f'<div class="swipe"><span class="mono" style="color:#3B3270">{"Save for later" if last else "Swipe"}</span>{right}</div>'
    foot = f'<div class="foot mono"><span>{HANDLE}</span><span>{n:02d} / {TOTAL:02d}</span></div>'
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="s">{meta}{head}{subh}{hero}{swipe}{foot}{GRAIN}</div><script>{FIT_JS}</script>')


# ------------------------------------------------------------------------------------------------ slides
def e1():
    return slide(1, "MCP,", f"{em('explained.')}", (585, "A standard plug between AI apps and your tools."), t3("e_hub", 0, 640, 1080), cover=True, cap=230)


def e2():
    labs = (f'<div class="lab" style="left:92px;top:560px">AI apps</div><div class="lab" style="right:92px;top:560px">Tools</div>')
    note = f'<div class="a" style="left:0;right:0;top:1146px;text-align:center;font-family:OFB;font-weight:700;font-size:36px">3 apps × 3 tools = {em("9")} custom links</div>'
    return slide(2, "Without MCP,", f"it's {em('all glue.')}", (372, "Every AI app needs custom code for every tool."), labs + t3("e_tangle", 40, 560, 1000) + note)


def e3():
    labs = (f'<div class="lab" style="left:92px;top:560px">AI apps</div><div class="lab" style="right:92px;top:560px">Tools</div>')
    note = f'<div class="a" style="left:0;right:0;top:1146px;text-align:center;font-family:OFB;font-weight:700;font-size:36px">One standard = {em("6")} links, not 9</div>'
    return slide(3, "With MCP,", f"it's {em('one plug.')}", (372, "Apps speak MCP. Tools speak MCP."), labs + t3("e_hub2", 40, 560, 1000) + note)


def e4():
    cards = ""
    for i, (t, d, x) in enumerate([("Tools", "Actions it can run", 52), ("Resources", "Data it can read", 382), ("Prompts", "Templates to reuse", 712)]):
        cards += (f'<div class="card" style="left:{x}px;top:1010px;width:316px;height:158px;padding:20px 24px;border-radius:28px">'
                  f'<div style="font-family:OFB;font-weight:700;font-size:38px;color:#FF5B1F">{t}</div>'
                  f'<div style="margin-top:6px;font-family:OF;font-size:32px;line-height:1.15;color:#3B3270">{d}</div></div>')
    lab = f'<div class="lab" style="left:0;right:0;text-align:center;top:500px">An MCP server, like GitHub\'s</div>'
    return slide(4, "A server offers", f"{em('three things.')}", (372, "What an AI app can do, read and reuse."), lab + t3("e_server", 40, 500, 1000) + cards)


def e5():
    steps = ["You ask: what's in my open PRs?", "Claude picks the GitHub tool", "The MCP server runs it", "The result goes back to Claude", "Claude answers in plain words"]
    cells = ""
    for i, t in enumerate(steps):
        col, row = i % 2, i // 2
        x, y = 52 + col * 496, 470 + row * 236
        cells += (f'<div class="card" style="left:{x}px;top:{y}px;width:480px;height:212px;padding:24px 28px 24px 100px;display:flex;align-items:center">'
                  f'<div style="font-family:OFB;font-weight:700;font-size:37px;line-height:1.12;letter-spacing:-.015em">{t}</div></div>'
                  f'<div class="num" style="left:{x + 24}px;top:{y + 26}px">{i + 1}</div>')
    cells += t3("e_pair", 548, 942, 480)
    return slide(5, "One request,", f"{em('five steps.')}", (372, "What happens when Claude uses an MCP server."), cells)


def e6():
    rows = ["Pick one server: GitHub, Notion or Postgres", "Add it to Claude or Cursor", "Ask it something real", "Then build your own with the Python SDK"]
    items = "".join(f'<div style="display:flex;align-items:center;gap:18px;margin-top:{0 if i == 0 else 40}px;font-family:OFB;font-weight:700;font-size:39px;line-height:1.1;letter-spacing:-.015em">{TICK}<span>{r}</span></div>' for i, r in enumerate(rows))
    card = f'<div class="card" style="left:52px;top:500px;width:690px;height:560px;padding:50px 40px">{items}</div>'
    chips = (f'<div class="a" style="left:772px;top:760px;display:flex;flex-direction:column;gap:20px;align-items:center">'
             f'<div class="card" style="position:relative;width:118px;height:118px;border-radius:30px;display:flex;align-items:center;justify-content:center">{logo("claude", 64)}</div>'
             f'<div class="card" style="position:relative;width:118px;height:118px;border-radius:30px;display:flex;align-items:center;justify-content:center">{logo("cursor", 64)}</div></div>')
    return slide(6, "Start with", f"{em('one server.')}", (372, "Connect one today. Build your own next."), card + t3("e_py", 740, 480, 290) + chips, last=True)


SLIDES = [e1, e2, e3, e4, e5, e6]


def main():
    global LOGOS
    LOGOS = load_logos()
    if "--no3d" not in sys.argv:
        render_assets()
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
