"""AI job titles reel: clips 1-6, 8-10 -> sharp cuts, instant zooms, Montserrat Bold (NO backgrounds), title cards.
Captions sit just under the chin; headlines sit just above the head (zoom is capped so there is always room).
During the title list each job title appears as a card below the chin the moment it is said.
Clip 1 keeps the camera-to-face start. Retakes are removed (clip 5 first take, clip 9 false start).

Usage:  python media/ai_terms/build_ai_terms.py [--preview]
Output: media/upload_ready/4k/ai_terms_reel_4k.mp4   (preview -> media/ai_terms/work/)
"""
import json, subprocess, sys
from pathlib import Path
import av
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]   # repo root (script lives in media/<video>/)
SRC = ROOT / "media" / "ai_terms"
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
CYAN, GREEN, PINK = (53, 224, 255), (92, 245, 140), (255, 110, 170)
SIL, PAD, CHIN_PIN, TOP_MIN, HEAD_H, ZMAX = 0.30, 0.06, 0.675, 150, 118, 1.2
CLIPS = [1, 2, 3, 4, 5, 6, 8, 9, 10]                      # there is no 7.mp4 in the folder
# measured with a ruler overlay (fractions of frame height)
CHIN = {1: .61, 2: .645, 3: .70, 4: .705, 5: .695, 6: .69, 8: .66, 9: .665, 10: .68}
HEAD = {1: .172, 2: .19, 3: .21, 4: .245, 5: .265, 6: .236, 8: .214, 9: .252, 10: .208}   # highest hair row in the kept range
START = {8: 0.833}                                        # before this: only a click, with the eyes on the button
END = {6: 2.033, 8: 3.80}
FREEZE = {6: 1.833, 8: 3.567}                             # eyes drop to the stop button while the last word finishes: hold this frame
TAKE = {5: [1], 9: [1]}                                   # keep only the good take
FIX = {1: {"Dasio": "Dasiyon", "CVR": "CVs", "jaga": "jagah", "Hosekta": "Ho sakta"},
       2: {"jati": "jaati", "re": "reh"}, 3: {"dhunte": "dhoondte", "huye": "hue", "ye": "yeh"},
       8: {"sub": "sab", "sa": "saath"}, 9: {"me": "mein", "cheezhe": "cheezein"}, 10: {"yaani.": "ya nahi."}}
TITLE_CLIPS = {4, 5, 6}
# (clip, first word of the title, card lines, colour) in the order spoken
CARDS = [(4, "ai", ["AI AUTOMATION", "ENGINEER"], CYAN), (4, "workflow", ["WORKFLOW", "SPECIALIST"], GREEN),
         (4, "data", ["DATA AUTOMATION", "ENGINEER"], YELLOW), (5, "ai", ["AI INTEGRATION", "SPECIALIST"], PINK),
         (6, "business", ["BUSINESS PROCESS", "AUTOMATION SPECIALIST"], CYAN)]
grid = lambda t: round(t * FPS) / FPS
norm = lambda w: "".join(c for c in w.lower() if c.isalnum() or c == "'")
COLOR = {}
for _words, _col in ((("cvs", "cv", "apply", "title", "titles", "reply", "jawab", "issue", "save"), YELLOW),
                     (("ai", "engineer", "search"), CYAN), (("jobs", "job", "projects", "banao", "skills"), GREEN),
                     (("150", "nahi", "different", "description", "descriptions"), PINK)):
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


def build_cards(clips):
    cards = [dict(clip=c, t0=max(clips[c]["start"], Wd(clips, c, w) - 0.03), lines=ln, color=col, n=k + 1)
             for k, (c, w, ln, col) in enumerate(CARDS)]
    for k, cd in enumerate(cards):
        nxt = cards[k + 1] if k + 1 < len(cards) and cards[k + 1]["clip"] == cd["clip"] else None
        cd["t1"] = nxt["t0"] if nxt else clips[cd["clip"]]["end"]
    first = {}
    for cd in cards:                                          # the first card of a clip is up from the clip's first frame
        if cd["clip"] not in first:
            cd["t0"] = clips[cd["clip"]]["start"]; first[cd["clip"]] = True
    return cards


def build_headlines(clips):
    St = lambda i: clips[i]["start"]
    En = lambda i: clips[i]["end"]
    W_ = lambda i, w: Wd(clips, i, w)
    Y, C, G, P, Wt = [(lambda col: (lambda t: (t, col)))(c) for c in (YELLOW, CYAN, GREEN, PINK, WHITE)]
    h = lambda t0, t1, segs, size=80: dict(t0=t0, t1=t1, segs=segs, size=size)
    return [
        h(St(1), W_(1, "lekin"), [C("AI JOBS: "), Y("5 TITLES")]),
        h(W_(1, "lekin"), W_(1, "hosakta"), [P("ZERO "), Wt("REPLY?")]),
        h(W_(1, "hosakta"), En(1), [Wt("WRONG "), Y("JOB TITLE?")]),
        h(St(2), W_(2, "different"), [Wt("SAME "), G("WORK")]),
        h(W_(2, "different"), En(2), [Y("DIFFERENT "), Wt("TITLE")]),
        h(St(3), En(6), [Wt("SEARCH THESE "), Y("5")]),
        h(St(8), En(8), [Wt("READ THE "), G("JOB POST")]),
        h(St(9), W_(9, "projects"), [Wt("FIND "), C("COMMON SKILLS")]),
        h(W_(9, "projects"), W_(9, "apni"), [G("BUILD "), Wt("PROJECTS")]),
        h(W_(9, "apni"), En(9), [Y("ADD TO "), Wt("CV")]),
        h(St(10), W_(10, "uske"), [Wt("SEARCH "), C("NEW TITLES")]),
        h(W_(10, "uske"), En(10), [Y("SAVE THIS")], 92),
    ]


# ---------------- shots -------------------------------------------------------------------------
def zoom_cap(i):
    """largest zoom that still leaves room for a headline above the head with the chin pinned"""
    need = (14 + TOP_MIN + HEAD_H) / 1920
    return min(ZMAX, max(1.0, (CHIN_PIN - need) / (CHIN[i] - HEAD[i])))


def make_shots(clips, cards):
    shots, flip = [], 0
    for i in CLIPS:
        for p in clips[i]["pieces"]:
            pa, pb = p["off"], p["off"] + p["b"] - p["a"]
            ws = [(w, tl(clips, i, a), tl(clips, i, min(b, p["b"]))) for w, a, b in clips[i]["words"]
                  if p["a"] - 0.05 <= (a + b) / 2 < p["b"] + 0.05]
            cuts = [pa]
            if i in TITLE_CLIPS:                              # one shot per job title
                cuts += [grid(c["t0"]) for c in cards if c["clip"] == i and pa + 0.2 < c["t0"] < pb - 0.2]
            else:                                             # sharp cut roughly every phrase, never inside a word
                last = pa
                for a, b in zip(ws, ws[1:]):
                    if (a[0][-1] in ".,?!" or b[1] - last >= 1.7) and b[1] - last >= 0.9 and pb - b[1] >= 0.6:
                        cut = grid((a[2] + b[1]) / 2 if b[1] > a[2] else b[1])
                        cuts.append(cut); last = cut
            cuts.append(pb)
            for t0, t1 in zip(cuts, cuts[1:]):
                t0, t1 = grid(t0), grid(t1)
                if t1 - t0 < 1 / FPS:
                    continue
                hi = zoom_cap(i)
                z = 1.0 if flip % 2 == 0 else (min(hi, 1.16) if i == 1 else hi)
                if i == 1 and flip == 0:
                    z = 1.0                                    # clip 1 opens exactly as recorded
                flip += 1
                shots.append(dict(clip=i, t0=t0, t1=t1, a=p["a"] + (t0 - p["off"]), z=round(z, 3),
                                  words=[w for w in ws if t0 - 0.05 <= w[1] < t1 - 0.05]))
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


def card_img(card):
    rows = [text_img([(f"{card['n']}. ", WHITE), (card["lines"][0], card["color"])], 78),
            text_img([(card["lines"][1], card["color"])], 78)]
    w = max(r.width for r in rows)
    h = rows[0].height + rows[1].height - px(18)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(rows[0], ((w - rows[0].width) // 2, 0))
    img.alpha_composite(rows[1], ((w - rows[1].width) // 2, rows[0].height - px(18)))
    return img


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


def overlays(k, sh, heads, cards):
    d = sh["t1"] - sh["t0"]; ov = []
    chin_out, head_out, _ = face_geo(sh["clip"], sh["z"])
    cy = int(chin_out * H + px(82))                          # caption line sits just under the chin
    for n, hd in enumerate(heads):
        a, b = max(hd["t0"], sh["t0"]), min(hd["t1"], sh["t1"])
        if b - a < 1 / FPS:
            continue
        img = text_img(hd["segs"], hd["size"]); p = WORK / f"hd_{k}_{n}.png"; img.save(p)
        y = max(px(TOP_MIN), int(head_out * H + px(6) - img.height))   # just above the head
        ov.append(dict(png=p, x=f"({W}-{img.width})/2", y=y, t0=a - sh["t0"], t1=b - sh["t0"]))
    if sh["clip"] in TITLE_CLIPS:                             # job-title cards replace the word captions
        for n, cd in enumerate(cards):
            a, b = max(cd["t0"], sh["t0"]), min(cd["t1"], sh["t1"])
            if cd["clip"] != sh["clip"] or b - a < 1 / FPS:
                continue
            img = card_img(cd); p = WORK / f"card_{k}_{n}.png"; img.save(p)
            ov.append(dict(png=p, x=f"({W}-{img.width})/2", y=int(chin_out * H + px(30)), t0=a - sh["t0"], t1=b - sh["t0"]))
        return ov
    chunks = caption_chunks(sh["words"])
    for j, ch in enumerate(chunks):
        segs = [(w[0].upper().replace("CVS", "CVs") + (" " if q < len(ch) - 1 else ""), COLOR.get(norm(w[0]), WHITE)) for q, w in enumerate(ch)]
        img = text_img(segs, 70); p = WORK / f"cap_{k}_{j}.png"; img.save(p)
        t0 = 0 if j == 0 else max(0, ch[0][1] - sh["t0"] - 0.03)
        t1 = d if j == len(chunks) - 1 else max(t0 + 0.1, chunks[j + 1][0][1] - sh["t0"] - 0.03)
        ov.append(dict(png=p, x=f"({W}-{img.width})/2", y=cy - img.height // 2, t0=t0, t1=t1))
    return ov


# ---------------- rendering ---------------------------------------------------------------------
def render_shot(k, sh, heads, cards):
    out = WORK / f"shot_{k:02d}{'_p' if PREVIEW else ''}.mp4"
    if not PREVIEW and out.exists():                         # resume: reuse finished 4K shots
        return out
    d = round((sh["t1"] - sh["t0"]) * FPS) / FPS
    _, _, yoff = face_geo(sh["clip"], sh["z"])
    fz = FREEZE.get(sh["clip"])
    src_len = max(1 / FPS, fz - sh["a"]) if fz and sh["a"] + d > fz else d
    inputs = ["-ss", f"{sh['a']:.3f}", "-t", f"{src_len:.3f}", "-i", SRC / f"{sh['clip']}.mp4"]
    f = [f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,scale={int(W * sh['z'])}:-2:flags=lanczos,crop={W}:{H}:x='(iw-{W})/2':y='{yoff * H:.1f}',"
         f"eq=contrast=1.05:saturation=1.1,unsharp=5:5:0.4,setsar=1[v0]"]
    last, n = "v0", 1
    for o in overlays(k, sh, heads, cards):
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
    cards, heads = build_cards(clips), build_headlines(clips)
    shots = make_shots(clips, cards)
    print(f"{len(shots)} shots, {total:.2f}s", flush=True)
    files = []
    for k, sh in enumerate(shots):
        print(k, f"clip{sh['clip']}", f"{sh['t0']:.2f}-{sh['t1']:.2f}", f"z{sh['z']}", " ".join(w[0] for w in sh["words"]), flush=True)
        files.append(render_shot(k, sh, heads, cards))
    audio = build_audio(clips)
    lst = WORK / "concat.txt"; lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in files))
    final = WORK / "ai_terms_preview.mp4" if PREVIEW else OUT / "ai_terms_reel_4k.mp4"
    OUT.mkdir(parents=True, exist_ok=True)
    run(["-f", "concat", "-safe", 0, "-i", lst, "-i", audio, "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", final])
    print("done", final)


if __name__ == "__main__":
    main()
