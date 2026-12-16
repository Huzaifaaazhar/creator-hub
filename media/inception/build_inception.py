"""Inception dream-game reel: voice clips 1-13 + gameplay 01-06 -> 9:16 4K, under 90 s.
Typography: Montserrat Black (free stand-in for Gotham) with wide tracking + Oswald Bold headlines, NO backgrounds.
Palette: charcoal / warm browns / muted orange / cool blue; text flips light or dark to suit the footage behind it.
Captions sit just under the chin; headline text just above the head (or under the captions when there is no room).
Retakes removed (clip 1 keeps its camera-to-face move before the good take). Second-last shot: spinning totem; last: clip 13.

Usage:  python media/inception/build_inception.py [--preview]
Output: media/upload_ready/4k/inception_reel_4k.mp4   (preview -> media/inception/work/)
"""
import json, subprocess, sys
from pathlib import Path
import av
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]   # repo root (script lives in media/<video>/)
SRC = ROOT / "media" / "inception"
WORK = SRC / "work"
OUT = ROOT / "media/upload_ready/4k"
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 30
PREVIEW = "--preview" in sys.argv
S = 0.25 if PREVIEW else 1.0
W, H = int(2160 * S), int(3840 * S)
px = lambda v: int(round(v * 2 * S))                      # layout units are 1080x1920 design px
FD = WORK / "fonts"
GAMES = {1: "01_entry_boot", 2: "02_build_and_fold_the_city", 3: "03_zero_gravity_first_person",
         4: "04_dream_or_reality", 5: "05_dream_layers_and_kick", 6: "06_totem_spinning_top"}
# palette
CHARCOAL, BROWN, ORANGE_D, BLUE_D = (35, 26, 20), (72, 55, 44), (164, 82, 30), (30, 90, 140)
IVORY, ORANGE_L, BLUE_L = (240, 234, 226), (226, 150, 92), (146, 196, 236)
SCHEME = {"light": dict(text=CHARCOAL, a=ORANGE_D, b=BLUE_D, halo=(248, 244, 238), shadow=(255, 250, 244)),
          "dark": dict(text=IVORY, a=ORANGE_L, b=BLUE_L, halo=CHARCOAL, shadow=(0, 0, 0))}
SIL, PAD, CHIN_PIN, TOP_MIN = 0.38, 0.07, 0.66, 190
N = 13
CHIN = {1: .62, 2: .61, 3: .66, 4: .66, 5: .63, 6: .63, 7: .66, 8: .67, 9: .60, 10: .64, 11: .67, 12: .66, 13: .65}
HEAD = {1: .22, 2: .21, 3: .26, 4: .26, 5: .23, 6: .22, 7: .24, 8: .24, 9: .18, 10: .27, 11: .25, 12: .24, 13: .20}
TAKE = {1: (4.20, [2])}          # clip 1: start on the camera move (4.2 s); keep only the 3rd speech piece (good take)
FIX = {2: {"me": "mein"}, 12: {"ban": "bend"}}
ORANGE_WORDS = {"dream", "dreams", "inception", "architect", "build", "totem", "game", "design", "designing"}
BLUE_WORDS = {"gravity", "time", "wind", "layers", "first", "person", "reality", "city", "island", "abstract", "dreaming"}
grid = lambda t: round(t * FPS) / FPS
norm = lambda w: "".join(c for c in w.lower() if c.isalnum() or c == "'")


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
    for i in range(1, N + 1):
        c = data[str(i)]
        segs = [c["segs"][k] for k in TAKE[i][1]] if i in TAKE else c["segs"]
        words = [(FIX.get(i, {}).get(w, w), a, b) for s in segs for w, a, b in s["words"]]
        rms = energy(i); thr_all = 0.12 * np.percentile(rms, 75)
        start = segs[0]["a"]
        k0 = int(max(0, start - 0.3) * 100)
        onset = next((k for k in range(k0, len(rms) - 6) if (rms[k:k + 6] > thr_all).sum() >= 5), int(start * 100)) / 100
        s0 = TAKE[i][0] if i in TAKE else grid(max(0, onset - 0.08))
        e0 = grid(min(segs[-1]["b"] + 0.06, c["dur"] - 0.01))
        lo, hi = int(s0 * 100), int(e0 * 100)
        thr = 0.10 * np.percentile(rms[lo:hi], 75); quiet = rms[lo:hi] < thr
        ranges, cur, k = [], s0, 0
        while k < len(quiet):
            if quiet[k]:
                j = k
                while j < len(quiet) and quiet[j]:
                    j += 1
                if (j - k) / 100 >= SIL and k > 0 and j < len(quiet) and not (i in TAKE and (lo + k) / 100 < 5.1):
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
        raise KeyError((i, word, [w for w, _, _ in clips[i]["words"]]))
    St = lambda i: clips[i]["start"]
    En = lambda i: clips[i]["end"]
    game = lambda t0, t1, g, a, b: dict(kind="game", t0=t0, t1=t1, src=GAMES[g], a=a, b=b)
    face = lambda t0, t1, i, z: dict(kind="face", t0=t0, t1=t1, clip=i, z=z)
    shots = [
        face(St(1), En(1), 1, 1.0),
        face(St(2), Wd(2, "kuch"), 2, 1.10), face(Wd(2, "kuch"), En(2), 2, 1.22),
        game(St(3), En(3), 1, 0.4, 8.0),                                  # boot of the dream machine, "your mind is the architect"
        face(St(4), En(4), 4, 1.12),
        game(St(5), En(5), 1, 6.6, 9.9),                                  # "Construct a dream" start screen
        face(St(6), Wd(6, "from"), 6, 1.22),
        game(Wd(6, "from"), En(7), 2, 0.2, 9.9),                          # worlds: city built, then folded
        face(St(8), Wd(8, "everything"), 8, 1.12),
        game(Wd(8, "everything"), En(8), 3, 0.3, 6.8),                    # physics / gravity playground
        face(St(9), Wd(9, "as"), 9, 1.22),
        game(Wd(9, "as"), En(9), 3, 6.9, 10.0),                           # first-person view
        face(St(10), Wd(10, "over"), 10, 1.10),
        game(Wd(10, "over"), En(10), 5, 0.2, 9.8),                        # dream layers and the kick
        face(St(11), Wd(11, "you"), 11, 1.20),
        game(Wd(11, "you"), En(11), 4, 0.3, 9.8),                      # dream-or-reality tests
        face(St(12), Wd(12, "and"), 12, 1.12),
        game(Wd(12, "and"), En(12), 6, 0.2, 9.8),                         # second-last shot: spinning totem
        face(St(13), En(13), 13, 1.24),                                   # last shot
    ]
    for s in shots:
        s["t0"], s["t1"] = grid(s["t0"]), grid(s["t1"])
    for a, b in zip(shots, shots[1:]):
        b["t0"] = a["t1"]
    shots[-1]["t1"] = grid(total)
    st = lambda t0, t1, size, text: dict(t0=t0, t1=t1, size=size, text=text)
    stickers = [
        st(St(1), En(1), 100, "INCEPTION DREAM GAME"),
        st(St(2), En(2), 92, "INCEPTION BUT REAL"),
        st(St(3), En(3), 96, "ARCHITECT YOUR DREAM"),
        st(St(4), En(4), 92, "I BUILT THIS GAME"),
        dict(st(St(5), En(5), 96, "ENTER THE DREAM"), gy=105),   # clear of the game's own title
        st(St(6), En(7), 96, "BUILD ANY WORLD"),
        st(St(8), En(8), 96, "BEND THE PHYSICS"),
        st(St(9), En(9), 96, "FIRST PERSON"),
        st(St(10), En(10), 96, "DREAM WITHIN A DREAM"),
        st(St(11), En(11), 96, "DREAM OR REALITY"),
        st(St(12), En(12), 96, "BEND THE RULES"),
        st(St(13), En(13), 104, "AM I DREAMING?"),
    ]
    return shots, stickers


# ---------------- text (no backgrounds) ---------------------------------------------------------
_fc = {}


def font(kind, size):
    key = (kind, size)
    if key not in _fc:
        path, wght = (FD / "Montserrat.ttf", 900) if kind == "cap" else (FD / "Oswald.ttf", 700)
        f = ImageFont.truetype(str(path), px(size))
        f.set_variation_by_axes([wght])
        _fc[key] = f
    return _fc[key]


def text_png(text, kind, size, scheme, path):
    """wide-tracked uppercase text with a thin halo and soft shadow; accent words in warm orange / cool blue"""
    c = SCHEME[scheme]
    words = text.upper().split()
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    max_w, sz = W - px(80), size
    while True:
        f = font(kind, sz)
        tr = px(sz) * (0.07 if kind == "cap" else 0.09)                     # wide architectural letter-spacing
        space = px(sz) * 0.34
        widths = [sum(d.textlength(ch, font=f) for ch in w) + tr * (len(w) - 1) for w in words]
        total = sum(widths) + space * (len(words) - 1)
        if total + px(60) <= max_w or sz <= 34:
            break
        sz -= 3
    asc, desc = f.getmetrics()
    w, h = int(total) + px(60), asc + desc + px(30)
    fill = Image.new("RGBA", (w, h), (0, 0, 0, 0)); halo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    st = max(2, int(px(sz) * 0.055))
    x, base = float(px(30)), px(12) + asc
    for word in words:
        key = norm(word)
        col = c["a"] if key in ORANGE_WORDS else c["b"] if key in BLUE_WORDS else c["text"]
        for ch in word:
            ImageDraw.Draw(glow).text((x, base + px(3)), ch, font=f, anchor="ls", fill=c["shadow"] + (235,), stroke_width=st * 3, stroke_fill=c["shadow"] + (235,))
            ImageDraw.Draw(halo).text((x, base), ch, font=f, anchor="ls", fill=c["halo"] + (255,), stroke_width=st, stroke_fill=c["halo"] + (255,))
            ImageDraw.Draw(fill).text((x, base), ch, font=f, anchor="ls", fill=col + (255,))
            x += d.textlength(ch, font=f) + tr
        x += space - tr
    glow = glow.filter(ImageFilter.GaussianBlur(px(7)))
    a = np.array(glow); a[..., 3] = (a[..., 3] * 0.65).astype(np.uint8); glow = Image.fromarray(a)
    glow.alpha_composite(halo); glow.alpha_composite(fill)
    glow.save(path)
    return glow.size


def caption_chunks(words):
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or sum(len(x[0]) for x in cur) > 14 or w[0][-1] in ".,?!":
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    return chunks


# ---------------- geometry / background --------------------------------------------------------
def face_geo(i, z):
    y = min(max(z * CHIN[i] - CHIN_PIN, 0), z - 1)
    return z * CHIN[i] - y, z * HEAD[i] - y, y


_bg = {}


def scheme_for(sh, yfrac):
    """'light' footage behind the text -> dark lettering, and the other way round"""
    if sh["kind"] == "face":
        return "light"
    key = (sh["src"], round(sh["a"], 2), round(sh["b"], 2), round(yfrac, 2))
    if key not in _bg:
        vals = []
        for q in (0.25, 0.5, 0.75):
            t = sh["a"] + (sh["b"] - sh["a"]) * q
            p = WORK / "tmp_bg.png"
            run(["-ss", f"{t:.2f}", "-i", SRC / f"{sh['src']}.mp4", "-frames:v", "1", "-vf", "scale=108:192", p])
            g = np.array(Image.open(p).convert("L"), float)
            y = int(yfrac * 192)
            vals.append(np.median(g[max(0, y - 5):y + 6, 10:98]))
        _bg[key] = "light" if np.mean(vals) > 135 else "dark"
    return _bg[key]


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
    cy = int(chin_out * H + px(82))                          # caption line sits just under the chin
    for n, st in enumerate(stickers):
        a, b = max(st["t0"], sh["t0"]), min(st["t1"], sh["t1"])
        if b - a < 1 / FPS:
            continue
        p = WORK / f"kw_{k}_{n}.png"
        sch = scheme_for(sh, 270 / 1920)
        w, h = text_png(st["text"], "head", st["size"], sch, p)
        if sh["kind"] == "game":
            y = px(st.get("gy", 215))
        else:
            room = head_out * H - px(10) - px(TOP_MIN)
            y = int(head_out * H - px(10) - h) if room >= h else cy + px(84)
        ov.append(dict(png=p, x=f"({W}-{w})/2", y=y, t0=a - sh["t0"], t1=b - sh["t0"]))
    chunks = caption_chunks(sh["words"])
    for j, ch in enumerate(chunks):
        p = WORK / f"cap_{k}_{j}.png"
        w, h = text_png(" ".join(x[0].rstrip(".,?!") for x in ch), "cap", 62, scheme_for(sh, cy / H), p)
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
        f = [f"[0:v]{vf},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5,eq=contrast=1.04:saturation=1.05,setsar=1[v0]"]
    else:
        i = sh["clip"]
        p = next(p for p in clips[i]["pieces"] if p["off"] - 1e-6 <= sh["t0"] < p["off"] + p["b"] - p["a"] - 1e-6)
        a = p["a"] + (sh["t0"] - p["off"])
        _, _, yoff = face_geo(i, sh["z"])
        inputs = ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC / f"{i}.mp4"]
        f = [f"[0:v]fps={FPS},scale={int(W * sh['z'])}:-2:flags=lanczos,crop={W}:{H}:x='(iw-{W})/2':y='{yoff * H:.1f}',"
             f"eq=contrast=1.05:saturation=1.08,unsharp=5:5:0.4,setsar=1[v0]"]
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
            inp += ["-ss", f"{p['a']:.3f}", "-t", f"{p['b'] - p['a']:.3f}", "-i", SRC / f"{i}.mp4"]
            mute = ""
            if i == 1 and p["a"] < 4.9:                                   # camera move: silence leftover noise before the line
                mute = f",volume=enable='lt(t,{max(0, 4.98 - p['a']):.2f})':volume=0.15"
            parts.append(f"[{n}:a]aresample=48000{mute},afade=t=in:d=0.006,afade=t=out:st={p['b'] - p['a'] - 0.006:.3f}:d=0.006[a{n}]"); n += 1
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
    final = WORK / "inception_preview.mp4" if PREVIEW else OUT / "inception_reel_4k.mp4"
    OUT.mkdir(parents=True, exist_ok=True)
    run(["-f", "concat", "-safe", 0, "-i", lst, "-i", audio, "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", final])
    print("done", final)


if __name__ == "__main__":
    main()
