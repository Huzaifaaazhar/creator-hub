"""Carousel G: "Workflow vs agent" (slug workflow_vs_agent).

Look: white split compare cards. White page with a faint dot grid, two pale cards per slide (cobalt blue = workflow,
signal coral = agent), a black VS badge on the seam, a huge condensed headline (Smooch Sans with a faux-bold stroke),
Bricolage Grotesque titles, Instrument Sans body, Geist Mono labels. Glossy 3D heroes: blue cube chains (fixed steps)
vs coral sphere webs (the model picks). Different from A/B (navy/plum glossy), C (cream voxel), D (yellow poster),
E (lilac tiles), F (black + orange blocks). Rules: no date, no issue number, handle on every slide, real logos only.

Reuses the 3D page + renderer from build_carousel_e.py (cube, sphere, cable, logo kinds, any hex colour).
Setup: cd media/carousels && npm i three opentype.js simple-icons @lobehub/icons-static-svg
       fonts in media/carousels/fonts: SmoochSans-Medium, BricolageGrotesque-Bold, InstrumentSans-Regular/Bold, GeistMono-Bold
Usage (repo root): NODE_PATH=$(npm root -g) python3 media/carousels/build_carousel_g.py [--no3d]
Output: media/upload_ready/carousels/workflow_vs_agent/slide-01.png ...
"""
import json, subprocess, sys, threading, http.server, socketserver, functools
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_carousel_e as E

HERE, ROOT = E.HERE, E.ROOT
SLUG = "workflow_vs_agent"
HANDLE = "@chainofthoughts.ai"
TOTAL = 6
PORT = 8770
BL, CO, INK = "#2347FF", "#FF3D5A", "#0D0F14"
BL_T, CO_T = "#E3E9FF", "#FFE3E8"          # pale card tints
SI = ["n8n", "claude", "gmail", "googlesheets", "googleforms", "github"]
DARKTILE = {"n8n"}
E.SI = SI
LOGOS = {}


def logo(slug, s=50):
    l = LOGOS[slug]
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" style="flex:none"><path fill="{l["hex"]}" fill-rule="evenodd" d="{l["d"]}"/></svg>'


def tile(slug, s=84):
    bg = INK if slug in DARKTILE else "#fff"
    return (f'<div style="width:{s}px;height:{s}px;border-radius:22px;background:{bg};display:flex;align-items:center;justify-content:center;flex:none;'
            f'box-shadow:0 8px 20px rgba(13,15,20,.16)">{logo(slug, int(s * .56))}</div>')


# ------------------------------------------------------------------------------------------------ 3D
RIM = [{"c": "#ffffff", "d": [6, 3, -5], "i": 5}, {"c": "#8aa4ff", "d": [-6, -2, -5], "i": 4}]
TILT = [0.12, -0.25, 0.03]


def cube(x, y, m=BL, s=2.0, z=0):
    return dict(kind="cube", m=m, w=s, h=s, d=s * .7, rad=s * .22, p=[x, y, z], rot=TILT)


def ball(x, y, r, m=CO, z=0):
    return dict(kind="sphere", m=m, r=r, p=[x, y, z])


def cab(a, b, r=.13, m=BL):
    return dict(kind="cable", a=a + [0], b=b + [0], r=r, m=m)


def lg(slug, x, y, s=1.0):
    l = LOGOS[slug]
    return dict(kind="logo", p=[x, y, .3], s=s, rot=TILT, tile="#0D0F14" if slug in DARKTILE else "white", d=l["d"], hex=l["hex"])


def assets():
    A = {}
    xs = [-5.4, -1.8, 1.8, 5.4]
    A["g_chain"] = dict(w=520, h=330, cam=[0, 0, 17], rim=RIM, items=[cab([a, 0], [b, 0]) for a, b in zip(xs, xs[1:])] + [cube(x, 0, BL if i < 3 else INK) for i, x in enumerate(xs)])
    sw = [(-5.0, 2.0, .7, CO), (4.8, 2.3, .6, INK), (-3.8, -2.5, .6, INK), (5.1, -1.7, .75, CO), (0.8, 3.0, .5, CO)]
    A["g_swarm"] = dict(w=520, h=330, cam=[0, 0, 17], rim=RIM, items=
        [cab([0, 0], [x, y], .1, CO) for x, y, _, _ in sw] + [cab([-5.0, 2.0], [-3.8, -2.5], .08, INK), cab([4.8, 2.3], [5.1, -1.7], .08, INK)]
        + [ball(0, 0, 1.55)] + [ball(x, y, r, m) for x, y, r, m in sw])
    A["g_broken"] = dict(w=520, h=260, cam=[0, 0, 14.2], rim=RIM, items=[
        cab([-5.4, 0], [-1.6, 0]), cab([-1.6, 0], [-0.1, 0]), cab([2.0, 0], [3.7, 0]),
        cube(-5.4, 0), cube(-1.6, 0), cube(3.7, 0, INK)])
    import math
    ring = [(2.9 * math.cos(math.radians(90 + k * 60)), 2.9 * math.sin(math.radians(90 + k * 60))) for k in range(6)]
    A["g_loop"] = dict(w=520, h=260, cam=[0, 0, 14.6], rim=RIM, items=
        [cab(list(a), list(b), .1, CO) for a, b in zip(ring, ring[1:] + ring[:1])] + [ball(x, y, .62) for x, y in ring] + [lg("claude", 0, 0, 1.0)])
    hx = [-8.1, -2.7, 2.7, 8.1]
    A["g_hybrid"] = dict(w=976, h=300, cam=[0, 0, 14], rim=RIM, items=
        [cab([hx[0], 0], [hx[1], 0]), cab([hx[1], 0], [hx[2], 0], .13, CO), cab([hx[2], 0], [hx[3], 0], .13, CO)]
        + [cube(hx[0], 0), cube(hx[1], 0), ball(hx[2], 0, 1.35), cube(hx[3], 0)])
    A["g_steps"] = dict(w=420, h=360, cam=[0, 0, 17], rim=RIM, items=
        [cab([-3.6, -3.0], [0, -0.2]), cab([0, -0.2], [3.6, 2.6])] + [cube(-3.6, -3.0), cube(0, -0.2), cube(3.6, 2.6, INK)])
    A["g_agent"] = dict(w=420, h=360, cam=[0, 0, 17], rim=RIM, items=
        [cab([0, 0], [-3.8, 2.6], .1, CO), cab([0, 0], [4.0, 1.8], .1, CO), cab([0, 0], [0.2, -3.4], .1, CO)]
        + [ball(0, 0, 1.7), lg("claude", -3.8, 2.6, .95), lg("github", 4.0, 1.8, .95), lg("gmail", 0.2, -3.4, .95)])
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


# ------------------------------------------------------------------------------------------------ page chrome
CSS = """
@font-face{font-family:SM;src:url(../../fonts/SmoochSans-Medium.ttf)}
@font-face{font-family:BG;src:url(../../fonts/BricolageGrotesque-Bold.ttf);font-weight:700}
@font-face{font-family:IS;src:url(../../fonts/InstrumentSans-Regular.ttf);font-weight:400}
@font-face{font-family:ISB;src:url(../../fonts/InstrumentSans-Bold.ttf);font-weight:700}
@font-face{font-family:GM;src:url(../../fonts/GeistMono-Bold.ttf);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#fff}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;background:#fff;color:#0D0F14;font-family:IS}
.a{position:absolute}
.mono{font-family:GM;font-weight:700;font-size:24px;letter-spacing:.16em;text-transform:uppercase}
.hd{position:absolute;left:52px;width:976px}
.l{font-family:SM;text-transform:uppercase;line-height:.84;white-space:nowrap;-webkit-text-stroke:.026em currentColor;letter-spacing:.005em}
.sub{position:absolute;left:54px;width:900px;font-family:IS;font-size:38px;line-height:1.22;color:#2a2d38;letter-spacing:-.005em}
.card{position:absolute;border-radius:44px;overflow:hidden}
.chip{position:absolute;height:44px;padding:0 20px;border-radius:22px;display:flex;align-items:center;color:#fff;font-family:GM;font-weight:700;font-size:23px;letter-spacing:.14em;text-transform:uppercase}
.ttl{position:absolute;font-family:BG;font-weight:700;font-size:50px;letter-spacing:-.025em;line-height:1}
.txt{position:absolute;font-family:IS;font-size:32px;line-height:1.24;color:#1d2029;letter-spacing:-.005em}
.box{position:absolute;height:60px;border-radius:16px;background:#0D0F14;color:#fff;font-family:GM;font-weight:700;font-size:25px;display:flex;align-items:center;padding:0 18px;letter-spacing:.01em;white-space:nowrap}
.vs{position:absolute;width:100px;height:100px;border-radius:50%;background:#0D0F14;color:#fff;border:8px solid #fff;display:flex;align-items:center;justify-content:center;font-family:SM;font-size:62px;z-index:6;-webkit-text-stroke:1.5px #fff;padding-top:4px}
.row{display:flex;align-items:center;gap:22px;height:112px}
.row span{font-family:BG;font-weight:700;font-size:35px;letter-spacing:-.02em;line-height:1.05}
.swipe{position:absolute;left:52px;right:52px;top:1196px;display:flex;justify-content:space-between;align-items:center}
.foot{position:absolute;left:52px;right:52px;top:1282px;display:flex;justify-content:space-between;color:#6c7080}
.save{display:flex;align-items:center;gap:14px;height:68px;padding:0 34px;border-radius:34px;background:#0D0F14;color:#fff;font-family:GM;font-weight:700;font-size:26px;letter-spacing:.14em;text-transform:uppercase}
img.t3{position:absolute;filter:drop-shadow(0 22px 22px rgba(13,15,20,.22))}
"""

FIT_JS = """
document.fonts.ready.then(()=>{const els=[...document.querySelectorAll('[data-fit]')];let fs=999;
 els.forEach(e=>{e.style.fontSize='100px';const r=document.createRange();r.selectNodeContents(e);fs=Math.min(fs,+e.dataset.cap,100*(+e.dataset.fit)/r.getBoundingClientRect().width)});
 els.forEach(e=>e.style.fontSize=fs+'px');});
"""

GRAIN = ('<svg class="a" width="1080" height="1350" style="mix-blend-mode:multiply;opacity:.10;pointer-events:none"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="5"/>'
         '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .9 0"/></filter><rect width="1080" height="1350" filter="url(#g)"/></svg>')
BG = (f'<div class="a" style="left:0;top:0;width:540px;height:16px;background:{BL}"></div><div class="a" style="left:540px;top:0;width:540px;height:16px;background:{CO}"></div>'
      '<div class="a" style="inset:0;background-image:radial-gradient(#C9CEDD 1.7px,transparent 2.1px);background-size:30px 30px;opacity:.55;'
      '-webkit-mask-image:linear-gradient(180deg,transparent 0%,#000 40%,#000 100%)"></div>')
ARROW = f'<svg width="150" height="34" viewBox="0 0 150 34" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17H145M124 3L145 17L124 31"/></svg>'
BOOK = '<svg width="26" height="32" viewBox="0 0 34 40" fill="currentColor"><path d="M5 2H29V38L17 28L5 38Z"/></svg>'


def t3(name, x, y, w):
    return f'<img class="t3" src="../../assets/{name}.png" style="left:{x}px;top:{y}px;width:{w}px">'


def ac(t, c):
    return f'<span style="color:{c}">{t}</span>'


def slide(n, l1, l2, sub, hero, *, cover=False, last=False, cap=170, top=122, kicker="Workflow vs agent", tag="AI basics"):
    meta = (f'<div class="a mono" style="left:52px;top:46px;font-size:22px;z-index:5">{kicker}</div>'
            f'<div class="a mono" style="right:52px;top:46px;font-size:22px;z-index:5;color:{BL}">{tag}</div>')
    if cover:
        meta += f'<div class="a mono" style="left:0;right:0;top:92px;text-align:center;font-size:23px;color:#6c7080">{HANDLE}</div>'
    head = (f'<div class="hd" style="top:{top}px"><div class="l" data-fit="960" data-cap="{cap}">{l1}</div>'
            f'<div class="l" data-fit="960" data-cap="{cap}">{l2}</div></div>')
    sb = f'<div class="sub" style="top:{sub[0]}px">{sub[1]}</div>' if sub else ""
    right = f'<div class="save">{BOOK} Save</div>' if last else ARROW
    swipe = f'<div class="swipe"><span class="mono" style="font-size:24px">{"Save for later" if last else "Swipe"}</span>{right}</div>'
    foot = f'<div class="foot mono" style="font-size:23px"><span>{HANDLE}</span><span>{n:02d} / {TOTAL:02d}</span></div>'
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="s">{BG}{meta}{head}{sb}{hero}{swipe}{foot}{GRAIN}</div><script>{FIT_JS}</script>')


def vs(x, y):
    return f'<div class="vs" style="left:{x - 50}px;top:{y - 50}px">VS</div>'


# ------------------------------------------------------------------------------------------------ slides
CY, CH = 545, 630          # compare card top + height on slides 2/3
LX, RX, CW = 52, 546, 482


def compare(n, title, sub, left, right, cap=170):
    """left/right: dict(chip, hero, hw, ttl, txt, box)."""
    out = ""
    for x, side, col, tint in ((LX, left, BL, BL_T), (RX, right, CO, CO_T)):
        out += f'<div class="card" style="left:{x}px;top:{CY}px;width:{CW}px;height:{CH}px;background:{tint}"></div>'
        w = side["chip"]
        out += f'<div class="chip" style="left:{x + 34}px;top:{CY + 62}px;background:{col}">{w}</div>'
        out += t3(side["hero"], x + 34, CY + 118, 414)
        out += f'<div class="ttl" style="left:{x + 34}px;top:{CY + 392}px;color:{col}">{side["ttl"]}</div>'
        out += f'<div class="txt" style="left:{x + 34}px;top:{CY + 452}px;width:{CW - 64}px">{side["txt"]}</div>'
        out += f'<div class="box" style="left:{x + 34}px;top:{CY + 556}px;width:{CW - 68}px">{side["box"]}</div>'
    out += vs(540, CY)
    return slide(n, title[0], title[1], (440, sub), out, cap=cap, top=118)


def s1():
    out = ""
    for x, tint, col, hero, ttl, txt in ((LX, BL_T, BL, "g_chain", "Fixed steps", "Same path, every run."), (RX, CO_T, CO, "g_swarm", "Its own steps", "The model picks the path.")):
        out += f'<div class="card" style="left:{x}px;top:740px;width:{CW}px;height:420px;background:{tint}"></div>'
        out += t3(hero, x + 36, 770, 410)
        out += f'<div class="ttl" style="left:{x + 34}px;top:1052px;color:{col}">{ttl}</div>'
        out += f'<div class="txt" style="left:{x + 34}px;top:1112px;width:{CW - 64}px">{txt}</div>'
    out += vs(540, 740)
    l1 = ac("WORKFLOW", BL)
    l2 = f'<span style="color:{INK}">VS</span> {ac("AGENT?", CO)}'
    return slide(1, l1, l2, (636, "Same goal, two very different ways to automate it."), out, cover=True, cap=300, top=140)


def s2():
    L = dict(chip="Workflow", hero="g_chain", ttl="You do.", txt="Steps are set in advance. Same path every run.", box="Read → Extract → Save")
    R = dict(chip="Agent", hero="g_swarm", ttl="The model does.", txt="It picks tools and order each run, from the goal.", box="Think → Tool → Check")
    return compare(2, ("WHO DECIDES", ac("THE STEPS?", BL)), "One follows your plan. The other makes its own.", L, R)


def s3():
    L = dict(chip="Workflow", hero="g_broken", ttl="Odd input.", txt="A format it never saw stops the run. New case, new step.", box="e.g. Step 3: odd format")
    R = dict(chip="Agent", hero="g_loop", ttl="Wrong turn.", txt="It can pick the wrong tool or loop. Cap steps, log calls.", box="e.g. Tool call 14 of 10")
    return compare(3, ("HOW EACH ONE", ac("BREAKS.", CO)), "Both fail. They just fail in different places.", L, R)


def pick(n, title, sub, hero, rows, tint, col, chip, other_text, other_dot):
    rr = "".join(f'<div class="row">{tile(s)}<span>{t}</span></div>' for s, t in rows)
    out = f'<div class="card" style="left:52px;top:{CY}px;width:976px;height:470px;background:{tint}"></div>'
    out += f'<div class="chip" style="left:86px;top:{CY + 34}px;background:{col}">{chip}</div>'
    out += f'<div class="a" style="left:86px;top:{CY + 100}px;width:590px">{rr}</div>'
    out += t3(hero, 618, CY + 52, 380)
    out += (f'<div class="card" style="left:52px;top:{CY + 490}px;width:976px;height:140px;background:#F0F1F5"></div>'
            f'<div class="a" style="left:86px;top:{CY + 551}px;width:18px;height:18px;border-radius:50%;background:{other_dot};opacity:.5"></div>'
            f'<div class="txt" style="left:124px;top:{CY + 540}px;width:870px;color:#555a6b;font-size:33px">{other_text}</div>')
    return slide(n, title[0], title[1], (440, sub), out, cap=170, top=118)


def s4():
    rows = [("googleforms", "Form filled → CRM row"), ("gmail", "Invoice email → Sheets row"), ("n8n", "Monday report → inbox")]
    return pick(4, ("PICK A WORKFLOW", ac("WHEN IT REPEATS.", BL)), "Same input shape, same steps, every time.", "g_steps", rows, BL_T, BL, "Workflow wins",
                "Agent here? Overkill. You don't need the decisions.", CO)


def s5():
    rows = [("claude", "Research a topic, cite sources"), ("github", "Fix a bug across a repo"), ("gmail", "Triage messy support emails")]
    return pick(5, ("PICK AN AGENT", ac("WHEN IT VARIES.", CO)), "The path changes with every input.", "g_agent", rows, CO_T, CO, "Agent wins",
                "Workflow here? Too rigid for every odd case.", BL)


def s6():
    cols = [(140, "1 Trigger", BL), (372, "2 Extract", BL), (604, "3 Agent step", CO), (836, "4 Send", BL)]
    out = f'<div class="card" style="left:52px;top:{CY}px;width:976px;height:630px;background:#F0F1F5"></div>'
    out += t3("g_hybrid", 52, CY + 40, 976)
    for cx, lab, c in cols:
        out += f'<div class="a" style="left:{52 + cx - 110}px;top:{CY + 380}px;width:220px;text-align:center;font-family:BG;font-weight:700;font-size:33px;letter-spacing:-.02em;color:{c}">{lab}</div>'
    out += (f'<div class="a" style="left:86px;top:{CY + 462}px;width:908px;height:2px;background:#d4d7e2"></div>'
            f'<div class="a" style="left:86px;top:{CY + 496}px;display:flex;gap:22px;align-items:center;font-family:IS;font-size:33px;color:#1d2029">'
            f'<span style="width:26px;height:26px;border-radius:8px;background:{BL}"></span>Fixed steps'
            f'<span style="width:26px;height:26px;border-radius:50%;background:{CO};margin-left:22px"></span>The model decides</div>'
            f'<div class="a" style="left:86px;top:{CY + 556}px;font-family:IS;font-size:33px;color:#555a6b">One agent step, with a cap on tool calls.</div>')
    return slide(6, "START WITH", ac("A WORKFLOW.", BL), (440, "Add an agent step only where the input is messy. Keep the rest fixed."), out, last=True, cap=170, top=118)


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
