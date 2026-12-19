# Normal in Malaysia renderer (free: PIL + Noto Color Emoji + Kokoro TTS).
# Usage: python3 nim.py ep.json out.mp4      (run inside tools/normalmy, needs kokoro-v1.0.onnx + voices-v1.0.bin there)
#        python3 nim.py ep.json --test       (voice + 6 test frames t_*.png, no video)
# ep.json:
# {"n": 2, "voice": "af_bella",
#  "scenes": [ {"emoji": ["🍌","🍃"], "bg": ["#ffcf5c","#ff7a3d"], "cap": "In Malaysia, we eat *rice*", "say": null}, ... ],
#  "question": ["IS THIS NORMAL", "IN YOUR COUNTRY?"], "outro_say": "Is this normal in your country? Comment below, and follow for more."}
# - 4-7 scenes. scene 0 is the cover (first frame): make its emoji + caption the hook.
# - cap: max ~32 chars, *stars* mark yellow words. say: spoken override (phonetic Malay), or null to read cap.
# - emoji: 1-3 single-codepoint emoji (no flags, no ZWJ sequences, avoid U+FE0F ones).
import json, sys, os, math, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
def F(name, size):
    for p in (os.path.join(HERE, name), "/usr/share/fonts/truetype/google-fonts/" + name):
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
EP = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
EMO = ImageFont.truetype(EP, 109)
fTop = F("Anton-Regular.ttf", 96); fSub = F("Poppins-Bold.ttf", 44); fCap = F("Poppins-ExtraBold.ttf", 74)
fQ = F("Anton-Regular.ttf", 120); fPill = F("Poppins-ExtraBold.ttf", 52); fSm = F("Poppins-Bold.ttf", 46); fBrand = F("Poppins-Bold.ttf", 30)
YEL = (255, 210, 63); RED = (230, 45, 45)

S = json.load(open(sys.argv[1])); N = S["n"]; SC = S["scenes"]
_ec = {}
def emoji_img(ch, px):
    k = (ch, px)
    if k not in _ec:
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((8, 8), ch, font=EMO, embedded_color=True)
        bb = im.getbbox() or (0, 0, 160, 160); im = im.crop(bb)
        s = px / max(im.size); _ec[k] = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    return _ec[k]
def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
_bg = {}
def background(i):
    if i in _bg: return _bg[i]
    c1, c2 = [hexrgb(c) for c in SC[i].get("bg", ["#ffcf5c", "#ff7a3d"])] if i < len(SC) else (hexrgb("#1b1310"), hexrgb("#3a2519"))
    y = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(c1)[None, None, :] * (1 - y) + np.array(c2)[None, None, :] * y) * np.ones((1, W, 1))
    im = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); rng = np.random.default_rng(i + 7)
    for _ in range(14):
        x, yy, r = rng.integers(0, W), rng.integers(300, H - 200), rng.integers(40, 170)
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, int(rng.integers(18, 42))))
    ov = ov.filter(ImageFilter.GaussianBlur(18)); im.alpha_composite(ov)
    # soft vignette
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse([-300, -200, W + 300, H + 200], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(160)); dark = Image.new("RGBA", (W, H), (0, 0, 0, 120)); dark.putalpha(Image.eval(vg, lambda v: 110 - v * 110 // 255))
    im.alpha_composite(dark); _bg[i] = im; return im
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0, min(1, x)); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def stroke_text(d, xy, txt, font, fill, sw=8, anchor="mm"):
    d.text(xy, txt, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
def caption(d, cap, y, a):
    parts = []; yel = False
    for i, seg in enumerate(cap.split("*")):
        if seg: parts.append((seg, YEL if i % 2 else (255, 255, 255)))
    words = []
    for seg, col in parts:
        for w in seg.split(" "):
            if w: words.append((w, col))
    lines = [[]];
    for w in words:
        test = " ".join(x for x, _ in lines[-1] + [w])
        if lines[-1] and d.textlength(test.upper(), font=fCap) > 960: lines.append([w])
        else: lines[-1].append(w)
    for li, ln in enumerate(lines):
        tw = sum(d.textlength(x.upper(), font=fCap) for x, _ in ln) + 30 * (len(ln) - 1); x = W / 2 - tw / 2; yy = y + li * 96 + int((1 - a) * 40)
        for w, col in ln:
            stroke_text(d, (x, yy), w.upper(), fCap, col + (int(255 * a),), anchor="lm"); x += d.textlength(w.upper(), font=fCap) + 30
def topbar(d, im):
    band = Image.new("RGBA", (W, 250), (0, 0, 0, 120)); im.alpha_composite(band, (0, 150))
    stroke_text(d, (W / 2, 230), "NORMAL IN MALAYSIA", fTop, YEL, sw=6)
    d.text((W / 2, 330), f"but nowhere else  #{N}", font=fSub, fill=(255, 255, 255), anchor="mm")
def hero(im, emos, t, first):
    k = len(emos); size = {1: 560, 2: 430, 3: 340}[min(k, 3)]
    xs = {1: [W / 2], 2: [W / 2 - 220, W / 2 + 220], 3: [W / 2 - 300, W / 2, W / 2 + 300]}[min(k, 3)]
    for j, e in enumerate(emos[:3]):
        p = 1.0 if first and t < 0.05 else back((t - 0.12 * j) / 0.55)
        if p <= 0.01: continue
        s = int(size * (0.3 + 0.7 * p)); img = emoji_img(e, s)
        bob = math.sin(t * 2.2 + j * 1.7) * 14; rot = math.sin(t * 1.6 + j) * 4
        img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.putalpha(img.getchannel("A").point(lambda v: v * 0.35))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        cx, cy = int(xs[j]), int(950 + bob + (18 if k > 1 and j % 2 else 0))
        im.alpha_composite(sh, (cx - img.width // 2 + 10, cy - img.height // 2 + 26)); im.alpha_composite(img, (cx - img.width // 2, cy - img.height // 2))

# ---- voice
from kokoro_onnx import Kokoro
kk = Kokoro(os.path.join(HERE, "kokoro-v1.0.onnx"), os.path.join(HERE, "voices-v1.0.bin"))
VOICE = S.get("voice", "af_bella"); SR = 24000; out = [np.zeros(int(0.25 * SR))]; t = 0.25; segs = []
lines = [(sc["cap"], sc.get("say")) for sc in SC] + [(" ".join(S.get("question", ["IS THIS NORMAL", "IN YOUR COUNTRY?"])), S.get("outro_say", "Is this normal in your country? Comment below, and follow for more."))]
for i, (cap, say) in enumerate(lines):
    a, sr = kk.create(say or cap.replace("*", ""), voice=VOICE, speed=1.0, lang="en-us"); SR = sr
    nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 200):nz[-1] + 400]
    d0 = len(a) / sr; gap = 0.55 if i < len(lines) - 1 else 0.3
    segs.append([t - (0.25 if i == 0 else 0.2), t + d0 + gap - 0.2]); out.append(a); out.append(np.zeros(int(gap * sr))); t += d0 + gap
segs[0][0] = 0; END = t + 1.6; segs[-1][1] = END
import soundfile as sf
sf.write("voice.wav", np.concatenate(out), SR)
print("voice", round(END, 1), "s")

def frame(tn):
    si = next((i for i, (a, b) in enumerate(segs) if a <= tn < b), len(segs) - 1); a0, b0 = segs[si]; lt = tn - a0
    last = si == len(SC)
    im = background(si if not last else len(SC)).copy()
    if not last: im = background(si).copy()
    else: im = background(len(SC) - 1).copy(); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 150)))
    d = ImageDraw.Draw(im)
    if not last:
        hero(im, SC[si]["emoji"], lt, si == 0)
        caption(d, SC[si]["cap"], 1480, 1.0 if (si == 0 and lt < 0.05) else ease(lt / 0.35))
    else:
        hero(im, SC[0]["emoji"][:1], lt + 1, False)
        q = S.get("question", ["IS THIS NORMAL", "IN YOUR COUNTRY?"]); p = ease(lt / 0.4)
        stroke_text(d, (W / 2, 1330 + (1 - p) * 40), q[0], fQ, (255, 255, 255), sw=8)
        stroke_text(d, (W / 2, 1460 + (1 - p) * 40), q[1], fQ, YEL, sw=8)
        if lt > 0.6:
            d.rounded_rectangle([W / 2 - 290, 1560, W / 2 + 290, 1650], 45, fill=RED); d.text((W / 2, 1605), "COMMENT BELOW", font=fPill, fill=(255, 255, 255), anchor="mm")
            d.text((W / 2, 1720), "Follow for more", font=fSm, fill=(255, 255, 255), anchor="mm")
    topbar(d, im)
    d.text((W - 60, 1860), "Cerita Kita", font=fBrand, fill=(255, 255, 255, 200), anchor="rm")
    # progress dots
    for j in range(len(SC) + 1):
        x = W / 2 + (j - len(SC) / 2) * 34; d.ellipse([x - 8, 420 - 8, x + 8, 420 + 8], fill=YEL if j == si else (255, 255, 255, 110))
    return im.convert("RGB")

if "--test" in sys.argv:
    for k, (a, b) in enumerate(segs): frame((a + b) / 2).save(f"t_{k}.png")
    frame(0).save("t_cover.png"); print("test frames written"); sys.exit()

OUT = sys.argv[2]; nf = int(END * FPS)
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "video.mp4"], stdin=subprocess.PIPE)
for f in range(nf): p.stdin.write(frame(f / FPS).tobytes())
p.stdin.close(); p.wait()
# music bed (soft ukulele-ish plucks, original) + voice
SRm = 48000; Nn = int(END * SRm); m = np.zeros(Nn)
def note(fq, t0, dur, g):
    i0 = int(t0 * SRm); n = min(int(dur * SRm), Nn - i0)
    if n <= 0: return
    x = np.arange(n) / SRm; env = np.minimum(1, x / 0.005) * np.exp(-x * 5)
    m[i0:i0 + n] += g * env * (np.sin(2 * np.pi * fq * x) + 0.4 * np.sin(4 * np.pi * fq * x) + 0.15 * np.sin(6 * np.pi * fq * x))
m2f = lambda q: 440 * 2 ** ((q - 69) / 12); Q = 60 / 112; CH = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]; t0 = 0; b = 0
while t0 < END:
    ch = CH[b % 4]; note(m2f(ch[0] - 12), t0, 2 * Q, 0.10)
    for k in range(8): note(m2f(ch[[0, 2, 1, 3, 2, 1, 3, 2][k]]), t0 + k * Q / 2, 0.6, 0.05)
    t0 += 4 * Q; b += 1
tt = np.arange(Nn) / SRm; m *= np.minimum(1, np.minimum(tt / 0.3, (END - tt) / 1.5)); m /= max(1e-6, np.abs(m).max()) / 0.8
w = wave.open("_m.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SRm); w.writeframes((m * 32000).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "video.mp4", "-i", "voice.wav", "-i", "_m.wav", "-filter_complex",
                "[1:a]aresample=48000,volume=1.6[v];[2:a]volume=0.12[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-15:TP=-2:LRA=11[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", OUT], check=True)
print("done", OUT, round(END, 1), "s")
