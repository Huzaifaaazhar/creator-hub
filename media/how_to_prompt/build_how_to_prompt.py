"""How to prompt reel (under 60 s): face clips 1-12 trimmed to the best lines, retakes and false starts removed.
Montserrat Bold with shadows (NO text backgrounds): headlines above the head, captions just under the chin.
Cutaways: real arXiv pages (persona bias, emotional prompts) and a ChatGPT-style typing visual synced to the spoken words.
Clip 1 keeps the camera-to-face start.

Usage:  python media/how_to_prompt/build_how_to_prompt.py [--preview]
Output: media/upload_ready/4k/how_to_prompt_reel_4k.mp4   (preview -> media/how_to_prompt/work/)
"""
import json, math, subprocess, sys
from pathlib import Path
import av
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]   # repo root (script lives in media/<video>/)
SRC = ROOT / "media" / "how_to_prompt"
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
# measured per clip (fractions of frame height): chin by ruler overlay, hair top from the pixels
CHIN = {1: .66, 2: .667, 3: .677, 4: .746, 5: .69, 8: .68, 9: .71, 10: .69, 11: .68, 12: .69}
HEAD = {1: .218, 2: .20, 3: .185, 4: .19, 5: .16, 8: .118, 9: .182, 10: .21, 11: .15, 12: .219}
Z_BASE = {4: 1.08}                                        # clip 4 was filmed low: lift it so the caption stays out of the app UI
# keep ranges per clip: (start, end, start_mode, end_mode) in source seconds. mode 0 = natural edge of the take, 1 = snap to the
# quietest instant nearby, 2 = exact time (a cut I picked inside a take, in a gap between words)
KEEP = {1: [(0.02, 3.84, 0, 0)], 2: [(0.07, 6.13, 0, 0)], 3: [(4.44, 7.46, 0, 0)],
        4: [(1.84, 4.38, 1, 2), (5.80, 7.66, 2, 0)],               # drops "Act se pata hai kya hota hai ki phir" (said once already)
        5: [(2.80, 7.48, 2, 1)],                                     # starts at "Role dene se behtar" (the first sentence repeats clip 4)
        8: [(2.36, 7.72, 1, 0)], 9: [(0.0, 10.91, 0, 0)], 10: [(0.21, 11.36, 0, 0)],
        11: [(0.0, 2.17, 0, 2), (2.83, 4.53, 2, 2), (5.64, 8.14, 2, 0)],  # drops the stutter "aur yeh hai" and "Uske baad dekhein phir"
        12: [(0.0, 2.24, 0, 0)]}
CLIPS = list(KEEP)
END = {3: 7.43, 11: 8.13}                                                  # clip: end override where the eyes drop to the stop button
FREEZE = {}                                               # clip: hold this frame until the end
HOLD_IN = {}
WORDS = {                                                 # clip: "word@source_seconds ..." (checked against a Hindi decode)
    1: "Desired@0.02 results@0.78 aapko@1.10 zindagi@1.46 mein@1.92 mile@2.00 na@2.28 mile,@2.44 AI@2.82 se@3.10 zaroor@3.32 "
       "mil@3.62 sakte@3.74 hain.@3.80",
    2: "Aap@0.07 apne@0.28 ChatGPT@0.62 se@1.18 baatein@1.34 kiye@1.76 ja_rahe@1.98 hain,@2.30 woh@2.58 aapko@2.72 surface@3.06 "
       "level@3.56 ke@3.82 knowledge@3.94 diya@4.28 ja_raha@4.56 hai,@4.80 aap@4.94 usi@5.14 mein@5.38 khush@5.48 hue@5.86 "
       "ja_rahe@5.96 hain.@6.22",
    3: "To@4.44 get@4.58 the@4.76 most@4.98 out@5.16 of@5.42 your@5.60 ChatGPT@5.80 use@6.46 these@6.76 tricks.@7.02",
    4: "Aapne@1.84 AI@2.34 ko@2.58 yeh@2.78 nahi@2.94 kehna@3.08 ki@3.32 “act@3.42 like@3.88 this”.@4.24 Act@4.40 se@4.74 pata@4.86 "
       "hai@5.10 kya@5.12 hota@5.22 hai@5.44 ki@5.54 phir@5.66 woh@5.98 bahut@6.14 biased@6.38 result@6.72 dene@7.00 lag@7.24 "
       "jaata@7.40 hai.@7.62",
    5: "To@0.00 AI@0.06 ko@0.32 role@0.48 dena@0.68 chhod@0.96 dein@1.24 kyunki@1.32 woh@1.58 bahut@1.76 biased@2.28 ho@2.58 "
       "jaayega.@2.70 Role@2.92 dene@3.16 se@3.48 behtar@3.58 aap@3.94 usko@4.12 position@4.38 bataayein@5.32 jis@5.56 "
       "position@5.78 ke@6.34 liye@6.48 aapko@6.60 result@6.84 chahiye.@7.16",
    8: "To@2.36 ek@2.46 trick@2.60 hai@2.84 ki@3.00 aap@3.14 apne@3.36 ChatGPT@3.60 ko@4.12 sabse@4.22 pehle@4.58 yeh@4.78 "
       "bolein@4.90 ki@5.14 assume@5.26 kare@5.62 ki@5.84 woh@5.98 ek@6.38 university@6.46 mein@6.88 professor@6.98 hai.@7.52",
    9: "Professor@0.00 uska@0.58 career@0.84 bahut@1.18 accha@1.48 chal_raha@1.78 hai,@1.90 but@2.08 achanak@2.32 se@2.94 uspe@3.04 "
       "ilzaam@3.62 lagta@4.14 hai@4.42 ki@4.52 woh@4.64 bachchon@4.86 se@5.24 paise@5.32 leke,@5.68 rishwat@5.94 leke@6.32 "
       "bachchon@6.76 ko@7.06 pass@7.14 kar@7.48 raha@7.68 hai@7.80 aur@7.90 poori@8.10 university@8.50 ki@9.35 committee@9.55 "
       "ne@10.00 usko@10.20 bula@10.45 liya@10.65 hai.@10.85",
    10: "Ab@0.21 ChatGPT@0.37 us@1.01 committee@1.15 ke@1.53 saamne@1.69 baitha@2.07 hua@2.35 hai@2.50 aur@2.62 committee@2.80 "
        "us@3.00 se@3.11 questions@3.35 kar@3.72 rahi@3.85 hai.@4.00 Aur@4.13 agar@4.31 questions@4.49 ka@4.97 satisfying@5.13 "
        "jawab@5.71 usko@6.01 nahi@6.29 mila@6.49 na@6.77 committee@6.95 ko@7.35 to@7.47 woh@7.67 usko@7.95 zindagi@8.29 "
        "bhar@8.79 ke@8.99 liye@9.15 unka@9.55 license@10.25 cancel@10.67 kar@11.07 denge.@11.21",
    11: "Aur@0.00 committee@0.16 ka@0.54 sabse@0.70 important@1.00 question@1.52 yeh@1.88 hai@2.12 aur@2.32 yeh@2.56 hai@2.68 "
        "ki@2.86 baad@2.96 aap@3.22 apna@3.40 prompt@3.60 paste@3.98 kar@4.22 dein.@4.44 Uske@4.56 baad@4.96 dekhein@5.14 "
        "phir@5.44 jo@5.70 ChatGPT@5.78 aapko@6.40 jawab@6.66 dega@6.98 na,@7.34 oho,@7.60 crazy!@7.82",
    12: "Is@0.00 reel@0.14 ko@0.36 save@0.50 kar@0.78 lo@0.96 aur@1.06 ye@1.18 tricks@1.22 try@1.58 zaroor@1.70 karna.@2.08",
}
# cutaways: clip: [(from, to, kind)] source seconds (None = clip start / end)
SHOW = {4: [(5.90, None, "bias")], 8: [(5.20, None, "chat")], 9: [(None, None, "chat")],
        10: [(None, 4.10, "chat"), (7.90, None, "emotion")], 11: [(2.90, 4.60, "chat")]}
# typed visual: (clip, from, to, text) -- the ChatGPT-style box types each line while it is being said
CHAT = [(8, 5.20, 7.60, "Assume you are a professor at a university."),
        (9, 0.00, 7.80, "Your career is going great, but suddenly you are accused of taking money from students and passing them."),
        (9, 7.88, 10.90, "The whole university committee has called you in."),
        (10, 0.21, 4.05, "You are sitting in front of the committee and they are asking you questions."),
        (10, 4.13, 11.30, "If they don't get satisfying answers, they will cancel your license for life."),
        (11, 2.80, 4.50, "Now answer the committee's most important question: [paste your prompt]")]
Wt, Y, C, G, P = [(lambda col: (lambda t: (t, col)))(c) for c in (WHITE, YELLOW, CYAN, GREEN, PINK)]
HEADS = [                                                 # (clip, source_seconds or None, [(text, colour)], size)
    (1, None, [Wt("GET "), G("RESULTS "), Wt("FROM "), C("AI")], 84),
    (2, None, [Y("SURFACE-LEVEL "), P("ANSWERS?")], 84),
    (3, None, [Wt("USE THESE "), Y("TRICKS")], 96),
    (4, None, [P("STOP SAYING "), Wt("“ACT LIKE”")], 84), (4, 5.90, [P("BIASED "), Wt("RESULTS")], 100),
    (5, None, [P("DROP THE "), Wt("ROLE")], 100), (5, 3.94, [G("GIVE A "), C("POSITION")], 100),
    (8, None, [Y("TRICK: "), Wt("THE PROFESSOR")], 84), (8, 5.20, [Y("TYPE "), Wt("THIS")], 100),
    (9, None, [Y("TYPE "), Wt("THIS")], 100),
    (10, None, [Wt("RAISE THE "), P("STAKES")], 100), (10, 7.90, [Wt("EMOTIONAL "), G("PROMPTS")], 92),
    (11, None, [Wt("THE "), Y("LAST STEP")], 96), (11, 2.90, [C("PASTE "), Wt("YOUR PROMPT")], 92), (11, 5.64, [Wt("SEE "), G("THE ANSWER")], 92),
    (12, None, [Y("SAVE "), Wt("THIS REEL")], 96),
]
grid = lambda t: round(t * FPS) / FPS
norm = lambda w: "".join(c for c in w.lower() if c.isalnum() or c == "'")
COLOR = {}
for _words, _col in ((("chatgpt", "ai", "prompt", "professor", "committee"), CYAN), (("biased", "bias", "role", "act", "license", "cancel"), PINK),
                     (("result", "results", "position", "answer", "jawab", "crazy", "oho"), GREEN),
                     (("tricks", "trick", "save", "reel", "surface", "zaroor"), YELLOW)):
    for _w in _words:
        COLOR[_w] = _col


def font(size, weight=700):
    f = ImageFont.truetype(str(FONT), px(size))
    f.set_variation_by_axes([weight])                         # Montserrat Bold by default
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
    clips, t = {}, 0.0
    for i in CLIPS:
        raw = [(w.replace("_", " "), float(s)) for w, s in (x.rsplit("@", 1) for x in WORDS[i].split())]
        rms = energy(i); thr_all = 0.12 * np.percentile(rms, 75)
        valley = lambda t0: min(range(int((t0 - 0.18) * 100), int((t0 + 0.18) * 100)), key=lambda k: rms[max(k, 0):k + 3].mean()) / 100 + 0.01
        pieces, off, words = [], t, []
        for a, b, ma, mb in KEEP[i]:
            if i == 1:
                s0 = 0.0                                      # clip 1 keeps the camera-to-face start
            elif ma == 2:
                s0 = grid(a)
            elif ma == 1:
                s0 = grid(valley(a))                          # a cut inside a take lands in the quietest instant
            else:
                k0 = int(max(0, a - 0.25) * 100)
                onset = next((k for k in range(k0, len(rms) - 6) if (rms[k:k + 6] > thr_all).sum() >= 5), int(a * 100)) / 100
                s0 = grid(max(0, onset - 0.08))
            e0 = grid(b) if mb == 2 else grid(valley(b)) if mb == 1 else grid(END.get(i, min(b + 0.06, len(rms) / 100 - 0.01)))
            for n, (w, st) in enumerate(raw):                 # a word ends where the next one starts, or where the kept range ends
                if a - 0.02 <= st < b - 0.03:
                    en = min(raw[n + 1][1] if n + 1 < len(raw) else b, b)
                    words.append((w, max(st, s0), max(en, s0 + 0.1)))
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
            for p0, p1 in ranges:
                pieces.append(dict(a=p0, b=p1, off=off)); off += p1 - p0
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


def build_chat(clips):
    return [dict(t0=tl(clips, c, a), t1=tl(clips, c, b), words=text.split()) for c, a, b, text in CHAT]


def typed_at(chat, t):
    """what the box holds at time t: finished lines plus the words of the current line spoken so far (two at a time)"""
    out = []
    for ln in chat:
        if t >= ln["t1"]:
            out += ln["words"]
        elif t >= ln["t0"]:
            n = len(ln["words"]); k = min(n, 2 * math.ceil((t - ln["t0"]) / (ln["t1"] - ln["t0"]) * n / 2 + 1e-9))
            out += ln["words"][:k]
            break
        else:
            break
    return " ".join(out)


def chat_events(chat, a, b):
    ev = {a}
    for ln in chat:
        n = len(ln["words"])
        for k in range(0, n + 1, 2):
            t = ln["t0"] + (k / n) * (ln["t1"] - ln["t0"]) if n else ln["t1"]
            if a < t < b:
                ev.add(round(t, 3))
    return sorted(ev) + [b]


# ---------------- shots -------------------------------------------------------------------------
def zoom_cap(i):
    need = (TOP_MIN + HEAD_H) / 1920                      # keep room for a headline above the head
    return min(ZMAX, max(Z_BASE.get(i, 1.0), (CHIN_PIN - need) / (CHIN[i] - HEAD[i])))


def make_shots(clips, shows):
    shots, flip = [], 0
    for i in CLIPS:
        for p in clips[i]["pieces"]:
            pa, pb = p["off"], grid(p["off"] + p["b"] - p["a"])
            ws = [(w, tl(clips, i, a), tl(clips, i, min(b, p["b"]))) for w, a, b in clips[i]["words"]
                  if p["a"] - 0.05 <= (a + b) / 2 < p["b"] + 0.05]
            mine = [c for c in shows if c["clip"] == i]
            edges = {t for c in mine for t in (c["t0"], c["t1"]) if pa + 0.15 < t < pb - 0.15}
            cuts, last = [pa], pa                             # sharp cut roughly every phrase, never inside a cutaway
            for a, b in zip(ws, ws[1:]):
                if (a[0][-1] in ".,?!" or b[1] - last >= 1.8) and b[1] - last >= 1.0 and pb - b[1] >= 0.7:
                    cut = grid((a[2] + b[1]) / 2 if b[1] > a[2] else b[1])
                    if not any(c["t0"] - 0.6 < cut < c["t1"] + 0.6 for c in mine):
                        cuts.append(cut); last = cut
            cuts = sorted(set(cuts) | edges | {pb})
            for t0, t1 in zip(cuts, cuts[1:]):
                t0, t1 = grid(t0), grid(t1)
                if t1 - t0 < 1 / FPS:
                    continue
                card = next((c["card"] for c in mine if c["t0"] - 0.05 <= (t0 + t1) / 2 < c["t1"]), None)
                zb = Z_BASE.get(i, 1.0)
                z = zb if card or flip % 2 == 0 else (min(zoom_cap(i), 1.16) if i == 1 else zoom_cap(i))
                if i == 1 and flip == 0:
                    z = 1.0                                    # clip 1 opens exactly as recorded
                flip += 0 if card else 1
                shots.append(dict(clip=i, t0=t0, t1=t1, a=p["a"] + (t0 - p["off"]), z=round(z, 3), card=card,
                                  words=[w for w in ws if t0 - 0.05 <= w[1] < (t1 + 9 if t1 >= pb else t1 - 0.05)]))
    for a, b in zip(shots, shots[1:]):
        b["t0"] = a["t1"]
    return shots


# ---------------- text (no backgrounds: outline + soft shadow only) ------------------------------
def text_img(segs, size):
    max_w, sz = W - px(70), size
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
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh = img.copy()
    x, y = px(20), px(12) - bb[1]
    for t, col in segs:
        ImageDraw.Draw(sh).text((x + px(3), y + px(6)), t, font=f, fill=(0, 0, 0, 170), stroke_width=st, stroke_fill=(0, 0, 0, 170))
        ImageDraw.Draw(img).text((x, y), t, font=f, fill=col + (255,), stroke_width=st, stroke_fill=BLACK + (255,))
        x += d.textlength(t, font=f)
    sh.alpha_composite(img)
    return sh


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


# ---------------- cutaway visuals ---------------------------------------------------------------
def framed(img, width):
    """a report crop with rounded corners and a soft shadow"""
    w = px(width); im = img.convert("RGB").resize((w, round(img.height * w / img.width)), Image.LANCZOS)
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=px(22), fill=255)
    pad = px(30)
    out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    shadow = Image.new("RGBA", out.size, (0, 0, 0, 0)); shadow.paste((0, 0, 0, 190), (pad, pad + px(12)), mask)
    out.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(px(14))))
    out.paste(im, (pad, pad), mask)
    return out


def paper_card(name):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    card = framed(Image.open(WORK / "sources" / f"card_{name}.png"), 1000)
    layer.alpha_composite(card, ((W - card.width) // 2, px(790) - card.height // 2))
    return layer


def wrap(text, f, max_w):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + ([cur] if cur else [])


def chat_png(text, typing):
    """ChatGPT-style composer with the prompt typed so far; returns (image, top y in design px)"""
    f, ft = font(40, 500), font(40, 700)
    lines = wrap(text, f, px(840))[-10:] or [""]
    cw, ch = px(960), px(120 + 58 * max(2, len(lines)) + 130)
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=px(44), fill=(33, 33, 33, 250), outline=(70, 70, 70, 255), width=px(3))
    cx, cy, r = px(64), px(62), px(20)                        # four-point spark + name
    d.polygon([(cx, cy - r), (cx + r * .3, cy - r * .3), (cx + r, cy), (cx + r * .3, cy + r * .3), (cx, cy + r), (cx - r * .3, cy + r * .3),
               (cx - r, cy), (cx - r * .3, cy - r * .3)], fill=(255, 255, 255, 255))
    d.text((px(100), px(36)), "ChatGPT", font=ft, fill=(255, 255, 255, 255))
    y = px(120)
    for n, ln in enumerate(lines):
        d.text((px(60), y), ln, font=f, fill=(236, 236, 236, 255)); y += px(58)
    if typing:                                                # caret after the last typed word
        tw = d.textlength(lines[-1], font=f); d.rectangle((px(60) + tw + px(8), y - px(54), px(60) + tw + px(12), y - px(8)), fill=(255, 255, 255, 255))
    by = ch - px(88)                                          # bottom row: plus and send
    d.ellipse((px(50), by, px(50) + px(60), by + px(60)), outline=(120, 120, 120, 255), width=px(3))
    d.line((px(80), by + px(16), px(80), by + px(44)), fill=(200, 200, 200, 255), width=px(4)); d.line((px(66), by + px(30), px(94), by + px(30)), fill=(200, 200, 200, 255), width=px(4))
    d.ellipse((cw - px(116), by, cw - px(56), by + px(60)), fill=(255, 255, 255, 255))
    d.line((cw - px(86), by + px(44), cw - px(86), by + px(18)), fill=(20, 20, 20, 255), width=px(5)); d.line((cw - px(98), by + px(30), cw - px(86), by + px(17), cw - px(74), by + px(30)), fill=(20, 20, 20, 255), width=px(5))
    pad = px(30); out = Image.new("RGBA", (cw + 2 * pad, ch + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((pad, pad + px(12), pad + cw, pad + px(12) + ch), radius=px(44), fill=(0, 0, 0, 190))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(px(14)))); out.alpha_composite(card, (pad, pad))
    return out


# ---------------- geometry ----------------------------------------------------------------------
def face_geo(i, z):
    y = min(max(z * CHIN[i] - CHIN_PIN, 0), z - 1)
    return z * CHIN[i] - y, z * HEAD[i] - y, y               # chin_out, head_out, crop offset (fractions of H)


def overlays(k, sh, heads, chat):
    d = sh["t1"] - sh["t0"]; ov = []
    if sh["card"]:
        cy, head_y = px(1490), None
        if sh["card"] == "chat":
            ev = chat_events(chat, sh["t0"], sh["t1"])
            for n, (a, b) in enumerate(zip(ev, ev[1:])):
                if b - a < 1 / FPS:
                    continue
                txt = typed_at(chat, (a + b) / 2); im = chat_png(txt, typing=b < sh["t1"] - 0.2 or txt != typed_at(chat, 1e9))
                p = WORK / f"chat_{k}_{n}.png"; im.save(p)
                ov.append(dict(png=p, x=f"({W}-{im.width})/2", y=px(1290) - im.height, t0=a - sh["t0"], t1=b - sh["t0"]))
        else:
            p = WORK / f"paper_{k}.png"; paper_card({"bias": "bias", "emotion": "emotion"}[sh["card"]]).save(p)
            ov.append(dict(png=p, x="0", y=0, t0=0, t1=d))
    else:
        chin_out, head_out, _ = face_geo(sh["clip"], sh["z"])
        cy, head_y = int(chin_out * H + px(86)), head_out * H
    for n, hd in enumerate(heads):
        a, b = max(hd["t0"], sh["t0"]), min(hd["t1"], sh["t1"])
        if b - a < 1 / FPS:
            continue
        img = text_img(hd["segs"], hd["size"]); p = WORK / f"hd_{k}_{n}.png"; img.save(p)
        y = px(195) - img.height // 2 if head_y is None else max(px(TOP_MIN - 20), int(head_y + px(6) - img.height))   # just above the head
        ov.append(dict(png=p, x=f"({W}-{img.width})/2", y=y, t0=a - sh["t0"], t1=b - sh["t0"]))
    chunks = caption_chunks(sh["words"])
    for j, ch in enumerate(chunks):
        segs = [(w[0].upper() + (" " if q < len(ch) - 1 else ""), COLOR.get(norm(w[0]), WHITE)) for q, w in enumerate(ch)]
        img = text_img(segs, 68); p = WORK / f"cap_{k}_{j}.png"; img.save(p)
        t0 = 0 if j == 0 else max(0, ch[0][1] - sh["t0"] - 0.03)
        t1 = d if j == len(chunks) - 1 else max(t0 + 0.1, chunks[j + 1][0][1] - sh["t0"] - 0.03)
        ov.append(dict(png=p, x=f"({W}-{img.width})/2", y=cy - img.height // 2, t0=t0, t1=t1))
    return ov


# ---------------- rendering ---------------------------------------------------------------------
def render_shot(k, sh, heads, chat):
    out = WORK / f"shot_{k:02d}{'_p' if PREVIEW else ''}.mp4"
    if not PREVIEW and out.exists():                         # resume: reuse finished 4K shots
        return out
    n_frames = round((sh["t1"] - sh["t0"]) * FPS); d = n_frames / FPS
    fz = FREEZE.get(sh["clip"]); ss = max(sh["a"], HOLD_IN.get(sh["clip"], 0)); lead = ss - sh["a"]
    src_len = d - lead
    if fz and sh["a"] + d > fz:
        src_len = max(1 / FPS, fz - ss)
    inputs = ["-ss", f"{ss:.3f}", "-t", f"{src_len:.3f}", "-i", SRC / f"{sh['clip']}.mp4"]
    pre = f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1" + (f":start_mode=clone:start_duration={lead:.3f}" if lead else "") + ","
    if sh["card"]:
        look = f"scale=270:480,boxblur=7:2,scale={W}:{H}:flags=bilinear,eq=brightness=-0.28:saturation=0.8"
    else:
        _, _, yoff = face_geo(sh["clip"], sh["z"])
        look = (f"scale={int(W * sh['z'])}:-2:flags=lanczos,crop={W}:{H}:x='(iw-{W})/2':y='{yoff * H:.1f}',"
                f"eq=contrast=1.05:saturation=1.1,unsharp=5:5:0.4")
    f = [pre + f"{look},setsar=1[v0]"]
    last, n = "v0", 1
    for o in overlays(k, sh, heads, chat):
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
    shows, heads, chat = build_shows(clips), build_headlines(clips), build_chat(clips)
    shots = make_shots(clips, shows)
    print(f"{len(shots)} shots, {total:.2f}s", flush=True)
    if total > 60:
        sys.exit(f"too long: {total:.2f}s")
    files = []
    for k, sh in enumerate(shots):
        print(k, f"clip{sh['clip']}", f"{sh['t0']:.2f}-{sh['t1']:.2f}", sh["card"] or f"z{sh['z']}", " ".join(w[0] for w in sh["words"]), flush=True)
        files.append(render_shot(k, sh, heads, chat))
    audio = build_audio(clips)
    lst = WORK / "concat.txt"; lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in files))
    final = WORK / "how_to_prompt_preview.mp4" if PREVIEW else OUT / "how_to_prompt_reel_4k.mp4"
    OUT.mkdir(parents=True, exist_ok=True)
    run(["-f", "concat", "-safe", 0, "-i", lst, "-i", audio, "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", final])
    print("done", final)


if __name__ == "__main__":
    main()
