"""Stories 9.12. (Lupe)."""
import subprocess, os
from PIL import Image, ImageDraw, ImageFilter
from story_simple import render, pop, textbox, W, H
from timmi_lib import logo, font, AMBER, WHITE
from render_reel_lupe import BG_T, BG_W, sticker
OUT = "wochen/2026-12-09"; os.makedirs(OUT, exist_ok=True)
S1, S2, S3 = sticker("06_detektiv", 900), sticker("04_zeigen", 860), sticker("01_winken", 560)
def o1(img, t):
    textbox(img, ["Kleingedrucktes zu klein?", "Dein Handy hat eine eingebaute Lupe"], 230, t / 0.4, size=62); pop(img, S1, W // 2, H - 60, (t - 0.5) / 0.4)
def o2(img, t):
    textbox(img, ["Timmis Merksatz:", "Die Kamera als Lupe nutzen"], 300, t / 0.4, cols=[(17, 17, 17), (200, 100, 0)], size=70)
    textbox(img, ["iPhone: App „Lupe“", "Android: in den Bedienungshilfen"], 560, (t - 0.8) / 0.4, cols=[(17, 17, 17), (17, 17, 17)], size=48)
    pop(img, S2, W // 2, H - 60, (t - 1.2) / 0.4)
p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "2", "-i", "/mnt/user-data/uploads/36d8054a-WhatsApp_Video_2026-11-30_at_09.53.39.mp4", "-frames:v", "1", "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
BG3 = Image.eval(Image.frombytes("RGB", (1080, 1920), p).filter(ImageFilter.GaussianBlur(30)), lambda v: int(v * 0.6))
def o3(img, t):
    k = min(1, t / 0.5); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((90, 560, W - 90, 980), radius=44, fill=(17, 17, 17, 215)); lg = logo(130); lay.alpha_composite(lg, (W // 2 - lg.width // 2, 620))
    d.text((W / 2, 820), "Weitere Infos bei uns im Shop!", font=font("Bold", 52), fill=AMBER, anchor="mm")
    d.text((W / 2, 900), "Poststraße 34 · Mo–Fr 9–17 Uhr", font=font("Medium", 42), fill=WHITE, anchor="mm")
    lay.putalpha(lay.split()[3].point(lambda v: int(v * k))); img.alpha_composite(lay); pop(img, S3, W // 2, H - 220, (t - 0.6) / 0.4)
render(f"{OUT}/story_1.mp4", BG_T, o1); render(f"{OUT}/story_2.mp4", BG_W, o2, snow=False); render(f"{OUT}/story_3.mp4", BG3, o3)
