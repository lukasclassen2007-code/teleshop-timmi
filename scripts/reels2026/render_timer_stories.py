"""Stories 11.12. (Sprach-Timer + 3. Advent)."""
import subprocess, os
from PIL import Image, ImageDraw, ImageFilter
from story_simple import render, pop, textbox, W, H
from timmi_lib import logo, font, AMBER, WHITE
from render_reel_lupe import BG_W, sticker
from render_reel_timer import BG_K
OUT = "wochen/2026-12-11"; os.makedirs(OUT, exist_ok=True)
S1, S2, S3 = sticker("09_empfang", 900), sticker("03_idee", 860), sticker("15_advent_clean", 700)
def o1(img, t):
    textbox(img, ["Plätzchen backen?", "Den Timer stellst du einfach per Sprache"], 230, t / 0.4, size=64); pop(img, S1, W // 2, H - 60, (t - 0.5) / 0.4)
def o2(img, t):
    textbox(img, ["Timmis Fun-Fact:", "Siri gibt es seit 2011"], 300, t / 0.4, cols=[(17, 17, 17), (200, 100, 0)], size=70)
    textbox(img, ["Vorgestellt am 4. Oktober 2011", "zusammen mit dem iPhone 4S."], 560, (t - 0.8) / 0.4, cols=[(17, 17, 17), (17, 17, 17)], size=46)
    pop(img, S2, W // 2, H - 60, (t - 1.2) / 0.4)
p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "6", "-i", "/mnt/user-data/uploads/36d8054a-WhatsApp_Video_2026-11-30_at_09.53.39.mp4", "-frames:v", "1", "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
BG3 = Image.eval(Image.frombytes("RGB", (1080, 1920), p).filter(ImageFilter.GaussianBlur(30)), lambda v: int(v * 0.6))
def o3(img, t):
    k = min(1, t / 0.5); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((90, 460, W - 90, 980), radius=44, fill=(17, 17, 17, 215)); lg = logo(110); lay.alpha_composite(lg, (W // 2 - lg.width // 2, 510))
    d.text((W / 2, 720), "Einen schönen 3. Advent!", font=font("Bold", 60), fill=AMBER, anchor="mm")
    d.text((W / 2, 810), "Wünscht dir dein Teleshop-Team", font=font("Medium", 44), fill=WHITE, anchor="mm")
    d.text((W / 2, 900), "Poststraße 34 · Mo–Fr 9–17 Uhr", font=font("Medium", 38), fill=(200, 200, 200), anchor="mm")
    lay.putalpha(lay.split()[3].point(lambda v: int(v * k))); img.alpha_composite(lay); pop(img, S3, W // 2, H - 160, (t - 0.6) / 0.4)
render(f"{OUT}/story_1.mp4", BG_K, o1, snow=False); render(f"{OUT}/story_2.mp4", BG_W, o2, snow=False); render(f"{OUT}/story_3.mp4", BG3, o3)
