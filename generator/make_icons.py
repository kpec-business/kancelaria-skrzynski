import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "site", "assets", "img")
os.makedirs(IMG, exist_ok=True)

GREEN = (17, 39, 53)
BRASS = (200, 169, 106)
PAPER = (250, 250, 248)
FONT_BOLD = "C:/Windows/Fonts/georgiab.ttf"
FONT = "C:/Windows/Fonts/georgia.ttf"
FONT_PATH = FONT_BOLD if os.path.exists(FONT_BOLD) else FONT


def monogram(size):
    big = size * 4
    img = Image.new("RGB", (big, big), GREEN)
    d = ImageDraw.Draw(img)
    u = big / 64
    width = int(6 * u)
    d.line([(16 * u, 52 * u), (32 * u, 12 * u), (48 * u, 52 * u)], fill=PAPER, width=width, joint="curve")
    d.line([(24 * u, 40 * u), (40 * u, 40 * u)], fill=BRASS, width=width)
    return img.resize((size, size), Image.LANCZOS)


for name, size in [("favicon-16.png", 16), ("favicon-32.png", 32), ("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)]:
    monogram(size).save(os.path.join(IMG, name), optimize=True)

ico = monogram(256)
ico.save(os.path.join(ROOT, "site", "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])

svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="6" fill="#112735"/>'
    '<path d="M16 52 32 12l16 40" fill="none" stroke="#fafaf8" stroke-width="6"/>'
    '<path d="M24 40h16" fill="none" stroke="#c8a96a" stroke-width="6"/>'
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
