import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "site", "assets", "img")
os.makedirs(IMG, exist_ok=True)

GREEN = (17, 39, 53)
BRASS = (200, 169, 106)
PAPER = (246, 243, 237)
FONT_BOLD = "C:/Windows/Fonts/georgiab.ttf"
FONT = "C:/Windows/Fonts/georgia.ttf"
FONT_PATH = FONT_BOLD if os.path.exists(FONT_BOLD) else FONT


def monogram(size):
    img = Image.new("RGB", (size, size), GREEN)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT_PATH, int(size * 0.66))
    bbox = d.textbbox((0, 0), "S", font=f)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    d.text(((size - w) / 2 - bbox[0], (size - h) / 2 - bbox[1]), "S", font=f, fill=BRASS)
    return img


for name, size in [("favicon-16.png", 16), ("favicon-32.png", 32), ("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)]:
    monogram(size).save(os.path.join(IMG, name), optimize=True)

ico = monogram(256)
ico.save(os.path.join(ROOT, "site", "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])

svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="6" fill="#112735"/>'
    '<text x="32" y="46" text-anchor="middle" font-family="Georgia, serif" font-weight="700" font-size="42" fill="#c8a96a">S</text>'
    "</svg>\n"
)
with open(os.path.join(IMG, "favicon.svg"), "w", encoding="utf-8", newline="\n") as fh:
    fh.write(svg)

W, H = 1200, 630
og = Image.new("RGB", (W, H), GREEN)
d = ImageDraw.Draw(og)
big = ImageFont.truetype(FONT_PATH, 520)
d.text((780, -120), "§", font=big, fill=(36, 70, 62))
d.rectangle([80, 90, 168, 98], fill=BRASS)
title = ImageFont.truetype(FONT_PATH, 76)
sub = ImageFont.truetype(FONT, 38)
small = ImageFont.truetype(FONT, 30)
d.text((80, 130), "Kancelaria Adwokacka", font=sub, fill=(205, 214, 209))
d.text((80, 190), "Aleksander", font=title, fill=PAPER)
d.text((80, 280), "Skrzyński", font=title, fill=PAPER)
d.text((80, 440), "Brzeg  |  Wrocław", font=sub, fill=BRASS)
d.text((80, 500), "kancelariaskrzynski.pl", font=small, fill=(205, 214, 209))
og.save(os.path.join(IMG, "og-default.png"), optimize=True)
print("icons ok")
