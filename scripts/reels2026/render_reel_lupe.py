"""Reel 9.12.: „Dein Handy hat eine Lupe“ – ca. 10,3 s, eigener Sound.
Eigenständig lauffähig: braucht nur das Repo (assets/cut, assets/logo.png) und das Reel vom 8.12. für die Logo-Endkarte."""
import subprocess, wave, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from timmi_lib import font, fit, gradient, glow, INK, AMBER, WHITE
from render_story_anim import ease, back
W, H, FPS, SR = 1080, 1920, 30, 44100
REPO = "/home/claude/teleshop-timmi"
OUT = "reels/reel_lupe.mp4"; DUR = 10.3; N = int(DUR * FPS)
C1, C2, C3 = 2.6, 4.8, 8.4

def sticker(name, h, border=12):
    im = Image.open(f"{REPO}/assets/cut/timmi_{name}.png").convert("RGBA"); im = im.crop(im.getbbox())
    s = (h - 2 * border) / im.height; im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    out = Image.new("RGBA", (im.width + 2 * border, im.height + 2 * border), (0, 0, 0, 0)); out.paste(im, (border, border), im)
    a = out.split()[3].point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(2 * border - 1)).filter(ImageFilter.GaussianBlur(1.5))
    base = Image.new("RGBA", out.size, (255, 255, 255, 0)); base.putalpha(a)
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: v * 0.35).filter(ImageFilter.GaussianBlur(10)))
    res = Image.new("RGBA", out.size, (0, 0, 0, 0)); res.alpha_composite(sh, (0, 8)); res.alpha_composite(base); res.alpha_composite(out); return res

def caption(img, lines, a, y0=190):
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fs = [fit(d, l, "Bold", 66 if i == 0 else 44, W - 200, 30) for i, l in enumerate(lines)]
    bw = max(d.textlength(l, font=f) for l, f in zip(lines, fs)) + 90; hs = [82 if i == 0 else 60 for i in range(len(lines))]; bh = sum(hs) + 44
    d.rounded_rectangle((W / 2 - bw / 2, y0, W / 2 + bw / 2, y0 + bh), radius=36, fill=(255, 255, 255, 245)); y = y0 + 22
    for i, (l, f) in enumerate(zip(lines, fs)):
        d.text((W / 2, y + hs[i] / 2), l, font=f, fill=INK if i == 0 else (200, 100, 0), anchor="mm"); y += hs[i]
    lay.putalpha(lay.split()[3].point(lambda v: int(v * min(1, a)))); img.alpha_composite(lay, (0, int((1 - ease(min(1, a))) * 30)))

def pop(img, st, cx, by, k):
    if k <= 0: return
    s = max(0.01, back(min(1, k))); im = st.resize((max(1, int(st.width * s)), max(1, int(st.height * s))), Image.LANCZOS)
    img.alpha_composite(im, (int(cx - im.width / 2), int(by - im.height)))

# --- „Bedienungsanleitung“ mit Kleingedrucktem (3-fach aufgelöst, klein angezeigt) ---
SC = 3; PW, PH = 860, 1000
TEXT = ["Gerät vor Nässe und Hitze schützen.", "Nur mit geeignetem Ladegerät laden.", "Kleingedrucktes? Kein Problem!",
        "Display mit weichem Tuch reinigen.", "Akku nicht unter 0 °C laden.", "Bei Fragen hilft der Fachhandel.", "Updates regelmäßig installieren.",
        "Verpackung bitte richtig entsorgen.", "Hinweise zur Sicherheit beachten."]
def paper():
    p = Image.new("RGB", (PW * SC, PH * SC), (250, 246, 236)); d = ImageDraw.Draw(p); f = font("Medium", 17 * SC); fb = font("Bold", 30 * SC)
    d.text((60 * SC, 60 * SC), "Kurzanleitung", font=fb, fill=(40, 40, 40))
    for i in range(30):
        other = [x for j, x in enumerate(TEXT) if j != 2]
        line = TEXT[2] if i == 12 else other[(i * 3) % len(other)] + " " + other[(i * 3 + 4) % len(other)]
        d.text((60 * SC, (140 + i * 27) * SC), line, font=fb if False else (font("Bold", 17 * SC) if i == 12 else f), fill=(30, 30, 30) if i == 12 else (70, 70, 70))
    return p
PAPER_HI = paper(); PAPER = PAPER_HI.resize((PW, PH), Image.LANCZOS)
KEY_Y = 140 + 12 * 27 + 10  # Zeile „Kleingedrucktes? Kein Problem!“

def desk():
    img = gradient(W, H, (120, 82, 52), (70, 46, 28)).convert("RGBA"); glow(img, W // 2, 900, 700, (255, 220, 160), 0.45); return img.convert("RGB")
def techbg():
    img = gradient(W, H, (30, 52, 78), (12, 20, 34)).convert("RGBA"); glow(img, W // 2, 820, 620, (90, 170, 255), 0.45); return img.convert("RGB")
def warm():
    img = gradient(W, H, (255, 214, 140), (245, 140, 30)).convert("RGBA"); glow(img, W // 2, 700, 600, (255, 250, 230), 0.6); return img.convert("RGB")
BG_D, BG_T, BG_W = desk(), techbg(), warm()
S_DET, S_ZEIG = sticker("06_detektiv", 760), sticker("04_zeigen", 640)

def lens(img, px0, py0, ps, cx, cy, r, zoom):
    """Lupe über dem Papier: zeigt Papierausschnitt um (cx,cy) vergrößert."""
    u, v = (cx - px0) / ps, (cy - py0) / ps; half = r / (ps * zoom)
    crop = PAPER_HI.crop((int((u - half) * SC), int((v - half) * SC), int((u + half) * SC), int((v + half) * SC))).resize((2 * r, 2 * r), Image.LANCZOS)
    m = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = math.radians(45); hx, hy = cx + (r + 10) * math.cos(a), cy + (r + 10) * math.sin(a)
    d.line((hx, hy, hx + 230 * math.cos(a), hy + 230 * math.sin(a)), fill=(60, 34, 20), width=46)
    d.ellipse((cx - r - 26, cy - r - 26 + 14, cx + r + 26, cy + r + 26 + 14), fill=(0, 0, 0, 90))
    img.alpha_composite(lay); img.paste(crop, (int(cx - r), int(cy - r)), m)
    d = ImageDraw.Draw(img); d.ellipse((cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18), outline=(190, 196, 206), width=26)
    d.arc((cx - r + 30, cy - r + 30, cx + r - 30, cy + r - 30), 200, 250, fill=(255, 255, 255, 160), width=12)

SHADOW = Image.new("RGBA", (PW + 80, PH + 80), (0, 0, 0, 0)); ImageDraw.Draw(SHADOW).rectangle((40, 40, PW + 40, PH + 40), fill=(0, 0, 0, 130)); SHADOW = SHADOW.filter(ImageFilter.GaussianBlur(18))
def scene1(t):
    img = BG_D.copy().convert("RGBA"); z = 1.0 + 0.04 * t; ps = 1.08 * z
    pw, ph = int(PW * ps), int(PH * ps); px0, py0 = (W - pw) // 2, 560
    pap = PAPER.resize((pw, ph), Image.BICUBIC)
    img.alpha_composite(SHADOW.resize((pw + 80, ph + 80)), (px0 - 40, py0 - 20)); img.paste(pap, (px0, py0))
    k = ease(min(1, t / 1.8)); cx = px0 + ps * (90 + 115 * k) + 12 * math.sin(t * 5); cy = py0 + KEY_Y * ps + 6 * math.sin(t * 7)
    lens(img, px0, py0, ps, cx, cy, 230, 1.45)
    caption(img, ["Kleingedrucktes zu klein?"], 1.0, y0=190)
    return img

def phone(img, cx, cy, s, a):
    if a <= 0: return
    w, h = int(420 * s), int(840 * s); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=int(64 * s), fill=(20, 22, 28))
    sx0, sy0, sw, shh = int(cx - w / 2 + 18 * s), int(cy - h / 2 + 18 * s), int(w - 36 * s), int(h - 36 * s)
    v = KEY_Y; cw = 200; ch = cw * shh / sw; crop = PAPER_HI.crop((55 * SC, int((v - ch / 2) * SC), (50 + cw) * SC, int((v + ch / 2) * SC)))
    scr = crop.resize((sw, shh), Image.LANCZOS)
    m = Image.new("L", (sw, shh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw - 1, shh - 1), radius=int(48 * s), fill=255); lay.paste(scr, (sx0, sy0), m)
    d.rounded_rectangle((cx - 60 * s, sy0 + 16 * s, cx + 60 * s, sy0 + 46 * s), radius=15, fill=(20, 22, 28))
    if False: d.ellipse((cx - 44 * s, cy + h / 2 - 140 * s, cx + 44 * s, cy + h / 2 - 52 * s), outline=WHITE, width=int(8 * s), fill=(255, 255, 255, 60))
    lay.putalpha(lay.split()[3].point(lambda q: int(q * min(1, a)))); img.alpha_composite(lay)

def rows(img, t, items, y0=500):
    for i, (n, txt) in enumerate(items):
        a = (t - 0.35 - i * 0.6) / 0.35
        if a <= 0: continue
        a = min(1, a); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); y = y0 + i * 200
        d.rounded_rectangle((80, y, W - 80, y + 160), radius=40, fill=(255, 255, 255, 245))
        d.ellipse((115, y + 30, 215, y + 130), fill=INK); d.text((165, y + 80), n, font=font("Bold", 56), fill=AMBER, anchor="mm")
        d.text((250, y + 80), txt, font=fit(d, txt, "Bold", 46, W - 380, 28), fill=INK, anchor="lm")
        lay.putalpha(lay.split()[3].point(lambda v: int(v * ease(a)))); img.alpha_composite(lay, (int((1 - ease(a)) * 120), 0))
ROWS = [("1", "iPhone: App „Lupe“ öffnen"), ("2", "Android: in den Bedienungshilfen"), ("3", "Bild anhalten, in Ruhe lesen")]

def endcard_frames():
    src = f"{REPO}/wochen/2026-12-08/reel.mp4"
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(C3 + 0.001), "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    sz = W * H * 3; return [Image.frombytes("RGB", (W, H), p[i * sz:(i + 1) * sz]) for i in range(len(p) // sz)]
END = endcard_frames()

def frame(g):
    t = g / FPS
    if t < C1: img = scene1(t)
    elif t < C2:
        u = t - C1; img = BG_T.copy().convert("RGBA")
        caption(img, ["Dein Handy hat eine Lupe!", "Die Kamera vergrößert für dich"], min(1, u / 0.25), y0=170)
        phone(img, W // 2 + 170, 930, 1.0 + 0.03 * u, u / 0.3); pop(img, S_DET, 330, H - 60, (u - 0.5) / 0.4)
    elif t < C3:
        u = t - C2; img = BG_W.copy().convert("RGBA")
        caption(img, ["So findest du sie"], min(1, u / 0.25), y0=200)
        rows(img, u, ROWS); pop(img, S_ZEIG, W // 2, H - 20, (u - 2.0) / 0.4)
    else:
        img = END[min(len(END) - 1, int((t - C3) * FPS))].convert("RGBA")
    for c in (C1, C2, C3):
        if 0 <= t - c < 0.12: img = Image.blend(img.convert("RGB"), Image.new("RGB", (W, H), "white"), 0.5 * (1 - (t - c) / 0.12)).convert("RGBA")
    return img.convert("RGB")

def sound(path):
    n = int(SR * DUR); a = np.zeros(n + SR); rs = np.random.RandomState(9)
    def add(sig, at):
        i = int(at * SR)
        if i < n: j = min(n, i + len(sig)); a[i:j] += sig[: j - i]
    tt = lambda d: np.arange(int(SR * d)) / SR
    def tone(f, d, amp, dec=5): x = tt(d); return amp * np.sin(2 * np.pi * f * x) * np.exp(-x * dec)
    def bell(f, d=1.2, amp=0.12): x = tt(d); return amp * np.exp(-x * 3) * (np.sin(2 * np.pi * f * x) + 0.4 * np.sin(2 * np.pi * f * 2.01 * x))
    def kick(amp=0.45): x = tt(0.22); return amp * np.sin(2 * np.pi * (50 + 80 * np.exp(-x * 28)) * x) * np.exp(-x * 11)
    def hat(amp=0.06): m = int(SR * 0.04); return rs.randn(m) * np.exp(-np.arange(m) / (SR * 0.007)) * amp
    def whoosh(d=0.3): m = int(SR * d); return np.convolve(rs.randn(m), np.ones(20) / 20, "same") * np.sin(np.pi * np.linspace(0, 1, m)) ** 2 * 0.8
    for k, f in enumerate([392, 0, 466, 0, 523, 0, 466, 392, 349, 0]):  # schleichende Detektiv-Melodie (pizzicato)
        if f: add(tone(f, 0.25, 0.12, 12), k * 0.25); add(tone(f / 2, 0.25, 0.08, 10), k * 0.25)
    x = tt(0.5); add(0.1 * np.sin(2 * np.pi * (500 + 900 * x / 0.5) * x) * np.exp(-x * 3), 1.7)  # Lupe „Bling“
    for f in (1568, 2093): add(bell(f, 0.8, 0.07), 2.0)
    b = 60 / 120
    for k in range(int((DUR - C1) / b)):
        at = C1 + k * b
        if k % 2 == 0: add(kick(), at)
        add(hat(), at + b / 2)
    for i in range(3): add(tone([784, 988, 1175][i], 0.35, 0.1, 7), C2 + 0.35 + i * 0.6)
    for c in (C1, C2, C3): add(whoosh(), c - 0.2)
    for f in (784, 988, 1175, 1568): add(bell(f, 1.6, 0.1), C3 + 0.05)
    a = a[:n]; f = int(SR * 0.3); a[-f:] *= np.linspace(1, 0, f); a = np.tanh(a / (np.abs(a).max() + 1e-9) * 1.3) * 0.85
    with wave.open(path, "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    import sys, os
    os.makedirs("reels", exist_ok=True)
    if len(sys.argv) > 1:
        for tt_ in map(float, sys.argv[1:]): frame(int(tt_ * FPS)).save(f"/tmp/lupe_{tt_}.png")
        raise SystemExit
    sound("reels/_ton_lupe.wav")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "reels/_ton_lupe.wav",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for g in range(N):
        fr = frame(g); ff.stdin.write(fr.tobytes())
        if g == 45: fr.save(OUT.replace(".mp4", "_cover.jpg"), quality=92)
    ff.stdin.close(); ff.wait(); print(OUT)
