"""Einfache animierte Stories (7 s): Hintergrund mit sanftem Zoom, Schnee, Sticker ploppt rein, Text."""
import subprocess, random
from PIL import Image, ImageDraw
from timmi_lib import font, fit, INK
from render_story_anim import ease, back
W, H, FPS, DUR = 1080, 1920, 30, 7
def snow_layer(t, rng_seed=4, n=90):
    rng = random.Random(rng_seed); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y, r, v = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 6), rng.uniform(60, 140)
        yy = (y + v * t) % H; d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 255, 255, 190))
    return lay
def render(out, bg, overlay_fn, snow=True):
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for g in range(DUR * FPS):
        t = g / FPS; z = 1 + 0.05 * t / DUR; w, h = W / z, H / z
        img = bg.resize((W, H), Image.BICUBIC, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2)).convert("RGBA")
        if snow: img.alpha_composite(snow_layer(t))
        overlay_fn(img, t); ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
def pop(img, st, cx, by, k):
    if k <= 0: return
    s = max(0.01, back(min(1, k))); im = st.resize((max(1, int(st.width * s)), max(1, int(st.height * s))), Image.LANCZOS)
    img.alpha_composite(im, (int(cx - im.width / 2), int(by - im.height)))
def textbox(img, lines, y, a, cols=None, size=64):
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fs = [fit(d, l, "Bold", size, W - 220, 34) for l in lines]
    bw = max(d.textlength(l, font=f) for l, f in zip(lines, fs)) + 100; bh = (size + 16) * len(lines) + 50
    dy = (1 - ease(min(1, a))) * 40
    d.rounded_rectangle((W / 2 - bw / 2, y + dy, W / 2 + bw / 2, y + dy + bh), radius=40, fill=(255, 255, 255, 245))
    for i, (l, f) in enumerate(zip(lines, fs)):
        d.text((W / 2, y + dy + 25 + i * (size + 16) + (size + 16) / 2), l, font=f, fill=(cols or [INK, (200, 100, 0)])[min(i, 1)], anchor="mm")
    lay.putalpha(lay.split()[3].point(lambda v: int(v * min(1, a)))); img.alpha_composite(lay)
