"""AI job eater reel ("Will AI take your job?"): clips 1-8 -> sharp cuts, instant zooms, Montserrat Bold (NO backgrounds).
Captions sit just under the chin; headlines just above the head. While the Stanford and PwC studies are cited, the real
report pages (crops in work/sources: PwC press release, Stanford AI Index 2026 ch.4) are shown over a blurred take.
Clip 1 keeps the camera-to-face start. False starts are removed (clips 2, 4, 7).

Usage:  python media/ai_job_eater/build_ai_job_eater.py [--preview]
Output: media/upload_ready/4k/ai_job_eater_reel_4k.mp4   (preview -> media/ai_job_eater/work/)
"""
import json, subprocess, sys
from pathlib import Path
import av
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]   # repo root (script lives in media/<video>/)
SRC = ROOT / "media" / "ai_job_eater"
WORK = SRC / "work"
OUT = ROOT / "media/upload_ready/4k"
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 30
PREVIEW = "--preview" in sys.argv
S = 0.25 if PREVIEW else 1.0
W, H = int(2160 * S), int(3840 * S)
px = lambda v: int(round(v * 2 * S))                      # layout units are 1080x1920 design px
FONT = WORK / "fonts" / "Montserrat.ttf"
WHITE, YELLOW, BLACK = (255, 255, 255), (255, 214, 10), (0, 0, 0)
CYAN, GREEN, PINK = (53, 224, 255), (118, 255, 61), (255, 70, 110)
SIL, PAD, CHIN_PIN, TOP_MIN, HEAD_H, ZMAX = 0.30, 0.06, 0.675, 150, 118, 1.2
CLIPS = [1, 2, 3, 4, 5, 6, 7, 8]
# measured with a ruler overlay (fractions of frame height)
CHIN = {1: .66, 2: .69, 3: .68, 4: .605, 5: .67, 6: .68, 7: .615, 8: .66}
HEAD = {1: .172, 2: .215, 3: .205, 4: .156, 5: .22, 6: .22, 7: .196, 8: .225}
START = {}
END = {1: 3.50, 3: 5.167, 7: 7.067}
FREEZE = {1: 3.433, 3: 5.067, 6: 5.80, 7: 6.967}                  # eyes drop to the stop button on the last syllable: hold this frame
TAKE = {2: [1], 4: [1], 7: [1]}                           # keep only the good take
FIX = {1: {"sirif": "sirf"}, 7: {"mashwar": "mashwara"}}
WORDS = {                                                 # clip: "word@source_seconds ..." (hand-checked wording)
    2: "Stanford@2.20 ke@2.81 2026@2.97 AI@3.85 Index@4.13 ke@4.49 mutabiq,@4.67 22@5.55 se@5.69 25@5.81 saal@6.17 ke@6.45 "
       "developers@6.60 ki@7.05 AI@7.23 jobs@7.59 taqreeban@7.93 20%@8.55 tak@9.13 kam@9.27 ho@9.47 chuki@9.65 hain.@9.83",
    4: "Lekin@1.75 doosri@2.05 taraf@2.39 humein@2.67 yeh@2.85 bhi@2.97 sunne@3.09 ko@3.39 milta@3.53 hai@3.79 ke@3.91 "
       "AI@4.07 based@4.43 engineers@4.77 ko@5.33 50%@5.57 zyada@6.29 salary@6.57 mil@6.91 rahi@7.13 hai.@7.23",
    5: "Jaisa@0.00 PwC@0.20 ki@0.86 2025@1.02 ki@1.68 report@1.86 mein@2.16 likha@2.32 tha.@2.52",
    6: "To@0.00 agar@0.10 seedhe@0.26 lafzon@0.56 mein@0.86 baat@0.96 ki@1.24 jaye@1.40 na,@1.60 to@1.78 4@1.88 juniors@2.16 "
       "ke@2.60 bajaye@2.72 ek@3.04 mid-level@3.32 AI@4.04 use@4.32 karne@4.58 wala@4.92 banda@5.12 rakha@5.38 ja@5.70 raha@5.80 hai.@5.84",
    3: "Iski@0.00 ek@0.30 wajah@0.46 yeh@0.66 hai@0.86 ke@0.94 boilerplates,@1.06 tests@2.08 aur@2.50 bugs@2.80 jo@3.12 hain@3.24 "
       "na,@3.40 woh@3.55 ab@3.68 AI@3.72 se@4.04 resolve@4.14 kar@4.50 liye@4.74 jaate@4.88 hain.@5.12",
    8: "Kyunki@0.16 yahi@0.39 woh@0.59 cheezein@0.71 hain@1.03 jo@1.15 aapko@1.21 dekh@1.57 aur@1.75 decide@1.91 karke@2.29 "
       "AI@2.61 se@2.87 banwani@3.05 hain.@3.40",
}
# report cards: clip: [(from, to, card)] in source seconds (None = clip start / end)
SHOW = {2: [(3.75, 6.60, "st1"), (6.60, None, "st2")], 4: [(5.50, None, "pw1")], 5: [(None, None, "pw2")]}
Wt, Y, C, G, P = [(lambda col: (lambda t: (t, col)))(c) for c in
                  ((255, 255, 255), (255, 214, 10), (53, 224, 255), (118, 255, 61), (255, 70, 110))]
HEADS = [                                                 # (clip, source_seconds or None, [(text, colour)], size)
    (1, None, [Wt("WILL AI TAKE "), Y("YOUR JOB?")], 80), (1, 2.42, [P("HALF "), Wt("TRUE.")], 96),
    (2, None, [C("STANFORD "), Wt("SAYS...")], 84), (2, 3.75, [C("STANFORD "), Wt("AI INDEX 2026")], 80),
    (2, 6.60, [Y("AGE 22-25: "), P("-20% JOBS")], 84),
    (3, None, [Wt("ONE "), Y("REASON:")], 84), (3, 1.06, [P("BOILERPLATE. "), Wt("TESTS. "), P("BUGS.")], 80),
    (3, 3.55, [C("AI "), Wt("DOES THIS NOW")], 84),
    (4, None, [Wt("THE "), G("OTHER SIDE")], 84), (4, 5.50, [G("56% "), Wt("WAGE PREMIUM")], 84),
    (5, None, [Y("PWC 2025 "), Wt("REPORT")], 84),
    (6, None, [Wt("TEAMS ARE "), Y("CHANGING")], 80), (6, 1.88, [Y("4 JUNIORS "), Wt("VS "), C("1 AI USER?")], 80),
    (7, None, [Wt("MY "), Y("ADVICE:")], 88), (7, 4.95, [C("ARCHITECTURE")], 88), (7, 5.61, [Wt("+ "), G("SYSTEM DESIGN")], 88),
    (8, None, [Wt("YOU DECIDE, "), C("AI BUILDS")], 80), (8, 1.91, [Y("SEND THIS "), Wt("TO A FRIEND")], 80),
]
grid = lambda t: round(t * FPS) / FPS
norm = lambda w: "".join(c for c in w.lower() if c.isalnum() or c == "'")
COLOR = {}
for _words, _col in ((("salary", "zyada", "50", "56", "pwc"), GREEN), (("ai", "stanford", "index", "architecture", "system", "design"), CYAN),
                     (("job", "jobs", "developers", "developer", "engineers", "juniors", "coding"), YELLOW),
                     (("kha", "aadha", "20", "kam", "bugs", "tests", "boilerplates"), PINK)):
    for _w in _words:
        COLOR[_w] = _col


def font(size):
    f = ImageFont.truetype(str(FONT), px(size))
    f.set_variation_by_axes([700])                            # Montserrat Bold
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
        if i in WORDS:
            pairs = [t.rsplit("@", 1) for t in WORDS[i].split()]
            words = [(w.replace("_", " "), float(a), float(pairs[n + 1][1]) if n + 1 < len(pairs) else segs[-1]["b"])
                     for n, (w, a) in enumerate(pairs)]
        rms = energy(i); thr_all = 0.12 * np.percentile(rms, 75)
        k0 = int(max(0, segs[0]["a"] - 0.25) * 100)
        onset = next((k for k in range(k0, len(rms) - 6) if (rms[k:k + 6] > thr_all).sum() >= 5), int(segs[0]["a"] * 100)) / 100
        s0 = 0.0 if i == 1 else grid(max(0, onset - 0.08))               # clip 1 keeps the camera-to-face start
        s0 = grid(START.get(i, s0))
        e0 = grid(END.get(i, min(segs[-1]["b"] + 0.06, c["dur"] - 0.01)))
        words = [(w, max(a, s0), max(b, s0 + 0.1)) for w, a, b in words]  # Whisper starts some first words in the silence we cut
        lo, hi = int(s0 * 100), int(e0 * 100)
        thr = 0.10 * np.percentile(rms[lo:hi], 75); quiet = rms[lo:hi] < thr
        ranges, cur, k = [], s0, 0
        while k < len(quiet):
            if quiet[k]:
                j = k
                while j < len(quiet) and quiet[j]:
                    j += 1
                if (j - k) / 100 >= SIL and k > 0 and j < len(quiet) and not (i == 1 and (lo + k) / 100 < 0.6):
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


def Wd(clips, i, word, nth=1):
    n = 0
    for w, a, b in clips[i]["words"]:
        if norm(w) == norm(word):
            n += 1
            if n == nth:
                return grid(tl(clips, i, a))
    raise KeyError((i, word, [w for w, _, _ in clips[i]["words"]]))


def build_shows(clips):
    return [dict(clip=i, t0=clips[i]["start"] if a is None else grid(tl(clips, i, a)),
                 t1=clips[i]["end"] if b is None else grid(tl(clips, i, b)), card=name)
            for i, spans in SHOW.items() for a, b, name in spans]


def build_headlines(clips):
    hs = [dict(clip=i, t0=clips[i]["start"] if a is None else grid(tl(clips, i, a)), segs=segs, size=size) for i, a, segs, size in HEADS]
    for n, h in enumerate(hs):
        nxt = hs[n + 1] if n + 1 < len(hs) and hs[n + 1]["clip"] == h["clip"] else None
        h["t1"] = nxt["t0"] if nxt else clips[h["clip"]]["end"]
    return hs


# ---------------- shots -------------------------------------------------------------------------
def zoom_cap(i):
    """largest zoom that still leaves room for a headline above the head with the chin pinned"""
    need = (14 + TOP_MIN + HEAD_H) / 1920
    return min(ZMAX, max(1.0, (CHIN_PIN - need) / (CHIN[i] - HEAD[i])))


def make_shots(clips, shows):
    shots, flip = [], 0
    for i in CLIPS:
        for p in clips[i]["pieces"]:
            pa, pb = p["off"], p["off"] + p["b"] - p["a"]
            ws = [(w, tl(clips, i, a), tl(clips, i, min(b, p["b"]))) for w, a, b in clips[i]["words"]
                  if p["a"] - 0.05 <= (a + b) / 2 < p["b"] + 0.05]
            mine = [c for c in shows if c["clip"] == i]
            edges = {t for c in mine for t in (c["t0"], c["t1"]) if pa + 0.15 < t < pb - 0.15}
            cuts, last = [pa], pa                             # sharp cut roughly every phrase, never around a report card
            for a, b in zip(ws, ws[1:]):
                if (a[0][-1] in ".,?!" or b[1] - last >= 1.7) and b[1] - last >= 0.9 and pb - b[1] >= 0.6:
                    cut = grid((a[2] + b[1]) / 2 if b[1] > a[2] else b[1])
                    if not any(c["t0"] - 0.6 < cut < c["t1"] + 0.6 for c in mine):
                        cuts.append(cut); last = cut
            cuts = sorted(set(cuts) | edges | {pb})
            for t0, t1 in zip(cuts, cuts[1:]):
                t0, t1 = grid(t0), grid(t1)
                if t1 - t0 < 1 / FPS:
                    continue
                card = next((c["card"] for c in mine if c["t0"] - 0.05 <= (t0 + t1) / 2 < c["t1"]), None)
                hi = zoom_cap(i)
                z = 1.0 if card or flip % 2 == 0 else (min(hi, 1.16) if i == 1 else hi)
                if i == 1 and flip == 0:
                    z = 1.0                                    # clip 1 opens exactly as recorded
                flip += 0 if card else 1
                shots.append(dict(clip=i, t0=t0, t1=t1, a=p["a"] + (t0 - p["off"]), z=round(z, 3), card=card,
                                  words=[w for w in ws if t0 - 0.05 <= w[1] < (t1 + 9 if t1 >= grid(pb) else t1 - 0.05)]))
    for a, b in zip(shots, shots[1:]):
        b["t0"] = a["t1"]
    return shots


# ---------------- text (no backgrounds: outline + soft shadow only) ------------------------------
def text_img(segs, size):
    max_w = W - px(70)
    sz = size
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while True:
        f = font(sz)
        wd = sum(d.textlength(t, font=f) for t, _ in segs)
        if wd + px(40) <= max_w or sz <= 36:
            break
        sz -= 3
    st = max(2, int(px(sz) * 0.10))
    bb = d.textbbox((0, 0), "HgÁ", font=f)
    w, h = int(wd) + px(40), bb[3] - bb[1] + px(34)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = px(20); y = px(12) - bb[1]
    for t, col in segs:
        ImageDraw.Draw(sh).text((x + px(3), y + px(6)), t, font=f, fill=(0, 0, 0, 170), stroke_width=st, stroke_fill=(0, 0, 0, 170))
        ImageDraw.Draw(img).text((x, y), t, font=f, fill=col + (255,), stroke_width=st, stroke_fill=BLACK + (255,))
        x += d.textlength(t, font=f)
    sh.alpha_composite(img)
    return sh


def framed(path, width):
    """a report crop with rounded corners and a soft shadow"""
    im = Image.open(path).convert("RGB")
    w = px(width); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=px(22), fill=255)
    pad = px(30)
    out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    shadow = Image.new("RGBA", out.size, (0, 0, 0, 0)); shadow.paste((0, 0, 0, 190), (pad, pad + px(12)), mask)
    out.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(px(14))))
    out.paste(im, (pad, pad), mask)
    return out


def card_layer(name):
    """full-frame transparent layer; everything stays between the headline (y 190) and the captions (y 1490)"""
    d = WORK / "sources"
    parts = {"st1": lambda: [framed(d / "card_stanford_a.png", 1000)],
             "st2": lambda: [framed(d / "card_stanford_a.png", 740), framed(d / "card_stanford_b.png", 1020)],
             "pw1": lambda: [framed(d / "card_pwc_a.png", 1020)],
             "pw2": lambda: [framed(d / "card_pwc_b.png", 1020), framed(d / "card_pwc_c.png", 1020),
                             text_img([("+56% ", GREEN), ("PAY", WHITE)], 150), text_img([("FOR AI SKILLS", YELLOW)], 76)]}[name]()
    gap = -px(24)
    total = sum(p.height for p in parts) + gap * (len(parts) - 1)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    y = px(850) - total // 2
    for p in parts:
        layer.alpha_composite(p, ((W - p.width) // 2, y)); y += p.height + gap
    return layer


def caption_chunks(words):
    chunks, cur = [], []
    for w in words:
        if cur and sum(len(x[0]) for x in cur) + len(w[0]) > 16:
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


# ---------------- geometry ----------------------------------------------------------------------
def face_geo(i, z):
    y = min(max(z * CHIN[i] - CHIN_PIN, 0), z - 1)
    return z * CHIN[i] - y, z * HEAD[i] - y, y               # chin_out, head_out, crop offset (fractions of H)


def overlays(k, sh, heads):
    d = sh["t1"] - sh["t0"]; ov = []
    chin_out, head_out, _ = face_geo(sh["clip"], sh["z"])
    cy = px(1490) if sh["card"] else int(chin_out * H + px(82))   # caption: under the card, or just under the chin
    if sh["card"]:
        p = WORK / f"card_{k}.png"; card_layer(sh["card"]).save(p)
        ov.append(dict(png=p, x="0", y=0, t0=0, t1=d))
    for n, hd in enumerate(heads):
        a, b = max(hd["t0"], sh["t0"]), min(hd["t1"], sh["t1"])
        if b - a < 1 / FPS:
            continue
        img = text_img(hd["segs"], hd["size"]); p = WORK / f"hd_{k}_{n}.png"; img.save(p)
        y = px(185) if sh["card"] else max(px(TOP_MIN), int(head_out * H + px(6) - img.height))   # just above the head
        ov.append(dict(png=p, x=f"({W}-{img.width})/2", y=y, t0=a - sh["t0"], t1=b - sh["t0"]))
    chunks = caption_chunks(sh["words"])
    for j, ch in enumerate(chunks):
        segs = [(w[0].upper().replace("CVS", "CVs") + (" " if q < len(ch) - 1 else ""), COLOR.get(norm(w[0]), WHITE)) for q, w in enumerate(ch)]
        img = text_img(segs, 70); p = WORK / f"cap_{k}_{j}.png"; img.save(p)
        t0 = 0 if j == 0 else max(0, ch[0][1] - sh["t0"] - 0.03)
        t1 = d if j == len(chunks) - 1 else max(t0 + 0.1, chunks[j + 1][0][1] - sh["t0"] - 0.03)
        ov.append(dict(png=p, x=f"({W}-{img.width})/2", y=cy - img.height // 2, t0=t0, t1=t1))
    return ov


# ---------------- rendering ---------------------------------------------------------------------
def render_shot(k, sh, heads):
    out = WORK / f"shot_{k:02d}{'_p' if PREVIEW else ''}.mp4"
    if not PREVIEW and out.exists():                         # resume: reuse finished 4K shots
        return out
    d = round((sh["t1"] - sh["t0"]) * FPS) / FPS
    _, _, yoff = face_geo(sh["clip"], sh["z"])
    fz = FREEZE.get(sh["clip"])
    src_len = max(1 / FPS, fz - sh["a"]) if fz and sh["a"] + d > fz else d
    inputs = ["-ss", f"{sh['a']:.3f}", "-t", f"{src_len:.3f}", "-i", SRC / f"{sh['clip']}.mp4"]
    look = (f"scale=270:480,boxblur=7:2,scale={W}:{H}:flags=bilinear,eq=brightness=-0.28:saturation=0.8" if sh["card"] else
            f"scale={int(W * sh['z'])}:-2:flags=lanczos,crop={W}:{H}:x='(iw-{W})/2':y='{yoff * H:.1f}',eq=contrast=1.05:saturation=1.1,unsharp=5:5:0.4")
    f = [f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,{look},setsar=1[v0]"]
    last, n = "v0", 1
    for o in overlays(k, sh, heads):
        inputs += ["-loop", 1, "-t", f"{d:.3f}", "-i", o["png"]]
        f.append(f"[{last}][{n}:v]overlay=x={o['x']}:y={o['y']}:enable='between(t,{o['t0']:.3f},{o['t1']:.3f})'[o{n}]")
        last = f"o{n}"; n += 1
    f.append(f"[{last}]scale=in_range=auto:out_range=tv,format=yuv420p[fin]")
    run(inputs + ["-filter_complex", ";".join(f), "-map", "[fin]", "-frames:v", round(d * FPS), "-r", FPS, "-an", "-c:v", "libx264",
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
    WORK.mkdir(exist_ok=True)
    clips, total = build_voice()
    shows, heads = build_shows(clips), build_headlines(clips)
    shots = make_shots(clips, shows)
    print(f"{len(shots)} shots, {total:.2f}s", flush=True)
    files = []
    for k, sh in enumerate(shots):
        print(k, f"clip{sh['clip']}", f"{sh['t0']:.2f}-{sh['t1']:.2f}", sh["card"] or f"z{sh['z']}", " ".join(w[0] for w in sh["words"]), flush=True)
        files.append(render_shot(k, sh, heads))
    audio = build_audio(clips)
    lst = WORK / "concat.txt"; lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in files))
    final = WORK / "ai_job_eater_preview.mp4" if PREVIEW else OUT / "ai_job_eater_reel_4k.mp4"
    OUT.mkdir(parents=True, exist_ok=True)
    run(["-f", "concat", "-safe", 0, "-i", lst, "-i", audio, "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", final])
    print("done", final)


if __name__ == "__main__":
    main()
