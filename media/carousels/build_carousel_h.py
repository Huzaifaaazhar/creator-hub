"""Carousel H: "Claude Code: 5 habits that save hours" (slug claude_code_habits).

Look: serif magazine cover with film-strip "photos". Deep petrol teal page, bone-white type, apricot accent, a huge
Instrument Serif headline (roman + italic accent), a tilted film strip with sprocket holes on every slide whose frames
are duotone "photographs": glossy 3D objects and UI mockups (file, terminal, git log, test run, context meter).
Different from A/B (navy/plum glossy), C (cream voxel), D (yellow poster), E (lilac tiles), F (black + orange blocks),
G (white split compare). Rules: no date, no issue number, handle on every slide, real logos only.

Reuses the 3D page + renderer from build_carousel_e.py (cube, sphere, cable, logo kinds, any hex colour).
Setup: cd media/carousels && npm i three opentype.js simple-icons @lobehub/icons-static-svg
       fonts in media/carousels/fonts: InstrumentSerif-Regular/Italic, InstrumentSans-Regular/Bold, IBMPlexMono-Bold
Usage (repo root): NODE_PATH=$(npm root -g) python3 media/carousels/build_carousel_h.py [--no3d]
Output: media/upload_ready/carousels/claude_code_habits/slide-01.png ...
"""
import json, subprocess, sys, threading, http.server, socketserver, functools
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_carousel_e as E

HERE, ROOT = E.HERE, E.ROOT
SLUG = "claude_code_habits"
HANDLE = "@chainofthoughts.ai"
TOTAL = 6
PORT = 8771
TEAL, DEEP, BONE, APR = "#0B3B45", "#05222A", "#F2EBDD", "#FFB26B"
TEAL2 = "#1E8A9A"
SI = ["claude", "github", "git"]
E.SI = SI
LOGOS = {}


# ------------------------------------------------------------------------------------------------ 3D "photos"
RIM = [{"c": "#ffffff", "d": [6, 3, -5], "i": 4}, {"c": "#ffd2a1", "d": [-6, -2, -5], "i": 3}]
TILT = [0.14, -0.3, 0.04]


def cube(x, y, m, w=2.0, h=None, d=None, z=0):
    h = h or w
    return dict(kind="cube", m=m, w=w, h=h, d=d or w * .7, rad=min(w, h) * .22, p=[x, y, z], rot=TILT)


def ball(x, y, r, m, z=0):
    return dict(kind="sphere", m=m, r=r, p=[x, y, z])


def cab(a, b, m, r=.12):
    return dict(kind="cable", a=a + [0], b=b + [0], r=r, m=m)


def lg(slug, x, y, s=1.0, tile="white"):
    l = LOGOS[slug]
    return dict(kind="logo", p=[x, y, .3], s=s, rot=TILT, tile=tile, d=l["d"], hex=l["hex"])


def assets():
    A = {}
    A["h_claude"] = dict(w=370, h=370, cam=[0, 0, 15], rim=RIM, items=[
        cab([0, 0], [-2.6, -2.5], BONE), cab([0, 0], [2.6, 2.4], BONE),
        ball(-2.6, -2.5, .85, TEAL2), cube(2.6, 2.4, BONE, 1.3), lg("claude", 0, 0, 1.75)])
    A["h_plan"] = dict(w=370, h=370, cam=[0, 0, 15], rim=RIM, items=[
        cab([-2.6, -2.3], [0, 0], BONE), cab([0, 0], [2.6, 2.3], BONE),
        cube(-2.6, -2.3, BONE, 1.8), cube(0, 0, "#FFE0BD", 1.8), cube(2.6, 2.3, TEAL2, 1.8)])
    A["h_git"] = dict(w=370, h=370, cam=[0, 0, 15], rim=RIM, items=[
        cab([-2.1, 1.7], [2.1, -1.2], BONE), cab([2.1, -1.2], [-1.4, -3.1], BONE, .09),
        lg("git", -2.1, 1.7, 1.2), lg("github", 2.1, -1.2, 1.2), ball(-1.4, -3.1, .55, TEAL2)])
    A["h_check"] = dict(w=370, h=370, cam=[0, 0, 15], rim=RIM, items=[
        cab([0, 0], [-3.0, 1.8], BONE, .1), cab([0, 0], [3.0, 1.6], BONE, .1), cab([0, 0], [0.2, -3.1], BONE, .1),
        ball(0, 0, 1.55, "#FFE0BD"), ball(-3.0, 1.8, .6, TEAL2), ball(3.0, 1.6, .6, TEAL2), ball(.2, -3.1, .6, TEAL2)])
    A["h_ctx"] = dict(w=370, h=370, cam=[0, 0, 16], rim=RIM, items=[
        cube(-.4, -3.0, BONE, 4.0, .9, 2.4), cube(-.4, -1.8, "#FFE0BD", 4.0, .9, 2.4), cube(-.4, -.6, BONE, 4.0, .9, 2.4),
        cube(1.5, 2.3, TEAL2, 3.2, .9, 2.0)])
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
@font-face{font-family:SR;src:url(../../fonts/InstrumentSerif-Regular.ttf)}
@font-face{font-family:SRI;src:url(../../fonts/InstrumentSerif-Italic.ttf)}
@font-face{font-family:IS;src:url(../../fonts/InstrumentSans-Regular.ttf);font-weight:400}
@font-face{font-family:ISB;src:url(../../fonts/InstrumentSans-Bold.ttf);font-weight:700}
@font-face{font-family:PM;src:url(../../fonts/IBMPlexMono-Bold.ttf);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#0B3B45}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;background:#0B3B45;color:#F2EBDD;font-family:IS}
.a{position:absolute}
.mono{font-family:PM;font-weight:700;font-size:23px;letter-spacing:.16em;text-transform:uppercase}
.hd{position:absolute;left:52px;width:976px}
.l{font-family:SR;line-height:.9;white-space:nowrap;letter-spacing:-.022em}
.l i{font-family:SRI;font-style:italic;color:#FFB26B;letter-spacing:-.03em;padding-right:.05em}
.sub{position:absolute;left:54px;width:900px;font-family:IS;font-size:36px;line-height:1.24;color:#d9d6c8;letter-spacing:-.005em}
.take{position:absolute;left:54px;width:960px;font-family:SRI;font-style:italic;font-size:52px;line-height:1.05;color:#F2EBDD;letter-spacing:-.015em}
.strip{position:absolute;background:#05222A;box-shadow:0 30px 60px rgba(0,0,0,.45);overflow:hidden}
.hole{position:absolute;width:26px;height:16px;border-radius:5px;background:#F2EBDD;opacity:.88}
.fr{position:absolute;overflow:hidden;border-radius:10px;border:2px solid rgba(242,235,221,.4)}
.fl{position:absolute;font-family:PM;font-weight:700;font-size:17px;letter-spacing:.2em;color:#FFB26B;opacity:.85}
.vig{position:absolute;inset:0;background:radial-gradient(circle at 50% 45%,transparent 45%,rgba(0,0,0,.42) 100%)}
.gr{position:absolute;inset:0;mix-blend-mode:multiply;opacity:.28}
.win{position:absolute;inset:0;background:#0A1F25;padding:22px 26px;font-family:PM;font-weight:700;font-size:27px;line-height:1.38;color:#F2EBDD;letter-spacing:-.01em;white-space:nowrap}
.dots{display:flex;gap:9px;margin-bottom:14px}.dots i{width:14px;height:14px;border-radius:50%;background:#2d4a52;display:block}
.ap{color:#FFB26B}.dim{color:#7f9aa1}.ok{color:#8ee3a6}
.swipe{position:absolute;left:52px;right:52px;top:1196px;display:flex;justify-content:space-between;align-items:center}
.foot{position:absolute;left:52px;right:52px;top:1282px;display:flex;justify-content:space-between;color:#8fa9ae}
.save{display:flex;align-items:center;gap:14px;height:68px;padding:0 34px;border-radius:34px;background:#FFB26B;color:#05222A;font-family:PM;font-weight:700;font-size:25px;letter-spacing:.14em;text-transform:uppercase}
img.p3{position:absolute;filter:drop-shadow(0 18px 18px rgba(0,0,0,.35))}
"""

FIT_JS = """
document.fonts.ready.then(()=>{const els=[...document.querySelectorAll('[data-fit]')];let fs=999;
 els.forEach(e=>{e.style.fontSize='100px';const r=document.createRange();r.selectNodeContents(e);fs=Math.min(fs,+e.dataset.cap,100*(+e.dataset.fit)/r.getBoundingClientRect().width)});
 els.forEach(e=>e.style.fontSize=fs+'px');});
"""

GRAIN_SVG = ('<svg width="100%" height="100%"><filter id="gg"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7"/>'
             '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .9 0"/></filter><rect width="100%" height="100%" filter="url(#gg)"/></svg>')
BG = ('<div class="a" style="inset:0;background:radial-gradient(circle at 100% 0%,rgba(255,178,107,.30),transparent 52%),'
      'radial-gradient(circle at 0% 100%,rgba(30,138,154,.55),transparent 55%)"></div>')
PAGE_GRAIN = f'<div class="a" style="inset:0;mix-blend-mode:multiply;opacity:.12;pointer-events:none">{GRAIN_SVG}</div>'
ARROW = f'<svg width="150" height="34" viewBox="0 0 150 34" fill="none" stroke="{APR}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17H145M124 3L145 17L124 31"/></svg>'
BOOK = '<svg width="26" height="32" viewBox="0 0 34 40" fill="currentColor"><path d="M5 2H29V38L17 28L5 38Z"/></svg>'

PH = {  # duotone photo backgrounds
    "apr": "radial-gradient(circle at 30% 22%,#FFD9AE,#E8894A 58%,#7A3B1D)",
    "teal": "radial-gradient(circle at 70% 18%,#4DB3C0,#13616D 58%,#06262C)",
    "bone": "radial-gradient(circle at 40% 28%,#FFF6E6,#CDBF9F 72%,#8E805E)",
}


def photo(bg, inner):
    return f'<div class="a" style="inset:0;background:{PH[bg]}"></div>{inner}<div class="vig"></div><div class="gr">{GRAIN_SVG}</div>'


def img3(name, x=0, y=0, w=370):
    return f'<img class="p3" src="../../assets/{name}.png" style="left:{x}px;top:{y}px;width:{w}px">'


def strip(top, h, rot, frames, labels):
    """frames: list of (x, w, html). Local strip coordinates; strip is 1200 wide starting at slide x=-60."""
    holes = "".join(f'<div class="hole" style="left:{10 + i * 52}px;top:14px"></div><div class="hole" style="left:{10 + i * 52}px;top:{h - 30}px"></div>' for i in range(24))
    fh = h - 118
    fr = "".join(f'<div class="fr" style="left:{x}px;top:52px;width:{w}px;height:{fh}px">{html}</div>'
                 f'<div class="fl" style="left:{x + 4}px;top:{52 + fh + 8}px">{labels[i]}</div>' for i, (x, w, html) in enumerate(frames))
    return f'<div class="strip" style="left:-60px;top:{top}px;width:1200px;height:{h}px;transform:rotate({rot}deg)">{holes}{fr}</div>'


# ------------------------------------------------------------------------------------------------ widgets (frame 2)
def win(title, body):
    return f'<div class="win"><div class="dots"><i></i><i></i><i></i></div>{body}</div>'


W_FILE = win("", '<div class="ap">CLAUDE.md</div><div class="dim">─────────────────</div>'
                 '<div># Rules</div><div>- Run <span class="ap">npm test</span> first</div><div>- TypeScript only, no any</div><div>- Never edit /migrations</div>')
W_PLAN = win("", '<div class="ap">plan mode</div><div class="dim">─────────────────</div>'
                 '<div>1 Read auth module</div><div>2 Add rate limiter</div><div>3 Write a test</div><div class="ap">Approve? y / n</div>')
W_GIT = win("", '<div class="dim">git log --oneline</div>'
                '<div><span class="ap">a1b2c3</span> add rate limiter</div><div><span class="ap">9f8e7d</span> add login test</div>'
                '<div><span class="ap">4c5d6e</span> fix lint errors</div><div class="dim">3 commits, 3 safe steps</div>')
W_TEST = win("", '<div class="dim">npm test</div><div class="ok">✓ login works</div><div class="ok">✓ limiter blocks</div>'
                 '<div class="ap">FAIL logout.test</div><div class="dim">fixing, then re-run</div>')
W_CTX = win("", '<div class="dim">context window</div>'
                '<div style="height:26px;border-radius:13px;background:#1b3a42;margin:6px 0 4px"><div style="width:84%;height:26px;border-radius:13px;background:#FFB26B"></div></div>'
                '<div>84% full</div><div class="ap">&gt; /clear</div>'
                '<div style="height:26px;border-radius:13px;background:#1b3a42;margin:6px 0 4px"><div style="width:5%;height:26px;border-radius:13px;background:#8ee3a6"></div></div><div>5% full</div>')


# ------------------------------------------------------------------------------------------------ slide shell
def shell(n, body, *, last=False, cover=False, kicker="Claude Code habits", tag="Dev workflow"):
    meta = (f'<div class="a mono" style="left:52px;top:46px;font-size:21px;color:{BONE}">{kicker}</div>'
            f'<div class="a mono" style="right:52px;top:46px;font-size:21px;color:{APR}">{tag}</div>')
    if cover:
        meta += f'<div class="a mono" style="left:0;right:0;top:92px;text-align:center;font-size:22px;color:#8fa9ae">{HANDLE}</div>'
    right = f'<div class="save">{BOOK} Save</div>' if last else ARROW
    swipe = f'<div class="swipe"><span class="mono" style="font-size:23px;color:{APR}">{"Save for later" if last else "Swipe"}</span>{right}</div>'
    foot = f'<div class="foot mono" style="font-size:22px"><span>{HANDLE}</span><span>{n:02d} / {TOTAL:02d}</span></div>'
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="s">{BG}{meta}{body}{swipe}{foot}{PAGE_GRAIN}</div><script>{FIT_JS}</script>')


def head(l1, l2, top, cap):
    return (f'<div class="hd" style="top:{top}px"><div class="l" data-fit="960" data-cap="{cap}">{l1}</div>'
            f'<div class="l" data-fit="960" data-cap="{cap}">{l2}</div></div>')


def habit(n, num, l1, l2, sub, hero, bg, widget, take, last=False):
    body = f'<div class="a mono" style="left:54px;top:100px;color:{APR};font-size:24px">Habit {num} of 5</div>'
    body += head(l1, l2, 140, 175)
    body += f'<div class="sub" style="top:468px">{sub}</div>'
    fr = [(112, 370, photo(bg, img3(hero, 0, 0, 370))), (502, 586, widget.replace('class="win"', 'class="win" style="font-size:31px"'))]
    body += strip(590, 490, -2.2, fr, [f"{num}A", f"{num}B"])
    body += f'<div class="take" style="top:1122px">{take}</div>'
    return shell(n, body, last=last)


def s1():
    body = head("Claude Code:", "<i>5 habits</i>", 150, 250)
    body += f'<div class="sub" style="top:568px;width:960px">that save hours. One habit per page.</div>'
    f1 = photo("apr", img3("h_claude", -35, 0, 370))
    f2 = win("", '<div class="dim">~/project</div><div><span class="ap">&gt;</span> claude</div><div class="dim">Ready.</div>'
                 '<div><span class="ap">&gt;</span> fix the bug</div><div class="dim">_</div>')
    f3 = photo("teal", img3("h_git", -35, 0, 370))
    fr = [(112, 300, f1), (432, 300, f2), (752, 300, f3)]
    body += strip(650, 470, -3.2, fr, ["01A", "02A", "03A"])
    return shell(1, body, cover=True)


def s2():
    return habit(2, "01", "Write a", "<i>CLAUDE.md</i>", "Claude Code reads it at the start of every session. Put your rules there once.",
                 "h_claude", "apr", W_FILE, "Write the rule once. Stop repeating it.")


def s3():
    return habit(3, "02", "Plan first,", "<i>then code.</i>", "Plan mode reads your code and proposes steps. You approve before anything changes.",
                 "h_plan", "teal", W_PLAN, "A bad plan costs a minute. A bad diff costs an hour.")


def s4():
    return habit(4, "03", "One task,", "<i>one commit.</i>", "Small changes are easy to review, and easy to undo.",
                 "h_git", "apr", W_GIT, "When it goes wrong, you roll back one step.")


def s5():
    return habit(5, "04", "Let it check", "<i>its own work.</i>", "Tell it the test or lint command to run. It can then fix what fails.",
                 "h_check", "teal", W_TEST, "No test, no proof it works.")


def s6():
    return habit(6, "05", "Start fresh", "<i>with /clear.</i>", "A long chat fills the context window with old work. Clear it when the task changes.",
                 "h_ctx", "apr", W_CTX, "Save this for your next session.", last=True)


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
