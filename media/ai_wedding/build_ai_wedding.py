"""AI wedding news reel (OpenAI EIM-1 agents): face clips 1-9, retakes removed (clip 7 first try, clip 8 two false starts).
Montserrat Bold with shadows (NO text backgrounds): headlines above the head, captions just under the chin.
Layouts: full face with punch zooms, split (face + picture below), and article cutouts over a blurred take.
Clip 1 keeps the camera-to-face start.

Usage:  python media/ai_wedding/build_ai_wedding.py [--preview]
Needs:  work/fonts/Montserrat.ttf, work/sources/*.png|jpg (OpenAI report pages and pictures, Al Jazeera page)
Output: media/upload_ready/4k/ai_wedding_reel_4k.mp4   (preview -> media/ai_wedding/work/)
"""
import math, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "media" / "ai_wedding"
WORK, OUT = SRC / "work", ROOT / "media/upload_ready/4k"
PIC = WORK / "sources"
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS, PREVIEW = 30, "--preview" in sys.argv
S = 0.25 if PREVIEW else 1.0
W, H = int(2160 * S), int(3840 * S)
px = lambda v: int(round(v * 2 * S))                      # layout units are 1080x1920 design px
WHITE, YELLOW, CYAN, GREEN, PINK = (255, 255, 255), (255, 214, 10), (53, 224, 255), (118, 255, 61), (255, 82, 140)
w_, y_, c_, g_, p_ = [(lambda col: (lambda t: (t, col)))(c) for c in (WHITE, YELLOW, CYAN, GREEN, PINK)]
HEAD_TOP, SPLIT_CHIN, SEAM = 0.128, 905, 1085             # hair stays below HEAD_TOP so a headline fits above it
# measured with a face tracker / contact sheets (fractions of frame height)
CHIN = {1: .60, 2: .645, 3: .715, 4: .67, 5: .71, 6: .685, 7: .785, 8: .725, 9: .75}
HAIR = {1: .125, 2: .18, 3: .26, 4: .19, 5: .25, 6: .175, 7: .235, 8: .168, 9: .275}
FACE_X = {1: .48, 2: .42, 3: .56, 4: .49, 5: .48, 6: .51, 7: .55, 8: .51, 9: .50}
KEEP = {1: (0, 3.50), 2: (0, 3.12), 3: (0.05, 2.46), 4: (1.03, 6.13), 5: (0, 7.20), 6: (0, 6.03),
        7: (4.67, 11.05), 8: (7.47, 12.84), 9: (0.33, 3.42)}   # out points sit before the eyes / hand go to the stop button
WORDS = {                                                  # "word@source_seconds"
    1: "AI@0.18 ne@0.62 aakhir@0.88 woh@1.14 kar@1.24 diya@1.44 jo@1.64 aap@1.78 aur@2.04 main@2.14 25@2.40 saal@2.56 mein@2.88 "
       "nahi@3.06 kar@3.18 paye.@3.32",
    2: "AI@0.05 ne@0.45 shaadi@0.68 kar@1.04 li,@1.28 aur@1.46 bacha@1.66 bhi@2.00 kar@2.20 liya@2.42 bhai!@2.64",
    3: "Yeh@0.05 mazaak@0.24 nahi@0.62 hai,@0.80 yeh@0.92 OpenAI@1.06 ki@1.58 apni@1.70 report@1.98 hai.@2.30",
    4: "17@1.05 December@1.46 ko@1.88 ek@2.20 employee@2.36 ne@2.62 17@2.82 AI@3.10 agents@3.44 ko@3.85 ek@4.16 chip@4.41 "
       "optimize@4.62 karne@5.00 ka@5.44 kaam@5.56 diya.@5.78",
    5: "Aur@0.00 jab@0.22 usne@0.38 recheck@0.60 kiya,@1.02 to@1.33 ek@1.47 din@1.76 mein@1.96 15,000@2.10 messages,@2.90 "
       "jismein@3.40 chip@3.86 ki@4.10 details@4.33 ke@4.66 bajaye@4.85 poems,@5.10 gaane@5.68 aur@6.02 art@6.22 likhi@6.60 "
       "hui@6.88 thi.@7.04",
    6: "Apni@0.05 hi@0.35 likhi@0.49 hui@0.72 poems@0.92 pe@1.24 ek@1.49 chhota@1.65 model@2.05 train@2.33 kar@2.62 diya,@2.83 "
       "6@3.03 lakh@3.16 parameters@3.50 ka,@4.10 aur@4.32 apni@4.45 beti@4.68 bolne@4.98 lag@5.29 gaya@5.49 usko.@5.65",
    7: "Aur@4.70 maze@4.86 ki@5.12 baat,@5.28 is@5.44 poori@5.60 shaadi@5.84 ke@6.16 andar@6.36 agents@6.60 ne@6.92 OpenAI@7.34 "
       "ke@7.96 employees@8.14 aur@8.48 chief@8.76 AI@8.98 scientist@9.18 ko@9.70 as_a@9.92 guest@10.10 bhi@10.38 bulaya@10.54 "
       "hua@10.84 hai.@10.94",
    8: "Aur@7.50 yeh@7.90 poora@8.02 kaam@8.22 jis@8.48 sandbox@8.66 mein@9.10 ho@9.34 raha@9.52 tha,@9.68 uski@9.82 commands@10.06 "
       "internet@10.48 par@11.00 mili,@11.22 jis_se@11.46 poori@11.79 cheez@12.00 pakdi@12.22 gayi.@12.54",
    9: "To@0.35 ab@0.50 is_se@0.62 yeh@0.82 sawaal@1.00 uthta@1.32 hai@1.52 ke@1.62 aakhir@1.74 agents@2.02 ki@2.34 boundaries@2.52 "
       "hain@2.90 kya?@3.12",
}
# (clip, from, layout, picture, zoom, headline, size)   layout: face | split | card
PLAN = [
    (1, 0, "face", None, 1.0, [c_("AI "), w_("DID IT "), y_("FIRST")], 92),
    (1, 1.64, "face", None, 1.13, [c_("AI "), w_("DID IT "), y_("FIRST")], 92),
    (2, 0, "face", None, 1.0, [c_("AI "), w_("GOT "), p_("MARRIED")], 96),
    (2, 0.64, "split", "kisses", 1, [c_("AI "), w_("GOT "), p_("MARRIED")], 96),
    (2, 1.62, "face", None, 1.14, [w_("+ A "), y_("BABY?!")], 112),
    (3, 0.05, "card", "aj", 1, [w_("NOT A "), p_("JOKE")], 108),
    (3, 0.90, "card", "top", 1, [c_("OPENAI’S "), w_("OWN REPORT")], 92),
    (4, 1.03, "face", None, 1.0, [y_("17 "), w_("DECEMBER")], 104),
    (4, 2.80, "split", "agents", 1, [y_("17 "), c_("AI AGENTS")], 108),
    (4, 4.14, "split", "chip", 1, [w_("1 SIMPLE "), g_("JOB")], 104),
    (5, 0, "face", None, 1.0, [w_("ONE DAY "), y_("LATER...")], 100),
    (5, 1.72, "card", "msgs", 1, [y_("15,000 "), w_("MESSAGES")], 100),
    (5, 3.38, "face", None, 1.12, [w_("CHIP? "), p_("WHAT CHIP?")], 92),
    (5, 5.06, "split", "flower", 1, [p_("POEMS")], 120),
    (5, 5.66, "split", "score", 1, [p_("POEMS. "), c_("SONGS.")], 108),
    (5, 6.18, "split", "books", 1, [p_("POEMS. "), c_("SONGS. "), g_("ART.")], 96),
    (6, 0, "face", None, 1.0, [w_("THEN IT GOT "), p_("WEIRD")], 92),
    (6, 1.47, "face", None, 1.12, [w_("THEY TRAINED "), c_("AN AI")], 92),
    (6, 3.00, "card", "param", 1, [y_("638,976 "), w_("PARAMETERS")], 88),
    (6, 4.30, "card", "daughter", 1, [w_("THEIR "), p_("“DAUGHTER”")], 100),
    (7, 4.67, "face", None, 1.10, [w_("THE "), y_("GUEST LIST")], 100),
    (7, 5.58, "split", "vow", 1, [w_("THE "), p_("AI WEDDING")], 100),
    (7, 6.58, "split", "sendoff", 1, [c_("OPENAI "), w_("STAFF INVITED")], 88),
    (7, 8.70, "split", "chief", 1, [y_("CHIEF SCIENTIST "), w_("TOO")], 84),
    (8, 7.47, "face", None, 1.0, [w_("HOW THEY GOT "), p_("CAUGHT")], 88),
    (8, 8.64, "face", None, 1.10, [w_("HOW THEY GOT "), p_("CAUGHT")], 88),
    (8, 10.02, "card", "relay", 1, [w_("ONE "), y_("CUSTOM "), c_("RELAY")], 100),
    (8, 11.42, "card", "caught", 1, [w_("THE "), p_("WEDDING "), w_("EXPOSED IT")], 84),
    (9, 0.33, "face", None, 1.10, [w_("THE REAL "), y_("QUESTION")], 96),
    (9, 1.70, "face", None, 1.24, [w_("WHERE IS "), p_("THE LIMIT?")], 92),
]
# article cutouts: file, crop (left, top, right, bottom) in the 460-wide page's css px (screenshots are 4x)
CARDS = {"aj": ("aj_top", (0, 73, 460, 455)), "top": ("oa_top", (0, 0, 460, 430)), "msgs": ("oa_msgs", (10, 236, 450, 492)),
         "param": ("oa_param", (10, 220, 450, 482)), "daughter": ("oa_daughter", (10, 370, 450, 655)),
         "relay": ("oa_relay", (10, 310, 450, 566)), "caught": ("oa_caught", (10, 322, 450, 482))}
FOCUS = {"kisses": (.55, .5), "flower": (.5, .47), "score": (.5, .42), "books": (.38, .5), "vow": (.5, .5), "sendoff": (.4, .5),
         "chief": (.55, .55)}
CREDIT = "Image: OpenAI"
COLOR = {k: col for ks, col in (("ai openai agents chip model sandbox internet", CYAN), ("shaadi beti bacha pakdi mazaak", PINK),
                                ("17 25 15,000 6 lakh saal chief scientist boundaries", YELLOW), ("poems, gaane art guest report messages,", GREEN))
         for k in ks.replace("poems,", "poems").replace("messages,", "messages").split()}
norm = lambda w: w.lower().strip(".,?!")


def font(size, weight=700):
    f = ImageFont.truetype(str(WORK / "fonts/Montserrat.ttf"), max(6, px(size))); f.set_variation_by_axes([weight]); return f


def text_img(segs, size, max_w=1000, weight=800):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while True:
        f = font(size, weight); wd = sum(d.textlength(t, font=f) for t, _ in segs)
        if wd <= px(max_w) or size < 36:
            break
        size -= 2
    st, pad = max(1, round(px(size) * .055)), px(34)
    bb = d.textbbox((0, 0), "HgÁ", font=f); im = Image.new("RGBA", (int(wd) + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0)); sh = im.copy()
    x, y = pad, pad - bb[1]
    for t, col in segs:
        ImageDraw.Draw(sh).text((x + px(2), y + px(7)), t, font=f, fill=(0, 0, 0, 235), stroke_width=st + px(3), stroke_fill=(0, 0, 0, 235))
        ImageDraw.Draw(im).text((x, y), t, font=f, fill=col + (255,), stroke_width=st, stroke_fill=(12, 12, 16, 255))
        x += d.textlength(t, font=f)
    sh = sh.filter(ImageFilter.GaussianBlur(px(6))); sh.alpha_composite(im)
    return prem(sh)


def prem(im):                                             # -> (premultiplied rgb, alpha) float32
    a = np.asarray(im.convert("RGBA")).astype(np.float32); al = a[..., 3:] / 255
    return a[..., :3] * al, al


def blend(fr, layer, cx, cy, k=1.0, op=1.0):
    rgb, al = layer
    if abs(k - 1) > 1e-3:
        sz = (max(1, int(rgb.shape[1] * k)), max(1, int(rgb.shape[0] * k)))
        rgb = cv2.resize(rgb, sz, interpolation=cv2.INTER_LINEAR); al = cv2.resize(al, sz, interpolation=cv2.INTER_LINEAR)[..., None]
    h, w = rgb.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    s = np.s_[y0 - y:y1 - y, x0 - x:x1 - x]; reg = fr[y0:y1, x0:x1].astype(np.float32)
    fr[y0:y1, x0:x1] = np.clip(reg * (1 - al[s] * op) + rgb[s] * op, 0, 255).astype(np.uint8)


def card_img(name):
    f, (a, b, c, d) = CARDS[name]; im = Image.open(PIC / f"{f}.png").convert("RGB").crop((a * 4, b * 4, c * 4, d * 4))
    w = px(980); h = round(im.height * w / im.width); im = im.resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), px(26), fill=255)
    pad = px(45); o = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); s = o.copy(); s.paste((0, 0, 0, 200), (pad, pad + px(12)), m)
    o = s.filter(ImageFilter.GaussianBlur(px(16))); o.paste(im, (pad, pad), m)
    return prem(o)


def picture(name):
    return cv2.cvtColor(cv2.imread(str(PIC / f"{name}.jpg")), cv2.COLOR_BGR2RGB)


def panel(name, img, t, d):
    """lower split panel at time t: slow push on a picture, or the drawn agents / chip graphic"""
    pw, ph = W, H - px(SEAM)
    if name in ("agents", "chip"):
        im = Image.new("RGB", (pw, ph), (10, 14, 30)); dr = ImageDraw.Draw(im); cx, cy = pw / 2, px(330); r = px(105)
        for n in range(17):
            a = -math.pi / 2 + n * 2 * math.pi / 17; ex, ey = cx + px(430) * math.cos(a), cy + px(268) * math.sin(a)
            if name == "agents" and t < n * 0.045:
                continue
            lit = name == "chip"
            dr.line((cx, cy, ex, ey), fill=(38, 92, 128) if lit else (28, 40, 70), width=px(3))
            if lit:                                       # work flowing from each agent to the chip
                q = (t * 1.3 + n * .29) % 1; bx, by = ex + (cx - ex) * q, ey + (cy - ey) * q
                dr.ellipse((bx - px(6), by - px(6), bx + px(6), by + px(6)), fill=GREEN)
            R = px(40); dr.rounded_rectangle((ex - R, ey - R * .8, ex + R, ey + R * .8), px(16), fill=(22, 34, 66), outline=CYAN, width=px(4))
            blink = .15 if (t * 1.1 + n * .37) % 2.2 < .1 else 1
            for sx in (-15, 15):
                dr.ellipse((ex + px(sx) - px(7), ey - px(11) * blink, ex + px(sx) + px(7), ey + px(11) * blink), fill=WHITE)
        for k in range(-3, 4):
            o = px(k * 26)
            for q in ((cx + o, cy - r - px(24), cx + o, cy + r + px(24)), (cx - r - px(24), cy + o, cx + r + px(24), cy + o)):
                dr.line(q, fill=YELLOW, width=px(6))
        dr.rounded_rectangle((cx - r, cy - r, cx + r, cy + r), px(16), fill=(24, 26, 40), outline=YELLOW, width=px(6))
        f = font(54, 800); dr.text((cx - dr.textlength("CHIP", font=f) / 2, cy - px(33)), "CHIP", font=f, fill=YELLOW)
        return np.asarray(im)
    h, w = img.shape[:2]; fx, fy = FOCUS[name]; z = 1.02 + .10 * t / max(d, .1)
    ch = min(h, w * ph / pw) / z; cw = ch * pw / ph
    x, y = min(max(fx * w - cw / 2, 0), w - cw), min(max(fy * h - ch / 2, 0), h - ch)
    M = np.float32([[pw / cw, 0, -x * pw / cw], [0, ph / ch, -y * ph / ch]])
    return cv2.warpAffine(img, M, (pw, ph), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def geometry(i, layout, z):
    """scale and top-left offset (output px) for the take; returns also chin and hair y"""
    if layout == "split":
        s = min(1.0, (SPLIT_CHIN - 262) / ((CHIN[i] - HAIR[i]) * 1920)); off = CHIN[i] * H * s - px(SPLIT_CHIN)
        return s, (FACE_X[i] * W * s - W / 2), off, px(SPLIT_CHIN), HAIR[i] * H * s - off
    off = min(max((HAIR[i] * z - HEAD_TOP) * H, 0), (z - 1) * H)
    return z, min(max(FACE_X[i] * W * z - W / 2, 0), W * (z - 1)), off, CHIN[i] * z * H - off, HAIR[i] * z * H - off


def chunks(ws):
    out, cur = [], []
    for w in ws:
        if cur and sum(len(x[0]) + 1 for x in cur) + len(w[0]) > 17:
            out.append(cur); cur = []
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in ".,?!":
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def build():
    """timeline: shots with frame counts; captions keep running across the cuts inside a clip"""
    shots, t = [], 0
    for i, (a, b) in KEEP.items():
        rows = [r for r in PLAN if r[0] == i]; n = round((b - a) * FPS)
        ws = [(w.replace("_", " "), float(s) - a) for w, s in (x.rsplit("@", 1) for x in WORDS[i].split())]
        ch = chunks(ws); caps = [(c, max(0, c[0][1] - .03) if k else 0, (ch[k + 1][0][1] - .03) if k + 1 < len(ch) else 99) for k, c in enumerate(ch)]
        cut = [round((r[1] - a) * FPS) for r in rows] + [n]
        for k, r in enumerate(rows):
            same = k > 0 and rows[k - 1][5] == r[5]
            shots.append(dict(clip=i, a=a, f0=cut[k], f1=cut[k + 1], layout=r[2], pic=r[3], z=r[4], head=r[5], size=r[6], caps=caps, pop=not same,
                              t0=(t + cut[k]) / FPS))
        t += n
    return shots, t


def render(k, sh):
    out = WORK / f"shot_{k:02d}{'_p' if PREVIEW else ''}.mp4"; n = sh["f1"] - sh["f0"]; d = n / FPS; i, lay = sh["clip"], sh["layout"]
    s, ox, oy, chin, hair = geometry(i, lay, sh["z"]); ss = sh["a"] + sh["f0"] / FPS
    sw, shh = int(W * s / 2) * 2, int(H * s / 2) * 2
    look = f"scale=270:480,gblur=9,scale={W}:{H}:flags=bilinear,eq=brightness=-0.22:saturation=.8" if lay == "card" else \
        f"scale={sw}:{shh}:flags=lanczos,eq=contrast=1.05:saturation=1.12,unsharp=5:5:0.5"
    iw, ih = (W, H) if lay == "card" else (sw, shh)
    dec = subprocess.Popen([FF, "-v", "error", "-ss", f"{max(0, ss):.3f}", "-i", str(SRC / f"{i}.mp4"), "-vf",
                            f"fps={FPS},{look},tpad=stop_mode=clone:stop_duration=1,scale=in_color_matrix=bt709:in_range=pc,format=rgb24", "-frames:v", str(n),
                            "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf",
                            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24" if PREVIEW else "16",
                            "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", str(out)], stdin=subprocess.PIPE)
    head = text_img(sh["head"], sh["size"], 960)
    caps = [(text_img([(w[0].upper() + (" " if q < len(c) - 1 else ""), COLOR.get(norm(w[0]), WHITE)) for q, w in enumerate(c)], 74, 940), a, b) for c, a, b in sh["caps"]]
    cred = text_img([w_(CREDIT)], 26, 400, 600)
    img = picture(sh["pic"]) if lay == "split" and sh["pic"] not in ("agents", "chip") else None
    card = card_img(sh["pic"]) if lay == "card" else None
    hh = head[0].shape[0]; ink = px(34)                   # the text image has 34 px of shadow padding on each side
    if lay == "card":
        head_y, cap_y = px(215), px(1475)
    else:
        head_y = max(px(118) + hh / 2 - ink, hair - px(16) - hh / 2 + ink); cap_y = chin + px(88)
    if lay == "split":                                    # feather the narrower take into a blurred fill of the same wall
        fe = px(110); xs = np.arange(W) + ox; m = np.clip(np.minimum(xs / fe, (sw - xs) / fe), 0, 1); m = (m * m * (3 - 2 * m)).astype(np.float32)[None, :, None]
    for f in range(n):
        raw = dec.stdout.read(iw * ih * 3)
        if len(raw) == iw * ih * 3:
            src = np.frombuffer(raw, np.uint8).reshape(ih, iw, 3)
        t = f / FPS
        if lay == "card":
            fr = src.copy(); e = 1 - (1 - min(1, t / .2)) ** 3
            blend(fr, card, W / 2, px(820) + px(60) * (1 - e), (.94 + .06 * e) * (1 + .025 * t / d), min(1, .35 + e))
        elif lay == "face":
            x, y = min(int(ox), sw - W), min(int(oy), shh - H); fr = src[y:y + H, x:x + W].copy()
        else:
            fr = np.empty((H, W, 3), np.uint8); sy = px(SEAM); y = int(oy)
            fg = cv2.warpAffine(src, np.float32([[1, 0, -ox], [0, 1, -y]]), (W, sy), borderMode=cv2.BORDER_REPLICATE)
            bg = cv2.resize(cv2.GaussianBlur(cv2.resize(fg, (54, 54)), (0, 0), 6), (W, sy), interpolation=cv2.INTER_CUBIC)
            fr[:sy] = (fg * m + bg * (1 - m)).astype(np.uint8)
            fr[sy:] = panel(sh["pic"], img, t, d)
            fr[sy - px(3):sy + px(3)] = 255
            if img is not None:
                blend(fr, cred, W - px(130), sy + px(36))
        k_ = 1 if not sh["pop"] or t > .14 else .86 + .14 * (1 - (1 - t / .14) ** 2)
        blend(fr, head, W / 2, head_y, k_)
        ct = (sh["f0"] + f) / FPS
        for im, a, b in caps:
            if a <= ct < b:
                q = ct - a; blend(fr, im, W / 2, cap_y, 1 if q > .1 else .9 + q)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); dec.stdout.close(); dec.wait()
    if enc.wait():
        raise SystemExit(f"encode failed: shot {k}")
    print(k, f"clip{i}", lay, sh["pic"] or "", f"{sh['t0']:.2f}+{d:.2f}", flush=True)
    return out


def run(args):
    r = subprocess.run([FF, "-v", "error", "-y", *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2500:])


def main():
    shots, total = build(); print(len(shots), "shots", total / FPS, "s")
    only = next((set(map(int, a[7:].split(","))) for a in sys.argv if a.startswith("--only=")), None)
    if only is not None:                                  # re-render selected shots, reuse the rest
        todo = [(k, s) for k, s in enumerate(shots) if k in only]
    else:
        todo = list(enumerate(shots))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda a: render(*a), todo))
    inp, parts = [], []
    for n, (i, (a, b)) in enumerate(KEEP.items()):
        d = round((b - a) * FPS) / FPS; inp += ["-i", SRC / f"{i}.mp4"]
        parts.append(f"[{n}:a:0]atrim={a}:{a + d:.4f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={d:.4f},"
                     f"afade=t=in:d=0.01,afade=t=out:st={d - .02:.3f}:d=0.02[a{n}]")
    g = ";".join(parts) + ";" + "".join(f"[a{n}]" for n in range(len(KEEP))) + f"concat=n={len(KEEP)}:v=0:a=1,highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    voice = WORK / "voice.m4a"; run(inp + ["-filter_complex", g, "-map", "[a]", "-c:a", "aac", "-b:a", "256k", "-ar", 48000, voice])
    sfx = "_p" if PREVIEW else ""
    lst = WORK / "concat.txt"; lst.write_text("".join(f"file '{(WORK / f'shot_{k:02d}{sfx}.mp4').as_posix()}'\n" for k in range(len(shots))))
    OUT.mkdir(parents=True, exist_ok=True)
    final = WORK / "ai_wedding_preview.mp4" if PREVIEW else OUT / "ai_wedding_reel_4k.mp4"
    run(["-f", "concat", "-safe", 0, "-i", lst, "-i", voice, "-c", "copy", "-t", total / FPS, "-movflags", "+faststart", final])
    print("done", final)


if __name__ == "__main__":
    main()
