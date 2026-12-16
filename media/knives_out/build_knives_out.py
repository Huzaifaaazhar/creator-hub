"""Knives Out game reel: face clips 1-16 + 6 gameplay clips, vintage whodunit typography (NO text backgrounds).
Clips 1-2 are face only. From clip 3 the edit swaps between full face, split screen (portrait on top, gameplay below)
and full-screen gameplay; gameplay is retimed to each spoken line. Headlines sit above the head, captions below the chin.
Clip 1 keeps the camera-to-face start.

Usage:  python media/knives_out/build_knives_out.py [--preview]
Output: media/upload_ready/4k/knives_out_reel_4k.mp4   (preview -> media/knives_out/work/)
"""
import json, subprocess, sys
from pathlib import Path
import av
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from knives_out_plan import CLIPS, TAKE, START, END, FREEZE, HOLD_IN, FIX, WORDS, PLAN, HEADS

ROOT = Path(__file__).resolve().parents[2]   # repo root (script lives in media/<video>/)
SRC = ROOT / "media" / "knives_out"
WORK = SRC / "work"
OUT = ROOT / "media/upload_ready/4k"
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 30
PREVIEW = "--preview" in sys.argv
S = 0.25 if PREVIEW else 1.0
W, H = int(2160 * S), int(3840 * S)
px = lambda v: int(round(v * 2 * S))                      # layout units are 1080x1920 design px
FONTS = {"head": (WORK / "fonts" / "PlayfairDisplay-Italic[wght].ttf", 900), "cap": (WORK / "fonts" / "Gloock-Regular.ttf", None)}
MAHOGANY = (36, 13, 8)
COL = dict(gold=(240, 188, 72), cream=(248, 236, 208), red=(232, 62, 52), ochre=(228, 146, 36), sage=(160, 204, 170), blue=(156, 196, 222))
GAME = {1: "clip1_arrival", 2: "clip2_explore_inspect", 3: "clip3_notebook_interrogation", 4: "clip4_people_hints_flashback",
        5: "clip5_board_timeline_will", 6: "clip6_accusation_ending"}
SIL, PAD, CHIN_PIN, TOP_MIN, HEAD_H, ZMAX = 0.30, 0.06, 0.675, 150, 122, 1.2
# split screen (design px): chin at 960, headline above the head, gold rule, gameplay from 1130 down
SPLIT_CHIN, SPLIT_HEAD, SPLIT_EDGE, GAME_TOP = 960, 275, 1112, 1128
FULL_EDGE, FULL_TOP = 300, 316                            # full gameplay: headline band on top, so it never covers the game's own titles
# measured per face clip (fractions of frame height): chin by ruler overlay, hair top from the pixels
CHIN = {1: .65, 2: .67, 3: .675, 4: .67, 5: .67, 6: .65, 7: .70, 8: .70, 9: .66, 10: .70, 11: .65, 12: .64, 13: .655, 14: .665, 15: .70, 16: .685}
HEAD = {1: .18, 2: .265, 3: .243, 4: .20, 5: .205, 6: .20, 7: .25, 8: .263, 9: .215, 10: .27, 11: .213, 12: .172, 13: .208, 14: .246, 15: .256, 16: .224}
grid = lambda t: round(t * FPS) / FPS
norm = lambda w: "".join(c for c in w.lower() if c.isalnum() or c == "'")
KEYWORDS = {"red": "murder killer liar jhoot qatil qatal suspect suspects accuse accusation mystery khoon catch pakad",
            "gold": "knives out game james bond detective blanc harlan thrombey invitation will",
            "sage": "evidence clue clues notebook board timeline proof saboot hint hints",
            "blue": "interrogation questions question sawal family flashback house mansion"}
WORD_COLOR = {w: COL[c] for c, ws in KEYWORDS.items() for w in ws.split()}


def font(size, kind):
    path, weight = FONTS[kind]
    f = ImageFont.truetype(str(path), px(size))
    if weight:
        f.set_variation_by_axes([weight])
    return f


def run(args):
    r = subprocess.run([FF, "-v", "error", "-y", *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2500:])


def energy(i):
    c = av.open(str(SRC / f"{i}.mp4")); r = av.AudioResampler(format="s16", layout="mono", rate=16000)
    x = np.concatenate([q.to_ndarray().ravel() for fr in c.decode(audio=0) for q in r.resample(fr)]).astype(float)
    return np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, "same")[::160])


# ---------------- voice timeline ----------------------------------------------------------------
def build_voice():
    data = json.load(open(WORK / "segments.json", encoding="utf-8"))
    clips, t = {}, 0.0
    for i in CLIPS:
        c = data[str(i)]
        segs = [c["segs"][k] for k in TAKE[i]] if i in TAKE else c["segs"]
        words = [(FIX.get(i, {}).get(w, w), a, b) for s in segs for w, a, b in s["words"]]
        if i in WORDS:                                    # "word@source_seconds ..." replaces the raw transcript
            pairs = [t_.rsplit("@", 1) for t_ in WORDS[i].split()]
            words = [(w.replace("_", " "), float(a), float(pairs[n + 1][1]) if n + 1 < len(pairs) else segs[-1]["b"])
                     for n, (w, a) in enumerate(pairs)]
        rms = energy(i); thr_all = 0.12 * np.percentile(rms, 75)
        k0 = int(max(0, segs[0]["a"] - 0.25) * 100)
        onset = next((k for k in range(k0, len(rms) - 6) if (rms[k:k + 6] > thr_all).sum() >= 5), int(segs[0]["a"] * 100)) / 100
        s0 = 0.0 if i == 1 else grid(max(0, onset - 0.08))               # clip 1 keeps the camera-to-face start
        s0 = grid(START.get(i, s0))
        e0 = grid(END.get(i, min(segs[-1]["b"] + 0.06, c["dur"] - 0.01)))
        words = [(w, max(a, s0), max(b, s0 + 0.1)) for w, a, b in words]
        lo, hi = int(s0 * 100), int(e0 * 100)
        thr = 0.10 * np.percentile(rms[lo:hi], 75); quiet = rms[lo:hi] < thr
        ranges, cur, k = [], s0, 0
        while k < len(quiet):
            if quiet[k]:
                j = k
                while j < len(quiet) and quiet[j]:
                    j += 1
                if (j - k) / 100 >= SIL and k > 0 and j < len(quiet) and not (i == 1 and (lo + k) / 100 < 0.7):
                    ranges.append((cur, grid((lo + k) / 100 + PAD))); cur = grid((lo + j) / 100 - PAD)
                k = j
            else:
                k += 1
        ranges.append((cur, e0))
        pieces, off = [], t
        for a, b in ranges:
            pieces.append(dict(a=a, b=b, off=off)); off += b - a
        clips[i] = dict(words=words, pieces=pieces, start=t, end=off)
        t = off
    return clips, t


def tl(clips, i, src):
    best = None
    for p in clips[i]["pieces"]:
        if p["a"] - 1e-6 <= src <= p["b"] + 1e-6:
            return p["off"] + (src - p["a"])
        d = min(abs(src - p["a"]), abs(src - p["b"]))
        if best is None or d < best[0]:
            best = (d, p["off"] + (min(max(src, p["a"]), p["b"]) - p["a"]))
    return best[1]


def build_beats(clips):
    """PLAN rows -> timeline spans; gameplay speed = gameplay seconds / voice seconds"""
    beats = []
    for i in CLIPS:
        rows = PLAN.get(i, [(None, "face")])
        starts = [clips[i]["start"] if r[0] is None else grid(tl(clips, i, r[0])) for r in rows]
        for n, r in enumerate(rows):
            t0, t1 = starts[n], starts[n + 1] if n + 1 < len(rows) else clips[i]["end"]
            b = dict(clip=i, t0=t0, t1=t1, layout=r[1])
            if r[1] != "face":
                g, g0, g1, cy = r[2:6]
                b.update(game=g, g0=g0, speed=(g1 - g0) / (t1 - t0), cy=cy)
            beats.append(b)
    return beats


def build_headlines(clips):
    hs = [dict(clip=i, t0=clips[i]["start"] if a is None else grid(tl(clips, i, a)),
               segs=[(t, COL[c]) for t, c in segs], size=size) for i, a, segs, size in HEADS]
    for n, h in enumerate(hs):
        nxt = hs[n + 1] if n + 1 < len(hs) and hs[n + 1]["clip"] == h["clip"] else None
        h["t1"] = nxt["t0"] if nxt else clips[h["clip"]]["end"]
    return hs


# ---------------- shots -------------------------------------------------------------------------
def zoom_cap(i):
    need = (TOP_MIN + HEAD_H) / 1920                      # keep room for a headline above the head
    return min(ZMAX, max(1.0, (CHIN_PIN - need) / (CHIN[i] - HEAD[i])))


def make_shots(clips, beats):
    shots, flip = [], 0
    for i in CLIPS:
        for p in clips[i]["pieces"]:
            pa, pb = p["off"], grid(p["off"] + p["b"] - p["a"])
            ws = [(w, tl(clips, i, a), tl(clips, i, min(b, p["b"]))) for w, a, b in clips[i]["words"]
                  if p["a"] - 0.05 <= (a + b) / 2 < p["b"] + 0.05]
            mine = [b for b in beats if b["clip"] == i]
            edges = {b["t0"] for b in mine if pa + 0.15 < b["t0"] < pb - 0.15}
            cuts, last = [pa], pa                             # extra sharp cut inside long face phrases
            for a, b in zip(ws, ws[1:]):
                if (a[0][-1] in ".,?!" or b[1] - last >= 1.8) and b[1] - last >= 1.0 and pb - b[1] >= 0.7:
                    cut = grid((a[2] + b[1]) / 2 if b[1] > a[2] else b[1])
                    beat = next((x for x in mine if x["t0"] <= cut < x["t1"]), None)
                    if beat and beat["layout"] == "face" and all(abs(cut - e) > 0.6 for e in edges):
                        cuts.append(cut); last = cut
            cuts = sorted(set(cuts) | edges | {pb})
            for t0, t1 in zip(cuts, cuts[1:]):
                t0, t1 = grid(t0), grid(t1)
                if t1 - t0 < 1 / FPS:
                    continue
                beat = next(x for x in mine if x["t0"] - 0.05 <= (t0 + t1) / 2 < x["t1"] + 0.05)
                sh = dict(clip=i, t0=t0, t1=t1, a=p["a"] + (t0 - p["off"]), layout=beat["layout"], z=1.0,
                          words=[w for w in ws if t0 - 0.05 <= w[1] < (t1 + 9 if t1 >= pb else t1 - 0.05)])
                if beat["layout"] == "face":
                    if flip % 2 and not (i == 1 and flip == 1 and t0 < 0.5):
                        sh["z"] = round(min(zoom_cap(i), 1.16 if i == 1 else ZMAX), 3)
                    flip += 1
                else:
                    sh.update(game=beat["game"], gs=beat["g0"] + (t0 - beat["t0"]) * beat["speed"], speed=beat["speed"], cy=beat["cy"])
                shots.append(sh)
    for a, b in zip(shots, shots[1:]):
        b["t0"] = a["t1"]
    return shots


# ---------------- text (no backgrounds: dark outline + soft shadow only) -------------------------
def text_img(segs, size, kind):
    max_w, sz = W - px(60), size
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while True:
        f = font(sz, kind)
        wd = sum(d.textlength(t, font=f) for t, _ in segs)
        if wd + px(56) <= max_w or sz <= 40:
            break
        sz -= 3
    st = max(2, int(px(sz) * 0.085))
    bb = d.textbbox((0, 0), "KÁgjy", font=f)
    w, h = int(wd) + px(56), bb[3] - bb[1] + px(34)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh = img.copy()
    x, y = px(28), px(12) - bb[1]
    for t, col in segs:
        ImageDraw.Draw(sh).text((x + px(3), y + px(7)), t, font=f, fill=(0, 0, 0, 175), stroke_width=st, stroke_fill=(0, 0, 0, 175))
        ImageDraw.Draw(img).text((x, y), t, font=f, fill=col + (255,), stroke_width=st, stroke_fill=MAHOGANY + (255,))
        x += d.textlength(t, font=f)
    sh.alpha_composite(img)
    return sh


def caption_chunks(words):
    chunks, cur = [], []
    for w in words:
        if cur and sum(len(x[0]) for x in cur) + len(w[0]) > 17:
            chunks.append(cur); cur = []
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in ".,?!":
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    for prev, ch in zip(chunks, chunks[1:]):                  # no lone word at the end of a phrase
        if len(ch) == 1 and len(prev) == 3 and prev[-1][0][-1] not in ".,?!":
            ch.insert(0, prev.pop())
    return chunks


def rule_frame(top, bottom):
    """gold double rule with a small diamond between two panels (design px)"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img); gold = COL["gold"] + (255,)
    d.rectangle((0, px(top), W, px(bottom)), fill=MAHOGANY + (255,))
    for y in (top, bottom - 3):
        d.rectangle((0, px(y), W, px(y + 3)), fill=gold)
    cx, cy, r = W // 2, px((top + bottom) / 2), px(20)
    d.polygon([(cx - r * 2, cy), (cx, cy - r), (cx + r * 2, cy), (cx, cy + r)], fill=MAHOGANY + (255,), outline=gold, width=px(3))
    return img


# ---------------- geometry ----------------------------------------------------------------------
def face_geo(i, z):
    y = min(max(z * CHIN[i] - CHIN_PIN, 0), z - 1)
    return z * CHIN[i] - y, z * HEAD[i] - y, y               # chin_out, head_out, crop offset (fractions of H)


def split_geo(i):
    s = max((SPLIT_CHIN - SPLIT_HEAD) / ((CHIN[i] - HEAD[i]) * 1920), SPLIT_CHIN / (CHIN[i] * 1920))
    s = min(s, 1.0)
    off = CHIN[i] * 1920 * s - SPLIT_CHIN
    return s, off, HEAD[i] * 1920 * s - off                   # scale, crop offset and head top (design px)


def overlays(k, sh, heads):
    d = sh["t1"] - sh["t0"]; ov = []
    if sh["layout"] == "face":
        chin_out, head_out, _ = face_geo(sh["clip"], sh["z"])
        cy, head_y = int(chin_out * H + px(86)), head_out * H
    elif sh["layout"] == "split":
        cy, head_y = px(SPLIT_CHIN + 80), px(split_geo(sh["clip"])[2])
        p = WORK / f"frame_{k}.png"; rule_frame(SPLIT_EDGE, GAME_TOP).save(p); ov.append(dict(png=p, x="0", y=0, t0=0, t1=d))
    else:
        cy, head_y = px(1480), None
        p = WORK / f"frame_{k}.png"; rule_frame(FULL_EDGE, FULL_TOP).save(p); ov.append(dict(png=p, x="0", y=0, t0=0, t1=d))
    for n, hd in enumerate(heads):
        a, b = max(hd["t0"], sh["t0"]), min(hd["t1"], sh["t1"])
        if b - a < 1 / FPS:
            continue
        img = text_img(hd["segs"], hd["size"], "head"); p = WORK / f"hd_{k}_{n}.png"; img.save(p)
        y = px(195) - img.height // 2 if head_y is None else max(px(TOP_MIN - 20), int(head_y + px(10) - img.height))
        ov.append(dict(png=p, x=f"({W}-{img.width})/2", y=y, t0=a - sh["t0"], t1=b - sh["t0"]))
    chunks = caption_chunks(sh["words"])
    for j, ch in enumerate(chunks):
        segs = [(w[0] + (" " if q < len(ch) - 1 else ""), WORD_COLOR.get(norm(w[0]), COL["cream"])) for q, w in enumerate(ch)]
        img = text_img(segs, 72, "cap"); p = WORK / f"cap_{k}_{j}.png"; img.save(p)
        t0 = 0 if j == 0 else max(0, ch[0][1] - sh["t0"] - 0.03)
        t1 = d if j == len(chunks) - 1 else max(t0 + 0.1, chunks[j + 1][0][1] - sh["t0"] - 0.03)
        ov.append(dict(png=p, x=f"({W}-{img.width})/2", y=cy - img.height // 2, t0=t0, t1=t1))
    return ov


# ---------------- rendering ---------------------------------------------------------------------
def render_shot(k, sh, heads):
    out = WORK / f"shot_{k:02d}{'_p' if PREVIEW else ''}.mp4"
    if not PREVIEW and out.exists():                         # resume: reuse finished 4K shots
        return out
    n_frames = round((sh["t1"] - sh["t0"]) * FPS); d = n_frames / FPS
    warm = "colorbalance=rm=0.035:bm=-0.045,eq=contrast=1.06:saturation=1.08"
    inputs, f = [], []
    if sh["layout"] != "game":
        fz = FREEZE.get(sh["clip"]); ss = max(sh["a"], HOLD_IN.get(sh["clip"], 0)); lead = ss - sh["a"]
        src_len = d - lead
        if fz and sh["a"] + d > fz:
            src_len = max(1 / FPS, fz - ss)
        inputs += ["-ss", f"{ss:.3f}", "-t", f"{src_len:.3f}", "-i", SRC / f"{sh['clip']}.mp4"]
    if sh["layout"] != "face":
        inputs += ["-ss", f"{sh['gs']:.3f}", "-t", f"{d * sh['speed'] + 0.1:.3f}", "-i", SRC / f"{GAME[sh['game']]}.mp4"]
    gi = 0 if sh["layout"] == "game" else 1
    lift = 1.5 if sh.get("game") == 2 else 1.15            # the exploring footage is very dark
    speed = f"setpts=(PTS-STARTPTS)/{sh.get('speed', 1):.4f},fps={FPS},tpad=stop_mode=clone:stop_duration=1"
    face_in = f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1" + (f":start_mode=clone:start_duration={lead:.3f}" if sh["layout"] != "game" else "") + ","
    if sh["layout"] == "face":
        _, _, yoff = face_geo(sh["clip"], sh["z"])
        f.append(face_in + f"scale={int(W * sh['z'])}:-2:flags=lanczos,crop={W}:{H}:x='(iw-{W})/2':y='{yoff * H:.1f}',{warm},"
                 f"vignette=PI/5.5,unsharp=5:5:0.4,setsar=1[v0]")
    elif sh["layout"] == "split":
        s, off, _ = split_geo(sh["clip"])
        fw = int(W * s / 2) * 2; gh = H - px(GAME_TOP)
        gy = min(max(sh["cy"] * H - gh / 2, 0), H - gh)
        f.append(face_in + f"scale={fw}:-2:flags=lanczos,crop={fw}:{px(SPLIT_EDGE)}:0:{px(off)},{warm},unsharp=5:5:0.4,"
                 f"pad={W}:{H}:(ow-iw)/2:0:color=0x{MAHOGANY[0]:02x}{MAHOGANY[1]:02x}{MAHOGANY[2]:02x},setsar=1[face]")
        f.append(f"[{gi}:v]{speed},scale={W}:{H}:flags=lanczos,crop={W}:{gh}:0:{gy:.0f},eq=gamma={lift}:contrast=1.08,setsar=1[game]")
        f.append(f"[face][game]overlay=0:{px(GAME_TOP)}[v0]")
    else:
        gh = H - px(FULL_TOP); gy = min(max(sh["cy"] * H - gh / 2, 0), H - gh)
        f.append(f"[{gi}:v]{speed},scale={W}:{H}:flags=lanczos,crop={W}:{gh}:0:{gy:.0f},eq=gamma={lift}:contrast=1.07,"
                 f"pad={W}:{H}:0:{px(FULL_TOP)}:color=0x{MAHOGANY[0]:02x}{MAHOGANY[1]:02x}{MAHOGANY[2]:02x},setsar=1[v0]")
    last, n = "v0", len([x for x in inputs if x == "-i"])
    for o in overlays(k, sh, heads):
        inputs += ["-loop", 1, "-t", f"{d:.3f}", "-i", o["png"]]
        f.append(f"[{last}][{n}:v]overlay=x={o['x']}:y={o['y']}:enable='between(t,{o['t0']:.3f},{o['t1']:.3f})'[o{n}]")
        last = f"o{n}"; n += 1
    f.append(f"[{last}]scale=in_range=auto:out_range=tv,format=yuv420p[fin]")
    run(inputs + ["-filter_complex", ";".join(f), "-map", "[fin]", "-frames:v", n_frames, "-r", FPS, "-an", "-c:v", "libx264",
                  "-preset", "veryfast", "-crf", 24 if PREVIEW else 16, "-pix_fmt", "yuv420p", "-g", 60, "-colorspace", "bt709",
                  "-color_primaries", "bt709", "-color_trc", "bt709", out])
    return out


def build_audio(clips):
    inp, parts, n = [], [], 0
    for i in CLIPS:
        for p in clips[i]["pieces"]:
            inp += ["-ss", f"{p['a']:.3f}", "-t", f"{p['b'] - p['a']:.3f}", "-i", SRC / f"{i}.mp4"]
            parts.append(f"[{n}:a]aresample=48000,afade=t=in:d=0.006,afade=t=out:st={p['b'] - p['a'] - 0.006:.3f}:d=0.006[a{n}]"); n += 1
    chain = "".join(f"[a{k}]" for k in range(n))
    g = ";".join(parts) + f";{chain}concat=n={n}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    out = WORK / "voice_mix.m4a"
    run(inp + ["-filter_complex", g, "-map", "[a]", "-c:a", "aac", "-b:a", "256k", "-ar", 48000, out])
    return out


def main():
    clips, total = build_voice()
    beats, heads = build_beats(clips), build_headlines(clips)
    for b in beats:
        if b["layout"] != "face":
            print(f"clip{b['clip']} {b['layout']:5} {GAME[b['game']]} {b['g0']:.2f}+ speed x{b['speed']:.2f}")
    shots = make_shots(clips, beats)
    print(f"{len(shots)} shots, {total:.2f}s", flush=True)
    files = []
    for k, sh in enumerate(shots):
        print(k, f"clip{sh['clip']}", f"{sh['t0']:.2f}-{sh['t1']:.2f}", sh["layout"], f"z{sh['z']}", " ".join(w[0] for w in sh["words"]), flush=True)
        files.append(render_shot(k, sh, heads))
    audio = build_audio(clips)
    lst = WORK / "concat.txt"; lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in files))
    final = WORK / "knives_out_preview.mp4" if PREVIEW else OUT / "knives_out_reel_4k.mp4"
    OUT.mkdir(parents=True, exist_ok=True)
    run(["-f", "concat", "-safe", 0, "-i", lst, "-i", audio, "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", final])
    print("done", final)


if __name__ == "__main__":
    main()
