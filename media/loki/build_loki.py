"""Loki multiverse game reel: voice clips 1m-10m + gameplay am-i-a-watcher_reel_1-6 -> 9:16 4K, well under 80 s.
Hybrid mismatched typography (blackletter + Roman serif + modern sans + geometric), NO background plates.
Palette: emerald, tarnished gold, retro orange, sepia on obsidian outline. The title wordmark morphs through font variants.
Captions sit just under the chin; keyword text sits just above the head (or under the captions if the head leaves no room).
Clip 1 keeps the camera-to-face start untouched. Gameplay is sped up to fit each spoken line.

Usage:  python media/loki/build_loki.py [--preview]
Output: media/upload_ready/4k/loki_reel_4k.mp4   (preview -> media/loki/work/)
"""
import json, random, subprocess, sys
from pathlib import Path
import av
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]   # repo root (script lives in media/<video>/)
SRC = ROOT / "media" / "loki"
WORK = SRC / "work"
OUT = ROOT / "media/upload_ready/4k"
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 30
PREVIEW = "--preview" in sys.argv
S = 0.25 if PREVIEW else 1.0
W, H = int(2160 * S), int(3840 * S)
px = lambda v: int(round(v * 2 * S))                      # layout units are 1080x1920 design px
FD = WORK / "fonts"
FONTS = {"block": (FD / "UnifrakturCook-Bold.ttf", None, 1.18), "roman": (FD / "Cinzel[wght].ttf", 800, 0.96),
         "sans": (FD / "Montserrat.ttf", 800, 0.92), "geo": (FD / "Orbitron[wght].ttf", 800, 0.86)}
ORDER = ["roman", "sans", "geo", "block"]
EMERALD, GOLD, DEEP, SEPIA, BLACK = (46, 214, 150), (214, 178, 102), (24, 168, 112), (222, 168, 112), (6, 6, 8)
COLORS = {"block": EMERALD, "roman": GOLD, "sans": SEPIA, "geo": DEEP}
SIL, PAD, CHIN_PIN, TOP_MIN = 0.38, 0.07, 0.66, 190
N = 10
CHIN = {1: .59, 2: .62, 3: .60, 4: .62, 5: .56, 6: .59, 7: .58, 8: .62, 9: .60, 10: .62}
HEAD = {1: .21, 2: .26, 3: .24, 4: .24, 5: .21, 6: .16, 7: .16, 8: .23, 9: .19, 10: .18}
EMPH = {"loki", "multiverse", "trump", "prune", "branch", "crown", "throne", "history", "comments", "game"}
FIX = {4: {"trussle": "struggle"}}
RETAKE = {6: (3.9, "And can also manipulate and change the historical events.".split())}   # first attempt (0.9-2.0 s) is a bad take
grid = lambda t: round(t * FPS) / FPS
norm = lambda w: "".join(c for c in w.lower() if c.isalnum() or c == "'")


def run(args):
    r = subprocess.run([FF, "-v", "error", "-y", *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2500:])


def energy(i):
    c = av.open(str(SRC / f"{i}m.mp4")); r = av.AudioResampler(format="s16", layout="mono", rate=16000)
    x = np.concatenate([q.to_ndarray().ravel() for fr in c.decode(audio=0) for q in r.resample(fr)]).astype(float)
    return np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, "same")[::160])


# ---------------- voice timeline ----------------------------------------------------------------
def build_voice():
    data = json.load(open(WORK / "words.json"))
    clips, t = {}, 0.0
    for i in range(1, N + 1):
        c = data[str(i)]
        words = [(FIX.get(i, {}).get(w, w), a, b) for w, a, b in c["words"]]
        rms = energy(i); thr_all = 0.12 * np.percentile(rms, 75)
        true_start = next(k for k in range(len(rms) - 6) if (rms[k:k + 6] > thr_all).sum() >= 5) / 100
        if i in RETAKE:                                                    # keep only the retake; spread its words over it
            true_start, text = RETAKE[i]
            span = c["speech_end"] - true_start
            wts = [len(w) + 2 for w in text]; acc, words = true_start, []
            for w, wt in zip(text, wts):
                words.append((w, acc, acc + span * wt / sum(wts))); acc += span * wt / sum(wts)
        s0 = 0.0 if i == 1 else grid(max(0, true_start - 0.08))           # clip 1: camera-to-face start untouched
        if i != 1 and i not in RETAKE:
            words = [(w, max(a, true_start), max(b, true_start + 0.1)) for w, a, b in words]
        e0 = grid(min(c["speech_end"] + 0.06, c["dur"] - 0.01))
        lo, hi = int(s0 * 100), int(e0 * 100)
        thr = 0.10 * np.percentile(rms[lo:hi], 75); quiet = rms[lo:hi] < thr
        ranges, cur, k = [], s0, 0
        while k < len(quiet):
            if quiet[k]:
                j = k
                while j < len(quiet) and quiet[j]:
                    j += 1
                if (j - k) / 100 >= SIL and k > 0 and j < len(quiet) and not (i == 1 and (lo + k) / 100 < 2.5):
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


# ---------------- edit decision list ------------------------------------------------------------
def build_edl(clips, total):
    def Wd(i, word, nth=1):
        n = 0
        for w, a, b in clips[i]["words"]:
            if norm(w) == norm(word):
                n += 1
                if n == nth:
                    return grid(tl(clips, i, a))
        raise KeyError((i, word))
    St = lambda i: clips[i]["start"]
    En = lambda i: clips[i]["end"]
    game = lambda t0, t1, c, a, b: dict(kind="game", t0=t0, t1=t1, src=f"am-i-a-watcher_reel_{c}", a=a, b=b)
    face = lambda t0, t1, i, z: dict(kind="face", t0=t0, t1=t1, clip=i, z=z)
    shots = [
        face(St(1), En(1), 1, 1.0),
        face(St(2), Wd(2, "experience"), 2, 1.10), face(Wd(2, "experience"), En(2), 2, 1.24),
        game(St(3), Wd(3, "sit"), 1, 0.0, 5.5), game(Wd(3, "sit"), En(3), 4, 0.5, 5.0),
        game(St(4), En(4), 4, 3.3, 7.5),
        game(St(5), En(5), 2, 0.5, 5.0),
        game(St(6), En(6), 3, 0.5, 4.8),
        face(St(7), Wd(7, "Trump"), 7, 1.10), face(Wd(7, "Trump"), En(7), 7, 1.26),
        game(St(8), Wd(8, "prune"), 5, 0.5, 4.5), game(Wd(8, "prune"), Wd(8, "create"), 6, 0.0, 5.5), game(Wd(8, "create"), En(8), 3, 2.6, 6.5),
        face(St(9), En(9), 9, 1.20),
        face(St(10), Wd(10, "comments"), 10, 1.10), face(Wd(10, "comments"), En(10), 10, 1.24),
    ]
    for s in shots:
        s["t0"], s["t1"] = grid(s["t0"]), grid(s["t1"])
    for a, b in zip(shots, shots[1:]):
        b["t0"] = a["t1"]
    shots[-1]["t1"] = grid(total)
    st = lambda t0, t1, size, text, **kw: dict(t0=t0, t1=t1, size=size, text=text, **kw)
    stickers = [
        st(St(1), En(2), 104, "LOKI MULTIVERSE GAME", morph=True, per_letter=True, must=True),
        st(St(3), En(3), 76, "RULE THE MULTIVERSE"),
        st(St(4), En(4), 76, "SEE EVERY BRANCH"),
        st(St(5), En(5), 70, "ONE EVENT PER BRANCH"),
        st(St(6), En(6), 76, "CHANGE HISTORY"),
        st(St(7), En(7), 70, "TRUMP IN THE FRENCH REVOLUTION?"),
        st(St(8), En(8), 80, "PRUNE ANY EVENT"),
        st(St(9), En(9), 76, "THE MULTIVERSE IS YOURS"),
        st(St(10), En(10), 74, "COMMENT TO TRY IT"),
    ]
    return shots, stickers


# ---------------- hybrid typography (no backgrounds) --------------------------------------------
_fcache = {}


def font_for(style, size):
    key = (style, size)
    if key not in _fcache:
        path, wght, scale = FONTS[style]
        f = ImageFont.truetype(str(path), max(8, int(px(size) * scale)))
        if wght:
            try:
                f.set_variation_by_axes([wght])
            except Exception:
                pass
        _fcache[key] = f
    return _fcache[key]


def hybrid_png(text, size, path, mode="word", seed=0, force=None, distress=False):
    """mode 'word': one font/colour per word (cycled); 'letter': a different style on every letter (wordmark).
    force = {word_index: style} pins a style (e.g. blackletter for keywords)."""
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    max_w = W - px(70)
    sz = size
    while True:
        units = []                                                          # (string, style)
        if mode == "letter":
            n = 0
            for ch in text:
                if ch == " ":
                    units.append((" ", None)); continue
                units.append((ch, ORDER[(n + seed) % 4])); n += 1
        else:
            for wi, wd in enumerate(text.split(" ")):
                if wi:
                    units.append((" ", None))
                units.append((wd, (force or {}).get(wi, ORDER[(wi + seed) % 4])))
        gap = int(px(sz) * 0.30)
        wtot = 0
        for u, stl in units:
            wtot += gap if stl is None else d.textlength(u, font=font_for(stl, sz)) + (px(sz) * 0.03 if mode == "letter" else 0)
        if wtot + px(50) <= max_w or sz <= 30:
            break
        sz -= 3
    base_f = font_for("roman", sz)
    asc = max(font_for(s, sz).getmetrics()[0] for s in ORDER)
    desc = max(font_for(s, sz).getmetrics()[1] for s in ORDER)
    w, h = int(wtot) + px(50), asc + desc + px(30)
    fill = Image.new("RGBA", (w, h), (0, 0, 0, 0)); edge = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = px(25); base = px(12) + asc
    st = max(2, int(px(sz) * 0.05))
    for k, (u, stl) in enumerate(units):
        if stl is None:
            x += gap; continue
        f = font_for(stl, sz); col = COLORS[stl]
        if mode == "letter":
            col = [EMERALD, GOLD, DEEP, SEPIA][(k + seed) % 4]
        ImageDraw.Draw(edge).text((x, base), u, font=f, anchor="ls", fill=BLACK + (235,), stroke_width=st + px(2), stroke_fill=BLACK + (235,))
        ImageDraw.Draw(fill).text((x, base), u, font=f, anchor="ls", fill=col + (255,), stroke_width=0)
        x += d.textlength(u, font=f) + (px(sz) * 0.03 if mode == "letter" else 0)
    if distress:                                                              # worn, scratched look
        rng = np.random.default_rng(seed + 11)
        a = np.array(fill)
        mask = (rng.random(a.shape[:2]) < 0.16).astype(np.uint8)
        mask = np.array(Image.fromarray(mask * 255).filter(ImageFilter.GaussianBlur(px(1.2)))) > 80
        a[..., 3] = np.where(mask, (a[..., 3] * 0.35).astype(np.uint8), a[..., 3])
        fill = Image.fromarray(a)
    shadow = edge.filter(ImageFilter.GaussianBlur(px(4)))
    shadow.alpha_composite(edge); shadow.alpha_composite(fill)
    shadow.save(path)
    return shadow.size


def caption_chunks(words):
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or sum(len(x[0]) for x in cur) > 17 or w[0][-1] in ".,?!":
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    return chunks


# ---------------- geometry ----------------------------------------------------------------------
def face_geo(i, z):
    y = min(max(z * CHIN[i] - CHIN_PIN, 0), z - 1)
    return z * CHIN[i] - y, z * HEAD[i] - y, y


def attach_words(shots, clips):
    for sh in shots:
        sh["words"] = []
        for i in range(1, N + 1):
            for w, a, b in clips[i]["words"]:
                ta = tl(clips, i, a)
                if sh["t0"] - 1e-6 <= ta < sh["t1"] - 1e-6:
                    sh["words"].append((w, ta, tl(clips, i, min(b, clips[i]["pieces"][-1]["b"]))))


def overlays(k, sh, stickers):
    d = sh["t1"] - sh["t0"]; ov = []
    chin_out, head_out, _ = face_geo(sh["clip"], sh["z"]) if sh["kind"] == "face" else (CHIN_PIN, 0, 0)
    cy = int(chin_out * H + px(80))                          # caption line sits just under the chin
    for n, st in enumerate(stickers):
        a, b = max(st["t0"], sh["t0"]), min(st["t1"], sh["t1"])
        if b - a < 1 / FPS:
            continue
        variants = []                                        # (png, t0, t1) in global time
        if st.get("morph"):                                  # opening wordmark morphs through font variants
            for v in range(10):
                t0v, t1v = st["t0"] + v * 0.12, st["t0"] + (v + 1) * 0.12
                variants.append((f"{k}_{n}_v{v}", v * 3 + 1, t0v, t1v, v % 3 == 2))
            variants.append((f"{k}_{n}_final", 7, st["t0"] + 1.2, st["t1"], False))
        else:
            variants.append((f"{k}_{n}", 0, st["t0"], st["t1"], False))
        for tag, seed, t0v, t1v, dis in variants:
            a2, b2 = max(t0v, sh["t0"]), min(t1v, sh["t1"])
            if b2 - a2 < 1 / FPS:
                continue
            p = WORK / f"kw_{tag}.png"
            w, h = hybrid_png(st["text"], st["size"], p, mode="letter" if st.get("per_letter") else "word", seed=seed, distress=dis or st.get("morph", False))
            if sh["kind"] == "game":
                y = px(330)                                  # over the empty art at the top of the game screen
            else:
                room = head_out * H - px(14) - px(TOP_MIN)
                if room >= h:
                    y = int(head_out * H - px(14) - h)
                elif st.get("must"):
                    y = cy + px(92)
                else:
                    continue
            ov.append(dict(png=p, x=f"({W}-{w})/2", y=y, t0=a2 - sh["t0"], t1=b2 - sh["t0"]))
    chunks = caption_chunks(sh["words"])
    for j, ch in enumerate(chunks):
        text = " ".join(x[0].upper().rstrip(".,?!") for x in ch)
        force = {q: "block" for q, x in enumerate(ch) if norm(x[0]) in EMPH}
        p = WORK / f"cap_{k}_{j}.png"
        w, h = hybrid_png(text, 70, p, seed=j, force=force)
        t0 = 0 if j == 0 else max(0, ch[0][1] - sh["t0"] - 0.03)
        t1 = d if j == len(chunks) - 1 else max(t0 + 0.1, chunks[j + 1][0][1] - sh["t0"] - 0.03)
        ov.append(dict(png=p, x=f"({W}-{w})/2", y=cy - h // 2, t0=t0, t1=t1))
    return ov


# ---------------- rendering ---------------------------------------------------------------------
def render_shot(k, sh, clips, stickers):
    out = WORK / f"shot_{k:02d}{'_p' if PREVIEW else ''}.mp4"
    if not PREVIEW and out.exists():
        return out
    d = round((sh["t1"] - sh["t0"]) * FPS) / FPS
    if sh["kind"] == "game":
        span = sh["b"] - sh["a"]; sp = span / d
        inputs = ["-ss", sh["a"], "-t", span, "-i", SRC / f"{sh['src']}.mp4"]
        vf = (f"setpts=(PTS-STARTPTS)/{sp:.5f},fps={FPS}" if sp >= 1 else f"fps={FPS},tpad=stop_mode=clone:stop_duration={d - span + 0.1:.3f}")
        if PREVIEW:
            vf += f",scale={W}:{H}"
        f = [f"[0:v]{vf},eq=contrast=1.04:saturation=1.05[v0]"]
    else:
        i = sh["clip"]
        p = next(p for p in clips[i]["pieces"] if p["off"] - 1e-6 <= sh["t0"] < p["off"] + p["b"] - p["a"] - 1e-6)
        a = p["a"] + (sh["t0"] - p["off"])
        _, _, yoff = face_geo(i, sh["z"])
        inputs = ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC / f"{i}m.mp4"]
        f = [f"[0:v]fps={FPS},scale={int(W * sh['z'])}:-2:flags=lanczos,crop={W}:{H}:x='(iw-{W})/2':y='{yoff * H:.1f}',"
             f"eq=contrast=1.05:saturation=1.1,unsharp=5:5:0.4,setsar=1[v0]"]
    last, n = "v0", 1
    for o in overlays(k, sh, stickers):
        inputs += ["-loop", 1, "-t", f"{d:.3f}", "-i", o["png"]]
        f.append(f"[{last}][{n}:v]overlay=x={o['x']}:y={o['y']}:enable='between(t,{o['t0']:.3f},{o['t1']:.3f})'[o{n}]")
        last = f"o{n}"; n += 1
    f.append(f"[{last}]scale=in_range=auto:out_range=tv,format=yuv420p[fin]")
    run(inputs + ["-filter_complex", ";".join(f), "-map", "[fin]", "-t", f"{d:.3f}", "-r", FPS, "-an", "-c:v", "libx264",
                  "-preset", "veryfast", "-crf", 24 if PREVIEW else 16, "-pix_fmt", "yuv420p", "-g", 60, "-colorspace", "bt709",
                  "-color_primaries", "bt709", "-color_trc", "bt709", out])
    return out


def build_audio(clips):
    inp, parts, n = [], [], 0
    for i in range(1, N + 1):
        for p in clips[i]["pieces"]:
            inp += ["-ss", f"{p['a']:.3f}", "-t", f"{p['b'] - p['a']:.3f}", "-i", SRC / f"{i}m.mp4"]
            parts.append(f"[{n}:a]aresample=48000,afade=t=in:d=0.006,afade=t=out:st={p['b'] - p['a'] - 0.006:.3f}:d=0.006[a{n}]"); n += 1
    chain = "".join(f"[a{k}]" for k in range(n))
    g = ";".join(parts) + f";{chain}concat=n={n}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    out = WORK / "voice_mix.m4a"
    run(inp + ["-filter_complex", g, "-map", "[a]", "-c:a", "aac", "-b:a", "256k", "-ar", 48000, out])
    return out


def split_face(shots, clips):
    out = []
    for sh in shots:
        if sh["kind"] != "face":
            out.append(sh); continue
        cuts = [sh["t0"]]
        for p in clips[sh["clip"]]["pieces"]:
            e = p["off"] + p["b"] - p["a"]
            if sh["t0"] + 1e-6 < e < sh["t1"] - 1e-6:
                cuts.append(e)
        cuts.append(sh["t1"])
        for a, b in zip(cuts, cuts[1:]):
            out.append(dict(sh, t0=a, t1=b))
    return out


def main():
    WORK.mkdir(exist_ok=True)
    clips, total = build_voice()
    shots, stickers = build_edl(clips, total)
    shots = split_face(shots, clips)
    attach_words(shots, clips)
    print(f"{len(shots)} shots, {total:.2f}s", flush=True)
    files = []
    for k, sh in enumerate(shots):
        print(k, sh["kind"], sh.get("src", f"face{sh.get('clip')}"), f"{sh['t0']:.2f}-{sh['t1']:.2f}",
              (f"x{(sh['b'] - sh['a']) / (sh['t1'] - sh['t0']):.2f}" if sh["kind"] == "game" else f"z{sh['z']}"),
              " ".join(w[0] for w in sh["words"]), flush=True)
        files.append(render_shot(k, sh, clips, stickers))
    audio = build_audio(clips)
    lst = WORK / "concat.txt"; lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in files))
    final = WORK / "loki_preview.mp4" if PREVIEW else OUT / "loki_reel_4k.mp4"
    OUT.mkdir(parents=True, exist_ok=True)
    run(["-f", "concat", "-safe", 0, "-i", lst, "-i", audio, "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", final])
    print("done", final)


if __name__ == "__main__":
    main()
