"""Karussell 10.12.: „Knack! Muss nicht sein“ – 6 Folien 1080×1350 im Stil der Karussells vom 1./3.12."""
import os, random, math
from PIL import Image, ImageDraw, ImageFilter
from timmi_lib import font, gradient, glow, logo, INK, AMBER, WHITE
W, H = 1080, 1350; REPO = "/home/claude/teleshop-timmi"; OUT = "wochen/2026-12-10"; os.makedirs(OUT, exist_ok=True)
ORANGE_T = (200, 110, 0)

def cutout(name, h):
    im = Image.open(f"{REPO}/assets/cut/timmi_{name}.png").convert("RGBA"); im = im.crop(im.getbbox())
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)

def place_cat(img, im, cx, by):
    a = im.split()[3]; sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    e = Image.new("L", (W, H), 0); ImageDraw.Draw(e).ellipse((cx - im.width * 0.38, by - 30, cx + im.width * 0.38, by + 20), fill=110)
    sh.putalpha(e.filter(ImageFilter.GaussianBlur(22))); img.alpha_composite(sh); img.alpha_composite(im, (int(cx - im.width / 2), int(by - im.height)))

def wrap(d, text, f, maxw):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: line = t
        else: out.append(line); line = w
    out.append(line); return out

def frame_base(bg, dark=False):
    img = bg.convert("RGBA"); d = ImageDraw.Draw(img)
    lg = logo(54); pill = Image.new("RGBA", (lg.width + 60, 54 + 0), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle((0, 0, pill.width - 1, 53), radius=14, fill=(17, 17, 17)); pill.alpha_composite(lg, (30, 0)); img.alpha_composite(pill, (48, 40))
    d.rectangle((0, H - 72, W, H), fill=(17, 17, 17))
    d.text((48, H - 36), "Teleshop Timmendorfer Strand", font=font("Medium", 30), fill=WHITE, anchor="lm")
    d.text((W - 48, H - 36), "Poststraße 34 · Mo–Fr 9–17 Uhr", font=font("Medium", 30), fill=AMBER, anchor="rm")
    return img

def tag(img, text, y=118):
    d = ImageDraw.Draw(img); f = font("Bold", 26); w = d.textlength(text, font=f) + 40
    d.rounded_rectangle((48, y, 48 + w, y + 46), radius=23, fill=AMBER); d.text((68, y + 23), text, font=f, fill=INK, anchor="lm")

def para(img, text, y, size=36, col=(60, 60, 60), maxw=W - 96, weight="Medium", lh=1.45):
    d = ImageDraw.Draw(img); f = font(weight, size)
    for l in wrap(d, text, f, maxw): d.text((48, y), l, font=f, fill=col); y += int(size * lh)
    return y

def box(img, head, text, y, maxw=560):
    d = ImageDraw.Draw(img); fh, fb = font("Bold", 30), font("Medium", 32); lines = wrap(d, text, fb, maxw)
    h = 40 + 42 + len(lines) * 42 + 24; d.rounded_rectangle((48, y, 48 + maxw + 56, y + h), radius=28, fill=(255, 255, 255, 250))
    d.text((76, y + 26), head, font=fh, fill=ORANGE_T); yy = y + 26 + 44
    for l in lines: d.text((76, yy), l, font=fb, fill=INK); yy += 42

def soft(c1, c2, gx, gy, gc):
    img = gradient(W, H, c1, c2).convert("RGBA"); glow(img, gx, gy, 620, gc, 0.55); return img.convert("RGB")

def crack(img, cx, cy, r, seed=3):
    """Gesprungenes Glas: Strahlen + Querrisse um (cx,cy)."""
    rng = random.Random(seed); d = ImageDraw.Draw(img)
    rays = []
    for k in range(9):
        a = k * 2 * math.pi / 9 + rng.uniform(-0.25, 0.25); pts = [(cx, cy)]; x, y = cx, cy
        for s in range(5):
            L = r / 5 * rng.uniform(0.7, 1.3); a += rng.uniform(-0.3, 0.3); x += L * math.cos(a); y += L * math.sin(a); pts.append((x, y))
        rays.append(pts); d.line(pts, fill=(255, 255, 255, 235), width=4); d.line([(p[0] + 2, p[1] + 2) for p in pts], fill=(0, 0, 0, 80), width=2)
    for k in range(9):
        for s in (1, 3):
            p, q = rays[k][s], rays[(k + 1) % 9][s]; d.line((p, q), fill=(255, 255, 255, 200), width=3)

slides = []
# 1 Cover
bg = gradient(W, H, (36, 28, 24), (14, 12, 12)).convert("RGBA"); glow(bg, 820, 1050, 600, (255, 150, 40), 0.55)
img = frame_base(bg.convert("RGB")); tag(img, "TIMMIS CHECKLISTE"); d = ImageDraw.Draw(img)
d.text((48, 190), "Knack!", font=font("Bold", 120), fill=AMBER); d.text((48, 330), "Muss nicht sein.", font=font("Bold", 92), fill=WHITE)
yt = para(img, "4 Tipps, damit dein Display heil durch den Winter kommt", 470, size=38, col=(225, 225, 225), maxw=470)
d.rounded_rectangle((48, yt + 24, 330, yt + 84), radius=30, fill=AMBER); d.text((189, yt + 54), "Zum Speichern", font=font("Bold", 30), fill=INK, anchor="mm")
d.rounded_rectangle((W - 220, 52, W - 48, 94), radius=21, fill=(17, 17, 17)); d.text((W - 134, 73), "WISCHEN ›", font=font("Bold", 24), fill=AMBER, anchor="mm")
cat = cutout("02_handy", 760); place_cat(img, cat, 830, H - 80)
# Riss auf das Handy-Display der Pose (Display sitzt links im Bild, ca. 8–25 % Breite, 30–66 % Höhe)
x0 = 830 - cat.width / 2; y0 = H - 80 - cat.height
crack(img, x0 + cat.width * 0.17, y0 + cat.height * 0.43, cat.width * 0.12)
slides.append(img)

TIPPS = [
    ("SCHRITT 1 VON 4", "Schutzglas drauf", "Ein Schutzglas fängt Kratzer und Stöße ab. Geht etwas zu Bruch, ist es oft nur das Glas – nicht das Display darunter.",
     "Tipp", "Vor dem Aufkleben das Display gründlich mit einem Tuch reinigen – jedes Staubkorn macht eine Blase.", "04_zeigen", ((222, 234, 255), (140, 180, 245), (230, 240, 255))),
    ("SCHRITT 2 VON 4", "Hülle mit hohem Rand", "Der Rand der Hülle steht ein Stück über das Display. Fällt das Handy aufs Gesicht, landet es zuerst auf dem Rand.",
     "Gut zu wissen", "Achte auch auf einen erhöhten Rand um die Kamera – die Linsen danken es dir.", "03_idee", ((236, 226, 255), (170, 140, 240), (250, 240, 255))),
    ("SCHRITT 3 VON 4", "Weg vom Schlüssel", "Schlüssel und Münzen in derselben Tasche zerkratzen das Display. Gib deinem Handy eine eigene Tasche.",
     "Achtung", "Auch die Gesäßtasche ist tabu: Beim Hinsetzen biegt sich das Handy.", "05_warnung", ((255, 226, 210), (250, 160, 120), (255, 240, 230))),
    ("SCHRITT 4 VON 4", "Fest im Griff", "Oft passiert es beim Runterfallen. Eine Handykette oder ein Griff auf der Rückseite sorgt dafür, dass es gar nicht erst so weit kommt.",
     "Unterwegs", "Mit der Kette um Hals oder Schulter bleiben beide Hände frei.", "02_handy", ((218, 240, 252), (130, 190, 235), (235, 248, 255))),
]
for tg, title, text, bh, bt, pose, (c1, c2, gc) in TIPPS:
    img = frame_base(soft(c1, c2, 300, 300, gc)); tag(img, tg); d = ImageDraw.Draw(img)
    d.text((48, 190), title, font=font("Bold", 84), fill=INK)
    y = para(img, text, 310, size=40, maxw=W - 110); box(img, bh, bt, y + 24)
    place_cat(img, cutout(pose, 600), 820, H - 90); slides.append(img)

# 6 Fun-Fact
bg = gradient(W, H, (30, 24, 20), (12, 10, 10)).convert("RGBA"); glow(bg, 860, 1080, 560, (255, 150, 40), 0.55)
img = frame_base(bg.convert("RGB")); tag(img, "TIMMIS FUN-FACT"); d = ImageDraw.Draw(img)
d.text((48, 190), "Wusstest du?", font=font("Bold", 64), fill=WHITE); d.text((48, 280), "Nr. 1", font=font("Bold", 170), fill=AMBER)
y = para(img, "Laut einer Bitkom-Umfrage ist ein kaputtes Display der mit Abstand häufigste Handy-Defekt.", 500, size=40, col=WHITE, maxw=W - 110, weight="Bold")
y = para(img, "Der Digitalverband rät deshalb zu guten Hüllen und Displayfolien.", y + 20, size=36, col=(220, 220, 220), maxw=620)
d.text((48, y + 40), "Weitere Infos bei uns im Shop!", font=font("Bold", 40), fill=AMBER)
place_cat(img, cutout("16_geschenk", 560), 850, H - 90); slides.append(img)

for i, s in enumerate(slides, 1): s.convert("RGB").save(f"{OUT}/{i}.jpg", quality=93)
o = Image.new("RGB", (6 * 270, 338))
for i, s in enumerate(slides): o.paste(s.convert("RGB").resize((270, 338)), (i * 270, 0))
o.save("/tmp/k10.jpg"); print("ok")
