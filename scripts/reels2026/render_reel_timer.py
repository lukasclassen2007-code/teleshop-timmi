"""Reel 11.12.: Plätzchen backen mit Sprach-Timer – ca. 10,3 s, eigener Sound."""
import subprocess, wave, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from timmi_lib import font, fit, gradient, glow, INK, AMBER, WHITE
from render_story_anim import ease, back
from render_reel_lupe import sticker, caption, pop, rows, END, BG_T, BG_W, W, H, FPS, SR
OUT = "reels/reel_timer.mp4"; DUR = 10.3; N = int(DUR * FPS)
C1, C2, C3 = 2.8, 5.0, 8.4

def kitchen():
    img = gradient(W, H, (255, 236, 205), (232, 170, 110)).convert("RGBA"); glow(img, W // 2, 1100, 700, (255, 250, 235), 0.6); return img.convert("RGB")
BG_K = kitchen()
S_EMP, S_GES = sticker("09_empfang", 700), sticker("16_geschenk", 560)

def star(d, cx, cy, r, col, rot=0):
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.48; a = rot + k * math.pi / 5 - math.pi / 2; pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col)
def heart(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r * 0.8, cx, cy + r * 0.2), fill=col); d.ellipse((cx, cy - r * 0.8, cx + r, cy + r * 0.2), fill=col)
    d.polygon([(cx - r * 0.97, cy - 0.15 * r), (cx + r * 0.97, cy - 0.15 * r), (cx, cy + r)], fill=col)
DOUGH, DARK = (236, 190, 120), (205, 150, 80)
COOK = [(x, y, k) for y, row in enumerate(range(3)) for x, k in zip(range(4), [(y + i) % 3 for i in range(4)])]

def tray(img, t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((110, 1020, W - 110, 1640), radius=30, fill=(0, 0, 0, 60))
    d.rounded_rectangle((100, 1000, W - 100, 1620), radius=30, fill=(150, 156, 166)); d.rounded_rectangle((130, 1030, W - 130, 1590), radius=18, fill=(250, 244, 232))
    for i, (x, y, k) in enumerate(COOK):
        a = (t + 0.5 - 0.12 * i) / 0.35
        if a <= 0: continue
        cx, cy = 250 + x * 195, 1150 + y * 165; dy = (1 - min(1, ease(min(1, a)))) * -700; s = 0.9 + 0.1 * back(min(1, a))
        r = 62 * s; cy += dy
        if k == 0: star(d, cx, cy + 6, r, DARK); star(d, cx, cy, r, DOUGH, 0.2)
        elif k == 1: d.ellipse((cx - r, cy - r + 6, cx + r, cy + r + 6), fill=DARK); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=DOUGH); d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(200, 40, 50))
        else: heart(d, cx, cy + 6, r, DARK); heart(d, cx, cy, r, DOUGH)
    rng = random.Random(5)  # Mehlstaub
    for _ in range(60):
        x, y, v = rng.uniform(100, W - 100), rng.uniform(600, 1600), rng.uniform(20, 60); yy = y - v * t; r = rng.uniform(2, 5)
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 255, 255, 170))
    img.alpha_composite(lay)

def bubble(img, text, a, y=520):
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = font("Bold", 78); tw = d.textlength(text, font=f)
    x0, x1 = W / 2 - tw / 2 - 60, W / 2 + tw / 2 + 60
    d.rounded_rectangle((x0, y, x1, y + 170), radius=60, fill=INK); d.polygon([(W / 2 + 80, y + 165), (W / 2 + 180, y + 165), (W / 2 + 120, y + 260)], fill=INK)
    d.text((W / 2, y + 85), text, font=f, fill=AMBER, anchor="mm")
    s = back(min(1, a)); im = lay.resize((int(W * s), int(H * s)), Image.BICUBIC)
    lay2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay2.alpha_composite(im, (int(W / 2 - im.width / 2), int((y + 85) - (y + 85) * s)))
    img.alpha_composite(lay2)

def timer(img, u):
    cx, cy, r = W // 2, 860, 300; secs = max(0, 720 - int(u * 160))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((cx - r - 30, cy - r - 30, cx + r + 30, cy + r + 30), fill=(255, 255, 255, 30))
    d.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, fill=(255, 255, 255, 60), width=34)
    frac = secs / 720; d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * frac, fill=AMBER, width=34)
    d.text((cx, cy), f"{secs // 60:02d}:{secs % 60:02d}", font=font("Bold", 170), fill=WHITE, anchor="mm")
    a = min(1, u / 0.3); lay.putalpha(lay.split()[3].point(lambda v: int(v * a))); img.alpha_composite(lay)

ROWS = [("1", "iPhone: „Hey Siri, Timer 12 Minuten“"), ("2", "Android: „Hey Google, Timer 12 Minuten“"), ("3", "Hände bleiben sauber!")]

def frame(g):
    t = g / FPS
    if t < C1:
        img = BG_K.copy().convert("RGBA"); tray(img, t)
        caption(img, ["Mehl an den Händen?"], 1.0, y0=190); bubble(img, "„Timer 12 Minuten!“", (t - 0.9) / 0.35)
    elif t < C2:
        u = t - C1; img = BG_T.copy().convert("RGBA"); timer(img, u)
        caption(img, ["Timer per Sprachbefehl", "Ohne das Display anzufassen"], min(1, u / 0.25), y0=170)
        pop(img, S_EMP, W // 2, H - 20, (u - 0.7) / 0.4)
    elif t < C3:
        u = t - C2; img = BG_W.copy().convert("RGBA")
        caption(img, ["So geht's"], min(1, u / 0.25), y0=200); rows(img, u, ROWS); pop(img, S_GES, W // 2, H - 20, (u - 2.0) / 0.4)
    else:
        img = END[min(len(END) - 1, int((t - C3) * FPS))].convert("RGBA")
    for c in (C1, C2, C3):
        if 0 <= t - c < 0.12: img = Image.blend(img.convert("RGB"), Image.new("RGB", (W, H), "white"), 0.5 * (1 - (t - c) / 0.12)).convert("RGBA")
    return img.convert("RGB")

def sound(path):
    n = int(SR * DUR); a = np.zeros(n + SR); rs = np.random.RandomState(11)
    def add(sig, at):
        i = int(at * SR)
        if i < n: j = min(n, i + len(sig)); a[i:j] += sig[: j - i]
    tt = lambda d: np.arange(int(SR * d)) / SR
    def tone(f, d, amp, dec=5): x = tt(d); return amp * np.sin(2 * np.pi * f * x) * np.exp(-x * dec)
    def bell(f, d=1.2, amp=0.12): x = tt(d); return amp * np.exp(-x * 3) * (np.sin(2 * np.pi * f * x) + 0.4 * np.sin(2 * np.pi * f * 2.01 * x))
    def kick(amp=0.45): x = tt(0.22); return amp * np.sin(2 * np.pi * (50 + 80 * np.exp(-x * 28)) * x) * np.exp(-x * 11)
    def hat(amp=0.06): m = int(SR * 0.04); return rs.randn(m) * np.exp(-np.arange(m) / (SR * 0.007)) * amp
    def thud(): x = tt(0.12); return 0.18 * np.sin(2 * np.pi * (180 + 200 * np.exp(-x * 40)) * x) * np.exp(-x * 30)
    def whoosh(d=0.3): m = int(SR * d); return np.convolve(rs.randn(m), np.ones(20) / 20, "same") * np.sin(np.pi * np.linspace(0, 1, m)) ** 2 * 0.8
    for i in range(len(COOK)): add(thud(), 0.12 * i + 0.3)                                   # Plätzchen landen
    for k, f in enumerate([523, 659, 784, 659, 523, 659, 784, 1047]): add(bell(f, 0.5, 0.06), k * 0.3)  # Weihnachts-Glöckchen
    add(tone(880, 0.15, 0.12, 8), 0.9); add(tone(1318, 0.2, 0.1, 8), 1.0)                      # „Sprachbefehl erkannt“
    b = 60 / 120
    for k in range(int((DUR - C1) / b)):
        at = C1 + k * b
        if k % 2 == 0: add(kick(), at)
        add(hat(), at + b / 2)
    for k in range(int((C2 - C1) / 0.25)): add(tone(2000, 0.03, 0.05, 60), C1 + k * 0.25)      # Ticken
    for i in range(3): add(tone([784, 988, 1175][i], 0.35, 0.1, 7), C2 + 0.35 + i * 0.6)
    for c in (C1, C2, C3): add(whoosh(), c - 0.2)
    for f in (784, 988, 1175, 1568): add(bell(f, 1.6, 0.1), C3 + 0.05)
    a = a[:n]; f = int(SR * 0.3); a[-f:] *= np.linspace(1, 0, f); a = np.tanh(a / (np.abs(a).max() + 1e-9) * 1.3) * 0.85
    with wave.open(path, "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    import sys, os
    os.makedirs("reels", exist_ok=True)
    if len(sys.argv) > 1:
        for tt_ in map(float, sys.argv[1:]): frame(int(tt_ * FPS)).save(f"/tmp/timer_{tt_}.png")
        raise SystemExit
    sound("reels/_ton_timer.wav")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "reels/_ton_timer.wav",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for g in range(N):
        fr = frame(g); ff.stdin.write(fr.tobytes())
        if g == 50: fr.save(OUT.replace(".mp4", "_cover.jpg"), quality=92)
    ff.stdin.close(); ff.wait(); print(OUT)
