"""Baghban game reel: voice clips 1m-12m + gameplay baghban_reel_clip1-6 -> 9:16 4K.
Font: Cinzel Decorative Black (high-contrast display serif), NO background plates (outline + shadow only).
Captions sit just under the chin; keyword text sits just above the head (or under the captions if the head leaves no room).
Gameplay is sped up to fit each spoken line. Every voice clip is trimmed to the real speech (no glances at the stop button).

Usage:  python media/baghban/build_baghban.py [--preview]
Output: media/upload_ready/4k/baghban_reel_4k.mp4   (preview -> media/baghban/work/)
"""
import json, subprocess, sys
from pathlib import Path
import av
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]   # repo root (script lives in media/<video>/)
SRC = ROOT / "media" / "baghban"
WORK = SRC / "work"
OUT = ROOT / "media/upload_ready/4k"
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 30
PREVIEW = "--preview" in sys.argv
S = 0.25 if PREVIEW else 1.0
W, H = int(2160 * S), int(3840 * S)
px = lambda v: int(round(v * 2 * S))                      # layout units are 1080x1920 design px
FONT = WORK / "fonts" / "CinzelDecorative-Black.ttf"
IVORY, GOLD, BLACK = (255, 244, 220), (245, 194, 107), (0, 0, 0)
SIL, PAD, CHIN_PIN, TOP_MIN = 0.38, 0.07, 0.66, 190
N = 12
# measured by eye from guide-line frames (fractions of frame height)
CHIN = {1: .61, 2: .68, 3: .64, 4: .69, 5: .66, 6: .71, 7: .64, 8: .66, 9: .69, 10: .73, 11: .67, 12: .67}
HEAD = {1: .19, 2: .22, 3: .24, 4: .21, 5: .10, 6: .09, 7: .19, 8: .21, 9: .17, 10: .26, 11: .22, 12: .21}
EMPH = {"baghban", "baaghban", "game", "right", "wrong", "decision", "decisions", "parents", "children", "comments", "justified"}
grid = lambda t: round(t * FPS) / FPS
norm = lambda w: "".join(c for c in w.lower() if c.isalnum() or c == "'")


def font(size):
    return ImageFont.truetype(str(FONT), px(size))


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
        rms = energy(i); thr_all = 0.12 * np.percentile(rms, 75)
        true_start = next(k for k in range(len(rms) - 6) if (rms[k:k + 6] > thr_all).sum() >= 5) / 100   # first real speech
        words = [(w, max(a, true_start), max(b, true_start + 0.1)) for w, a, b in c["words"]]
        s0 = grid(max(0, true_start - 0.08))
        e0 = grid(min(c["speech_end"] + 0.06, c["dur"] - 0.01))
        lo, hi = int(s0 * 100), int(e0 * 100)
        thr = 0.10 * np.percentile(rms[lo:hi], 75); quiet = rms[lo:hi] < thr
        ranges, cur, k = [], s0, 0
        while k < len(quiet):
            if quiet[k]:
                j = k
                while j < len(quiet) and quiet[j]:
                    j += 1
                if (j - k) / 100 >= SIL and k > 0 and j < len(quiet):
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
    game = lambda t0, t1, c, a, b: dict(kind="game", t0=t0, t1=t1, src=f"baghban_reel_clip{c}", a=a, b=b)
    face = lambda t0, t1, i, z: dict(kind="face", t0=t0, t1=t1, clip=i, z=z)
    shots = [
        face(St(1), Wd(1, "Baghban"), 1, 1.10), face(Wd(1, "Baghban"), En(1), 1, 1.22),
        face(St(2), Wd(2, "maine"), 2, 1.10), face(Wd(2, "maine"), En(2), 2, 1.24),
        game(St(3), En(3), 1, 0.0, 4.2),
        game(St(4), Wd(4, "Now"), 4, 0.0, 4.4), face(Wd(4, "Now"), En(4), 4, 1.20),
        game(St(5), Wd(5, "kya"), 2, 1.4, 8.5), face(Wd(5, "kya"), En(5), 5, 1.24),
        game(St(6), En(6), 1, 6.8, 9.4),
        game(St(7), En(7), 5, 0.0, 5.5),
        game(St(8), En(8), 3, 3.2, 9.0),
        game(St(9), En(9), 6, 0.0, 4.3),
        game(St(10), Wd(10, "maybe"), 6, 5.3, 9.7), face(Wd(10, "maybe"), En(10), 10, 1.24),
        face(St(11), Wd(11, "comments"), 11, 1.10), face(Wd(11, "comments"), En(11), 11, 1.24),
    ]
    if 12 in clips:
        shots.append(face(St(12), En(12), 12, 1.10))
    for s in shots:
        s["t0"], s["t1"] = grid(s["t0"]), grid(s["t1"])
    for a, b in zip(shots, shots[1:]):
        b["t0"] = a["t1"]
    shots[-1]["t1"] = grid(total)
    I, G = IVORY, GOLD
    st = lambda t0, t1, size, segs, **kw: dict(t0=t0, t1=t1, size=size, segs=segs, **kw)
    stickers = [
        st(St(1), En(1), 74, [(("BAGHBAN"), G), (" MOVIE GAME", I)], must=True),
        st(St(2), En(2), 66, [("PARENTS ", I), ("VS ", G), ("CHILDREN", I)]),
        st(St(3), En(3), 70, [("WHO WAS ", I), ("RIGHT", G)], game=True),
        st(St(4), Wd(4, "Now"), 64, [("THE FATHER'S ", I), ("TYPEWRITER", G)], game=True),
        st(Wd(5, "kya"), En(5), 66, [("IS THIS ", I), ("JUSTIFIED", G)]),
        st(St(6), En(6), 62, [("PLAY AS ", I), ("PARENT", G), (" OR ", I), ("CHILD", G)], game=True),
        st(St(7), En(7), 66, [("YOUR ", I), ("DECISIONS", G), (" COUNT", I)], game=True),
        st(St(8), En(8), 60, [("PARENTS ", I), ("RIGHT", G), (" OR ", I), ("CHILDREN", G)], game=True),
        st(St(9), En(9), 62, [("THE GAME ", I), ("REMEMBERS", G)], game=True),
        st(Wd(10, "maybe"), En(10), 66, [("MAYBE YOU ARE ", I), ("WRONG", G)]),
        st(St(11), En(11), 66, [("COMMENT ", G), ("TO TRY IT", I)]),
    ]
    if 12 in clips:
        stickers.append(st(St(12), En(12), 64, [("WHICH MOVIE ", I), ("NEXT", G)]))
    return shots, stickers


# ---------------- text (no backgrounds: outline + soft shadow only) ------------------------------
def text_png(segs, size, path):
    """Display serif, no background: thin dark outline + soft blurred shadow keep the hairlines readable."""
    toks = [(t, col) for seg, col in segs for t in seg.split(" ") if t]
    max_w = W - px(70)
    sz = size
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while True:
        f = font(sz)
        gap = int(px(sz) * 0.34)
        wd = sum(d.textlength(t, font=f) for t, _ in toks) + gap * (len(toks) - 1)
        if wd + px(50) <= max_w or sz <= 34:
            break
        sz -= 3
    st = max(2, int(px(sz) * 0.04))
    bb = d.textbbox((0, 0), "HgA", font=f)
    w, h = int(wd) + px(50), bb[3] - bb[1] + px(40)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = px(25); y = px(16) - bb[1]
    for t, col in toks:
        ImageDraw.Draw(sh).text((x + px(2), y + px(5)), t, font=f, fill=(0, 0, 0, 230), stroke_width=st + px(2), stroke_fill=(0, 0, 0, 230))
        ImageDraw.Draw(img).text((x, y), t, font=f, fill=col + (255,), stroke_width=st, stroke_fill=BLACK + (255,))
        x += d.textlength(t, font=f) + gap
    sh = sh.filter(ImageFilter.GaussianBlur(px(4)))
    sh.alpha_composite(img); sh.save(path)
    return sh.size


def caption_chunks(words):
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or sum(len(x[0]) for x in cur) > 15 or w[0][-1] in ".,?!":
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    return chunks


# ---------------- geometry ----------------------------------------------------------------------
def face_geo(i, z):
    y = min(max(z * CHIN[i] - CHIN_PIN, 0), z - 1)
    return z * CHIN[i] - y, z * HEAD[i] - y, y               # chin_out, head_out, crop offset (fractions of H)


def attach_words(shots, clips):
    for sh in shots:
        sh["words"] = []
        for i in range(1, N + 1):
            if i not in clips:
                continue
            for w, a, b in clips[i]["words"]:
                ta = tl(clips, i, a)
                if sh["t0"] - 1e-6 <= ta < sh["t1"] - 1e-6:
                    sh["words"].append((w, ta, tl(clips, i, min(b, clips[i]["pieces"][-1]["b"]))))


def overlays(k, sh, stickers):
    d = sh["t1"] - sh["t0"]; ov = []
    if sh["kind"] == "face":
        chin_out, head_out, _ = face_geo(sh["clip"], sh["z"])
    else:
        chin_out, head_out = CHIN_PIN, 0
    cy = int(chin_out * H + px(80))                          # caption line sits just under the chin
    for n, st in enumerate(stickers):
        a, b = max(st["t0"], sh["t0"]), min(st["t1"], sh["t1"])
        if b - a < 1 / FPS:
            continue
        p = WORK / f"kw_{k}_{n}.png"
        w, h = text_png(st["segs"], st["size"], p)
        if sh["kind"] == "game":
            y = px(1440)                                     # under the captions, over the empty bottom of the game screen
        else:
            room = head_out * H - px(14) - px(TOP_MIN)
            if room >= h:
                y = int(head_out * H - px(14) - h)           # just above the head
            elif st.get("must"):
                y = cy + px(86)                              # hook only: under the captions
            else:
                continue                                     # no room above the head: skip, never cover the face
        ov.append(dict(png=p, x=f"({W}-{w})/2", y=y, t0=a - sh["t0"], t1=b - sh["t0"]))
    chunks = caption_chunks(sh["words"])
    for j, ch in enumerate(chunks):
        segs = [(w[0].upper() + " ", GOLD if norm(w[0]) in EMPH else IVORY) for w in ch]
        p = WORK / f"cap_{k}_{j}.png"
        w, h = text_png(segs, 72, p)
        t0 = 0 if j == 0 else max(0, ch[0][1] - sh["t0"] - 0.03)
        t1 = d if j == len(chunks) - 1 else max(t0 + 0.1, chunks[j + 1][0][1] - sh["t0"] - 0.03)
        ov.append(dict(png=p, x=f"({W}-{w})/2", y=cy - h // 2, t0=t0, t1=t1))
    return ov


# ---------------- rendering ---------------------------------------------------------------------
def render_shot(k, sh, clips, stickers):
    out = WORK / f"shot_{k:02d}{'_p' if PREVIEW else ''}.mp4"
    if not PREVIEW and out.exists():                         # resume: reuse finished 4K shots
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
        if i not in clips:
            continue
        for p in clips[i]["pieces"]:
            inp += ["-ss", f"{p['a']:.3f}", "-t", f"{p['b'] - p['a']:.3f}", "-i", SRC / f"{i}m.mp4"]
            parts.append(f"[{n}:a]aresample=48000,afade=t=in:d=0.006,afade=t=out:st={p['b'] - p['a'] - 0.006:.3f}:d=0.006[a{n}]"); n += 1
    chain = "".join(f"[a{k}]" for k in range(n))
    g = ";".join(parts) + f";{chain}concat=n={n}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    out = WORK / "voice_mix.m4a"
    run(inp + ["-filter_complex", g, "-map", "[a]", "-c:a", "aac", "-b:a", "256k", "-ar", 48000, out])
    return out


def split_face(shots, clips):
    """a face shot must stay inside one kept piece of its voice clip (dead air between pieces is cut)"""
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
    final = WORK / "baghban_preview.mp4" if PREVIEW else OUT / "baghban_reel_4k.mp4"
    OUT.mkdir(parents=True, exist_ok=True)
    run(["-f", "concat", "-safe", 0, "-i", lst, "-i", audio, "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", final])
    print("done", final)


if __name__ == "__main__":
    main()
