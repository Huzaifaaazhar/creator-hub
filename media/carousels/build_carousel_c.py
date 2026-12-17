"""Carousel C: "AI automation in 5 tools" (slug ai_automation_stack).

Look: printed paper + ink + emerald green + marker yellow, a matte voxel robot mascot (three.js),
hard-shadow sticker cards, real brand logos, blueprint meta marks. Deliberately NOT like A (dark navy 3D)
or B (plum glossy 3D). Rule from the user: every new carousel differs in design AND colour from the last.

Logos: simple-icons (npm) for everything it has; OpenAI is not in simple-icons any more, so its mark comes
from @lobehub/icons-static-svg. Never hand-draw a brand logo.

One-time setup:  cd media/carousels && npm i three opentype.js simple-icons @lobehub/icons-static-svg
Usage (repo root): NODE_PATH=$(npm root -g) python3 media/carousels/build_carousel_c.py [--no3d]
Output: media/upload_ready/carousels/ai_automation_stack/slide-01.png ...
"""
import json, re, subprocess, sys, threading, http.server, socketserver, functools
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SLUG = "ai_automation_stack"
HANDLE = "@chainofthoughts.ai"
DATE = "17.12.2026"
ISSUE = "Nº 03"
TOTAL = 6
PORT = 8766

PAPER, INK, GREEN, MARK, CARD = "#EFE8D8", "#10140F", "#0E8F50", "#FFD84A", "#FBF6EA"

# ------------------------------------------------------------------------------------------------ 3D (voxel robot)
VOXEL_HTML = ('<!doctype html><meta charset="utf-8"><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js",'
              '"three/examples/jsm/":"/node_modules/three/examples/jsm/"}}</script><script type="module" src="/3d/voxel.js"></script>')

VOXEL_JS = r"""
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
const spec = JSON.parse(decodeURIComponent(location.search.slice(1)));
const W = spec.w, H = spec.h, P = spec.pose || {};
const renderer = new THREE.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true});
renderer.setSize(W, H); renderer.setPixelRatio(1); renderer.setClearColor(0x000000, 0);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
document.body.style.margin = 0; document.body.style.background = 'transparent'; document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture;
scene.environmentIntensity = 0.55;
const cam = new THREE.PerspectiveCamera(spec.fov || 26, W / H, 0.1, 200);
cam.position.set(...(spec.cam || [3.2, 6, 26])); cam.lookAt(...(spec.look || [0, 5.4, 0]));
const key = new THREE.DirectionalLight(0xfff0d8, 2.6); key.position.set(-4, 17, 8); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 7; key.shadow.bias = -0.0006;
Object.assign(key.shadow.camera, {left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 60}); scene.add(key);
const fill = new THREE.DirectionalLight(0xcfe0ff, 0.7); fill.position.set(8, 4, 6); scene.add(fill);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), new THREE.ShadowMaterial({opacity: 0.3}));
ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

const C = 0.32, geo = new RoundedBoxGeometry(C * .96, C * .96, C * .96, 3, .04), mats = {};
const mat = (hex, j) => mats[hex + j] || (mats[hex + j] = new THREE.MeshStandardMaterial({color: new THREE.Color(hex).offsetHSL(0, 0, j), roughness: .74, metalness: 0}));
let seed = spec.seed || 7; const rnd = () => (seed = seed * 16807 % 2147483647, (seed - 1) / 2147483646);
function box(g, x0, y0, z0, nx, ny, nz, hex, jit = .035) {
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) for (let k = 0; k < nz; k++) {
    if (i > 0 && i < nx - 1 && j > 0 && j < ny - 1 && k > 0 && k < nz - 1) continue;
    const m = new THREE.Mesh(geo, mat(hex, Math.round((rnd() - .5) * 2 * jit * 100) / 100));
    m.position.set((x0 + i + .5) * C, (y0 + j + .5) * C, (z0 + k + .5) * C); m.castShadow = true; m.receiveShadow = true; g.add(m);
  }
}
const G = spec.green || '#16A864', DARK = '#17201A', CREAM = '#F2EAD8', GREY = '#9A968B', YEL = '#FFD84A';
const robot = new THREE.Group();
box(robot, -3, 0, -1, 2, 4, 2, G); box(robot, 1, 0, -1, 2, 4, 2, G);              // legs
box(robot, -3, 0, 1, 2, 1, 1, G); box(robot, 1, 0, 1, 2, 1, 1, G);                // toes
box(robot, -4, 4, -2, 8, 6, 4, G);                                                 // torso
box(robot, -2, 6, 2, 4, 3, 1, DARK); box(robot, -1, 7, 3, 1, 1, 1, CREAM); box(robot, 1, 7, 3, 1, 1, 1, YEL);  // chest screen
box(robot, -4, 10, -3, 8, 6, 6, G);                                                // head
box(robot, -3, 12, 3, 6, 3, 1, DARK); box(robot, -2, 13, 4, 1, 1, 1, CREAM); box(robot, 1, 13, 4, 1, 1, 1, CREAM);  // visor + eyes
box(robot, -1, 16, -1, 2, 3, 2, G); box(robot, -1, 19, -1, 2, 1, 2, YEL);        // antenna
function arm(side, ang, fwd) {
  const g = new THREE.Group(); box(g, -1, -6, -1, 2, 7, 2, G); box(g, -1, -6, -1, 2, 1, 2, CREAM);
  g.position.set(side * 5 * C, 9 * C, 0); g.rotation.set(-(fwd || 0), 0, side * (ang || 0)); robot.add(g);
}
arm(1, P.ar, P.fr); arm(-1, P.al, P.fl);
if (P.crate) { const c = new THREE.Group(); box(c, -3, 5, 2, 6, 4, 5, GREY, .05); box(c, -3, 8, 2, 6, 1, 5, '#8A867B', .03); robot.add(c); }
if (P.sparks) for (const [x, y] of [[-7, 18], [7, 18], [0, 23]]) { const s = new THREE.Group(); box(s, x, y, 0, 1, 3, 1, YEL, .02); box(s, x, y - 2, 0, 1, 1, 1, YEL, .02); robot.add(s); }
robot.rotation.y = P.rotY || 0; scene.add(robot);
if (P.confetti) for (let i = 0; i < 26; i++) {
  const s = (.55 + rnd() * .6) * C * 2, m = new THREE.Mesh(new RoundedBoxGeometry(s, s, s, 2, .03),
    mat([G, YEL, '#10140F', CREAM, '#E8402A'][i % 5], 0));
  m.position.set((rnd() - .5) * 8, 3.5 + rnd() * 4.4, (rnd() - .4) * 5); m.rotation.set(rnd() * 6, rnd() * 6, rnd() * 6); m.castShadow = true; scene.add(m);
}
for (let i = 0; i < (spec.debris ?? 9); i++) {
  const x = (rnd() - .5) * 20, z = (rnd() - .3) * 8; if (Math.abs(x) < 4.6 && z > -2.2 && z < 3.2) continue;
  const s = (.5 + rnd() * .7) * C * 2, m = new THREE.Mesh(new RoundedBoxGeometry(s, s, s, 2, .03), mat(i % 3 ? GREY : G, 0));
  m.position.set(x, s / 2, z); m.rotation.y = rnd() * 3; m.castShadow = true; m.receiveShadow = true; scene.add(m);
}
renderer.render(scene, cam); renderer.render(scene, cam); window.__done = true;
"""

CAM = [2.0, 4.6, 16.5]
POSES = {
    "c_wave":  dict(ar=2.7, al=0.12, rotY=-0.28),
    "c_point": dict(ar=1.5, al=0.1, rotY=0.32),
    "c_show":  dict(fr=1.3, fl=1.3, ar=0.12, al=0.12, rotY=-0.4),
    "c_idea":  dict(ar=2.8, al=0.1, rotY=0.22, sparks=True),
    "c_crate": dict(fr=1.3, fl=1.3, ar=0.1, al=0.1, rotY=0.35, crate=True),
    "c_cheer": dict(ar=2.7, al=2.7, rotY=0.05, confetti=True),
}
ASSETS = {k: dict(w=1100, h=1100, cam=CAM, look=[0, 3.4, 0], fov=26, pose=v, seed=11 + i) for i, (k, v) in enumerate(POSES.items())}
ASSETS["c_cheer"].update(cam=[1.5, 5.4, 21], look=[0, 4.3, 0])

R3D_JS = r"""
const {chromium}=require('playwright');
(async()=>{const jobs=JSON.parse(process.argv[1]);const port=process.argv[2];
const b=await chromium.launch({args:['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']});
for(const j of jobs){const p=await b.newPage({viewport:{width:j.spec.w,height:j.spec.h},deviceScaleFactor:1});
p.on('pageerror',e=>console.log('PAGEERR',e.message));
await p.goto(`http://localhost:${port}/3d/voxel.html?${encodeURIComponent(JSON.stringify(j.spec))}`);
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
    (HERE / "3d/voxel.html").write_text(VOXEL_HTML); (HERE / "3d/voxel.js").write_text(VOXEL_JS)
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
SI = ["claude", "googlegemini", "gmail", "googleforms", "whatsapp", "telegram", "n8n", "zapier", "make",
      "supabase", "notion", "airtable", "googlesheets", "vercel", "github", "docker"]
MONO = {"vercel", "github", "notion", "openai"}          # black marks: draw in ink
DARK_TILE = {"n8n"}                                       # pale marks: sit on an ink tile


def load_logos():
    js = ("const si=require('simple-icons');const o={};for(const k of process.argv[1].split(',')){"
          "const i=si['si'+k[0].toUpperCase()+k.slice(1)];o[k]={d:i.path,hex:i.hex}};console.log(JSON.stringify(o))")
    r = subprocess.run(["node", "-e", js, ",".join(SI)], cwd=HERE, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    logos = json.loads(r.stdout)
    svg = (HERE / "node_modules/@lobehub/icons-static-svg/icons/openai.svg").read_text()
    logos["openai"] = dict(d=" ".join(re.findall(r'<path d="([^"]+)"', svg)), hex="10140F")
    return logos


LOGOS = {}


def logo(slug, s=56):
    l = LOGOS[slug]; c = INK if slug in MONO else "#" + l["hex"]
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" style="flex:none"><path fill="{c}" fill-rule="evenodd" d="{l["d"]}"/></svg>'


def chip(slug, label):
    dark = slug in DARK_TILE
    return (f'<div class="chip" style="{"background:%s;color:%s" % (INK, PAPER) if dark else ""}">{logo(slug, 50)}<span>{label}</span></div>')


def sq(slug, s=96, extra=""):
    dark = slug in DARK_TILE
    return (f'<div class="sq" style="width:{s}px;height:{s}px;{"background:" + INK + ";" if dark else ""}{extra}">{logo(slug, int(s * .56))}</div>')


# ------------------------------------------------------------------------------------------------ page chrome
CSS = """
@font-face{font-family:BS;src:url(../../fonts/BigShoulders-Bold-flat.ttf);font-weight:700}
@font-face{font-family:GM;src:url(../../fonts/GeistMono-Bold.ttf);font-weight:700}
@font-face{font-family:IS;src:url(../../fonts/InstrumentSans-Regular.ttf);font-weight:400}
@font-face{font-family:ISB;src:url(../../fonts/InstrumentSans-Bold.ttf);font-weight:700}
@font-face{font-family:SF;src:url(../../fonts/InstrumentSerif-Regular.ttf)}
@font-face{font-family:SFI;src:url(../../fonts/InstrumentSerif-Italic.ttf)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#EFE8D8}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;background:#EFE8D8;color:#10140F;font-family:IS}
.a{position:absolute}
.mono{font-family:GM;font-weight:700;font-size:27px;letter-spacing:.05em;text-transform:uppercase;line-height:1.32}
.frame{position:absolute;inset:22px;border:3px solid #0E8F50}
.hd{position:absolute;left:44px;top:128px;width:992px}
.l1,.l2{font-family:BS;font-weight:700;text-transform:uppercase;white-space:nowrap;line-height:.9;letter-spacing:.005em}
.l1{color:#10140F;padding-left:6px}
.l2{background:#0E8F50;color:#EFE8D8;width:992px;padding:10px 26px 0 26px;margin-top:6px}
.sub{position:absolute;left:52px;width:960px;font-family:SF;font-size:46px;line-height:1.14;color:#10140F;letter-spacing:-.005em}
.mk{background:linear-gradient(transparent 56%,#FFD84A 56% 94%,transparent 94%);padding:0 5px;margin:0 -2px}
.cap{position:absolute;left:52px;right:52px;top:1186px;height:78px;display:flex;align-items:center;gap:26px}
.cap i{flex:1;border-top:3px solid #10140F}
.cap span{font-family:SFI;font-size:48px;white-space:nowrap;letter-spacing:-.005em}
.foot{position:absolute;left:52px;right:52px;top:1282px;display:flex;justify-content:space-between}
.card{position:absolute;background:#FBF6EA;border:3px solid #10140F;border-radius:26px;box-shadow:9px 9px 0 #10140F}
.sq{display:flex;align-items:center;justify-content:center;background:#FBF6EA;border:3px solid #10140F;border-radius:24px;box-shadow:6px 6px 0 #10140F}
.chip{display:flex;align-items:center;gap:14px;height:82px;padding:0 26px 0 16px;border-radius:22px;background:#FBF6EA;border:3px solid #10140F;box-shadow:6px 6px 0 #10140F;font-family:ISB;font-weight:700;font-size:34px;letter-spacing:-.01em;white-space:nowrap}
.badge{position:absolute;width:56px;height:56px;border-radius:50%;background:#0E8F50;color:#EFE8D8;border:3px solid #10140F;display:flex;align-items:center;justify-content:center;font-family:GM;font-weight:700;font-size:30px}
.tag{display:inline-block;font-family:GM;font-weight:700;font-size:24px;letter-spacing:.06em;padding:3px 12px;border-radius:8px;background:#FFD84A;color:#10140F;border:2px solid #10140F}
.pill{display:flex;align-items:center;gap:14px;height:70px;padding:0 30px;border-radius:40px;background:#0E8F50;color:#EFE8D8;border:3px solid #10140F;box-shadow:5px 5px 0 #10140F;font-family:GM;font-weight:700;font-size:30px;letter-spacing:.05em;text-transform:uppercase;white-space:nowrap}
img.rb{position:absolute}
"""

FIT_JS = """
document.fonts.ready.then(()=>{document.querySelectorAll('[data-fit]').forEach(e=>{
  const w=+e.dataset.fit,cap=+e.dataset.cap||999;e.style.fontSize='100px';
  const r=document.createRange();r.selectNodeContents(e);const bw=r.getBoundingClientRect().width;
  e.style.fontSize=Math.min(cap,100*w/bw)+'px';});});
"""

PAPER_TEX = ('<svg class="a" width="1080" height="1350" style="mix-blend-mode:multiply;opacity:.42"><filter id="p"><feTurbulence type="fractalNoise" baseFrequency=".011 .019" numOctaves="4" seed="9"/>'
             '<feColorMatrix values="0 0 0 0 .62  0 0 0 0 .5  0 0 0 0 .32  0 0 0 .95 -.3"/></filter><rect width="1080" height="1350" filter="url(#p)"/></svg>'
             '<svg class="a" width="1080" height="1350" style="mix-blend-mode:multiply;opacity:.28"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="2"/>'
             '<feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1350" filter="url(#g)"/></svg>'
             '<div class="a" style="inset:0;background:radial-gradient(130% 100% at 50% 45%,transparent 60%,rgba(110,80,40,.2) 100%)"></div>')

CROSS = '<svg width="34" height="34" viewBox="0 0 34 34" stroke="#0E8F50" stroke-width="4" stroke-linecap="square"><path d="M17 3V31M3 17H31"/></svg>'
HAIR = ('<svg width="260" height="48" viewBox="0 0 260 48" fill="none" stroke="#0E8F50" stroke-width="3"><path d="M0 24H88M172 24H260"/>'
        '<circle cx="130" cy="24" r="14"/><path d="M130 4V44M110 24H150"/></svg>')
ARROW = '<svg width="150" height="34" viewBox="0 0 150 34" fill="none" stroke="#0E8F50" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17H145M126 3L145 17L126 31"/></svg>'
BOOK = '<svg width="30" height="36" viewBox="0 0 34 40" fill="currentColor"><path d="M5 2H29V38L17 28L5 38Z"/></svg>'
CHECK = '<svg width="38" height="38" viewBox="0 0 38 38" fill="none" stroke="#16A864" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M6 20L15 29L32 9"/></svg>'
DOWN = '<svg width="44" height="54" viewBox="0 0 44 54" fill="none" stroke="#0E8F50" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M22 3V47M6 31L22 49L38 31"/></svg>'


def rb(name, x, y, w):
    return f'<img class="rb" src="../../assets/{name}.png" style="left:{x}px;top:{y}px;width:{w}px">'


def slide(n, l1, l2, sub, hero, cap, mode, cover=False, last=False, cap_l1=200, cap_l2=200):
    corners = "".join(f'<div class="a" style="left:{x}px;top:{y}px">{CROSS}</div>' for x, y in [(5, 5), (1041, 5), (5, 1311), (1041, 1311)])
    mid = (f'<div class="a mono" style="left:0;right:0;top:50px;text-align:center;color:{INK}">{HANDLE}</div>' if cover
           else f'<div class="a" style="left:410px;top:42px">{HAIR}</div>')
    meta = (f'<div class="a mono" style="left:52px;top:46px">Slide {n:02d} / {TOTAL:02d}<br>{mode}</div>'
            f'<div class="a mono" style="right:52px;top:46px;text-align:right">{ISSUE}<br>{DATE}</div>')
    head = (f'<div class="hd"><div class="l1" data-fit="930" data-cap="{cap_l1}">{l1}</div>'
            f'<div class="l2" data-fit="938" data-cap="{cap_l2}">{l2}</div></div>')
    subh = f'<div class="sub" style="top:{sub[0]}px">{sub[1]}</div>' if sub else ""
    right = (f'<div style="display:flex;align-items:center;gap:20px"><span class="pill" style="height:72px">{BOOK} Save</span></div>' if last else f'<div>{ARROW}</div>')
    capb = f'<div class="cap"><i></i><span>{cap}</span><i style="flex:.0;width:0;border:0"></i>{right if not cover else ""}</div>'
    if cover:
        capb = f'<div class="cap"><i></i><span>{cap}</span><i style="flex:0 0 0;border:0"></i>{ARROW}</div>'
    foot = f'<div class="foot mono"><span>{HANDLE}</span><span>{n:02d} / {TOTAL:02d}</span></div>'
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="s">{PAPER_TEX}<div class="frame"></div>{corners}{meta}{mid}'
            f'{head}{subh}{hero}{capb}{foot}</div><script>{FIT_JS}</script>')


def mk(t):
    return f'<span class="mk">{t}</span>'


# ------------------------------------------------------------------------------------------------ slides
def c1():
    tiles = [("gmail", 48, 560, -7, 1), ("claude", 36, 800, 6, 3), ("vercel", 70, 1030, -5, 5),
             ("n8n", 836, 590, 7, 2), ("supabase", 846, 850, -6, 4)]
    t = "".join(f'<div class="a" style="left:{x}px;top:{y}px;transform:rotate({r}deg)">{sq(s, 176)}'
                f'<div class="badge" style="left:-18px;top:-18px">{k}</div></div>' for s, x, y, r, k in tiles)
    hero = rb("c_wave", 190, 500, 700) + t
    return slide(1, "AI AUTOMATION", "IN 5 TOOLS.", None, hero, "Swipe for the stack", "Stack: starter", cover=True, cap_l1=300, cap_l2=300)


def c2():
    email = (f'<div class="card" style="left:446px;top:650px;width:590px;height:292px;padding:22px 28px">'
             f'<div style="display:flex;align-items:center;justify-content:space-between">'
             f'<div style="display:flex;align-items:center;gap:14px">{logo("gmail", 50)}<span class="mono" style="font-size:27px">New email</span></div>'
             f'<span class="tag">Example</span></div>'
             f'<div style="margin-top:20px;font-family:ISB;font-weight:700;font-size:32px;color:#5C6258">From: Sara, Acme Co</div>'
             f'<div style="margin-top:8px;font-family:ISB;font-weight:700;font-size:44px;letter-spacing:-.02em;line-height:1.05">Pricing for 20 seats?</div>'
             f'<div style="margin-top:12px;font-family:IS;font-size:34px;color:#3A4038;line-height:1.15">Can you send a quote by Friday?</div></div>')
    link = f'<div class="a" style="left:718px;top:950px">{DOWN}</div>'
    pill = f'<div class="a pill" style="left:446px;top:1010px;width:590px;justify-content:center">&#9654; Workflow starts</div>'
    row = (f'<div class="a" style="left:446px;top:1100px;display:flex;align-items:center;gap:20px">'
           f'<span style="font-family:SFI;font-size:44px">also:</span>{sq("googleforms", 82)}{sq("whatsapp", 82)}{sq("telegram", 82)}</div>')
    hero = rb("c_point", -30, 650, 480) + email + link + pill + row
    return slide(2, "STEP 01:", "THE TRIGGER", (530, f"Something happens first: an {mk('email lands')}, a form is filled, a message arrives."),
                 hero, "No trigger, no automation.", "Stack: trigger")


def node(slug, label, x, y, k):
    return (f'<div class="a" style="left:{x}px;top:{y}px;width:252px;height:112px;background:{CARD};border:3px solid {INK};border-radius:22px;'
            f'box-shadow:6px 6px 0 {INK};display:flex;align-items:center;gap:14px;padding:0 18px">{logo(slug, 52)}'
            f'<span style="font-family:ISB;font-weight:700;font-size:32px;line-height:1.05;letter-spacing:-.01em">{label}</span></div>'
            f'<div class="badge" style="left:{x-16}px;top:{y-16}px;width:48px;height:48px;font-size:26px">{k}</div>')


def c3():
    dots = f'<div class="a" style="left:46px;top:700px;width:638px;height:372px;background-image:radial-gradient(#10140F33 2px,transparent 2.5px);background-size:30px 30px"></div>'
    canvas = (f'<div class="card" style="left:40px;top:650px;width:650px;height:424px;overflow:hidden"></div>{dots}'
              f'<div class="a" style="left:66px;top:664px;display:flex;align-items:center;gap:14px">{logo("n8n", 44)}'
              f'<span class="mono" style="font-size:27px">n8n workflow</span></div>')
    arrows = ('<svg class="a" style="left:0;top:0" width="1080" height="1350" fill="none" stroke="#0E8F50" stroke-width="5" stroke-dasharray="3 12" stroke-linecap="round">'
              '<path d="M320 806H410"/><path d="M552 868V950"/><path d="M410 1004H320"/>'
              '<path d="M398 794L414 806L398 818M540 940L552 956L564 940M334 992L318 1004L334 1016" stroke-dasharray="none"/></svg>')
    nodes = (node("gmail", "Email<br>arrives", 66, 750, 1) + node("claude", "AI<br>decides", 428, 750, 2)
             + node("googlesheets", "Row<br>saved", 428, 950, 3) + node("gmail", "Reply<br>sent", 66, 950, 4))
    chips = f'<div class="a" style="left:40px;top:1090px;display:flex;gap:22px">{chip("n8n", "n8n")}{chip("zapier", "Zapier")}{chip("make", "Make")}</div>'
    hero = canvas + arrows + nodes + chips + rb("c_show", 640, 700, 430)
    return slide(3, "STEP 02:", "THE ORCHESTRATOR", (530, f"{mk('n8n, Zapier or Make')} wires the steps together."),
                 hero, "It connects. It doesn't think.", "Stack: orchestrator")


def c4():
    chips = f'<div class="a" style="left:40px;top:640px;display:flex;gap:22px">{chip("claude", "Claude")}{chip("openai", "OpenAI")}{chip("googlegemini", "Gemini")}</div>'
    prompt = (f'<div class="card" style="left:352px;top:758px;width:688px;height:190px;padding:20px 28px">'
              f'<div class="mono" style="color:{GREEN};font-size:26px">Prompt</div>'
              f'<div style="margin-top:8px;font-family:ISB;font-weight:700;font-size:37px;letter-spacing:-.015em;line-height:1.1">Read this email. Is it a sales lead? Answer in JSON.</div></div>')
    down = f'<div class="a" style="left:672px;top:950px;transform:scale(.8)">{DOWN}</div>'
    out = (f'<div class="card" style="left:352px;top:992px;width:688px;height:168px;padding:18px 28px;background:{INK};color:{PAPER}">'
           f'<div class="mono" style="color:{MARK};font-size:26px">Output</div>'
           f'<div style="margin-top:10px;font-family:GM;font-weight:700;font-size:33px;line-height:1.28">{{ "lead": true,<br>&nbsp;&nbsp;"topic": "pricing" }}</div></div>')
    hero = chips + rb("c_idea", -50, 735, 450) + prompt + down + out
    return slide(4, "STEP 03:", "THE BRAIN", (530, f"A model reads the text and {mk('decides what to do')}."),
                 hero, "You write the rules. It makes the call.", "Stack: brain")


def c5():
    rows = [("101", "pricing", "sent"), ("102", "support", "sent"), ("103", "spam", "skipped")]
    tr = "".join(f'<div style="display:flex;gap:0;padding:10px 0;border-top:2px solid #10140F33;font-family:ISB;font-weight:700;font-size:34px">'
                 f'<span style="width:100px;color:#5C6258">{a}</span><span style="width:210px">{b}</span><span style="color:{"#0E8F50" if c == "sent" else "#B3261E"}">{c}</span></div>' for a, b, c in rows)
    table = (f'<div class="card" style="left:470px;top:650px;width:566px;height:374px;padding:20px 28px">'
             f'<div style="display:flex;align-items:center;justify-content:space-between"><div style="display:flex;align-items:center;gap:14px">{logo("supabase", 48)}'
             f'<span class="mono" style="font-size:27px">Table: runs</span></div><span class="tag">Example</span></div>'
             f'<div style="display:flex;margin-top:18px;padding-bottom:8px;font-family:GM;font-weight:700;font-size:25px;color:#5C6258;letter-spacing:.05em"><span style="width:100px">ID</span><span style="width:210px">TOPIC</span><span>STATUS</span></div>{tr}</div>')
    chips = f'<div class="a" style="left:40px;top:1068px;display:flex;gap:22px">{chip("supabase", "Supabase")}{chip("notion", "Notion")}{chip("airtable", "Airtable")}</div>'
    hero = rb("c_crate", -50, 640, 560) + table + chips
    return slide(5, "STEP 04:", "THE MEMORY", (530, f"Save every run in a database, so you can {mk('debug it')}."),
                 hero, "If it isn't saved, it didn't happen.", "Stack: memory")


def c6():
    term = (f'<div class="card" style="left:472px;top:650px;width:564px;height:292px;background:{INK};color:{PAPER};padding:20px 28px">'
            f'<div style="display:flex;gap:10px;margin-bottom:18px"><i style="width:18px;height:18px;border-radius:50%;background:#E8402A"></i><i style="width:18px;height:18px;border-radius:50%;background:{MARK}"></i><i style="width:18px;height:18px;border-radius:50%;background:#16A864"></i></div>'
            f'<div style="font-family:GM;font-weight:700;font-size:32px;line-height:1.5"><div style="color:{MARK}">$ git push origin main</div>'
            f'<div style="display:flex;align-items:center;gap:12px">{CHECK}<span>build passed</span></div>'
            f'<div style="display:flex;align-items:center;gap:12px">{CHECK}<span>flow is live</span></div></div></div>')
    chips = (f'<div class="a" style="left:472px;top:1018px;display:flex;align-items:center;gap:20px"><span style="font-family:SFI;font-size:44px">ship on:</span>'
             f'{sq("vercel", 96)}{sq("github", 96)}{sq("docker", 96)}</div>')
    hero = rb("c_cheer", -20, 580, 600) + term + chips
    return slide(6, "STEP 05:", "SHIP IT.", (530, f"Push the flow live and let it run. {mk('Start small')}."),
                 hero, "Ship one flow first.", "Stack: ship", last=True)


SLIDES = [c1, c2, c3, c4, c5, c6]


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
