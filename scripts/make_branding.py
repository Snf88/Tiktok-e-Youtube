"""Generates the Lost Ledger logo, profile picture and banners with Pillow (free, reproducible).

    python scripts/make_branding.py   -> branding/*.png
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "branding"
FONTS = ROOT / "assets" / "fonts"
GOLD = (214, 172, 92)
GOLD_LIGHT = (245, 214, 140)
INK = (14, 16, 22)
NAME = "LOST LEDGER"
TAGLINE = "History's forgotten pages. One mystery a day."


def cinzel(size, weight=700):
    f = ImageFont.truetype(str(FONTS / "Cinzel.ttf"), size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def background(w, h, seed=7):
    img = Image.new("RGB", (w, h), INK)
    glow = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(glow)
    r = int(max(w, h) * 0.55)
    d.ellipse([w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(max(w, h) // 6))
    img.paste(Image.new("RGB", (w, h), (52, 40, 28)), (0, 0), glow)
    rnd = random.Random(seed)  # paper grain
    noise = Image.new("L", (w // 4, h // 4))
    noise.putdata([rnd.randint(0, 40) for _ in range((w // 4) * (h // 4))])
    noise = noise.resize((w, h)).filter(ImageFilter.GaussianBlur(1))
    img.paste(Image.new("RGB", (w, h), (90, 70, 45)), (0, 0), noise.point(lambda v: v // 3))
    return img


def emblem(size):
    """Gold seal: double ring, open ledger book, keyhole."""
    s = size
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    for rr, wdt in ((0.48, int(s * 0.022)), (0.42, int(s * 0.010))):
        r = s * rr
        d.ellipse([c - r, c - r, c + r, c + r], outline=GOLD, width=max(2, wdt))
    for i in range(60):  # tick marks between rings
        a = 2 * math.pi * i / 60
        r1, r2 = s * 0.435, s * 0.455
        d.line([(c + r1 * math.cos(a), c + r1 * math.sin(a)), (c + r2 * math.cos(a), c + r2 * math.sin(a))],
               fill=GOLD, width=max(1, s // 300))
    # open book
    bw, bh, top = s * 0.29, s * 0.20, c - s * 0.17
    for side in (-1, 1):
        pts = [(c, top + s * 0.02), (c + side * bw, top - s * 0.01), (c + side * bw, top + bh),
               (c, top + bh + s * 0.03)]
        d.polygon(pts, fill=(36, 30, 24), outline=GOLD_LIGHT, width=max(2, s // 120))
        for k in range(1, 5):  # text lines
            y = top + s * 0.02 + k * bh / 5.5
            x1, x2 = c + side * s * 0.03, c + side * (bw - s * 0.03)
            d.line([(x1, y + s * 0.005), (x2, y - s * 0.005)], fill=GOLD, width=max(1, s // 220))
    d.line([(c, top + s * 0.02), (c, top + bh + s * 0.03)], fill=GOLD_LIGHT, width=max(2, s // 110))
    # keyhole below the book
    kr, ky = s * 0.05, c + s * 0.14
    d.ellipse([c - kr, ky - kr, c + kr, ky + kr], fill=GOLD_LIGHT)
    d.polygon([(c - kr * 0.55, ky), (c + kr * 0.55, ky), (c + kr * 0.9, ky + kr * 2.4), (c - kr * 0.9, ky + kr * 2.4)],
              fill=GOLD_LIGHT)
    return im


def centered(d, xy, text, font, fill, spacing=0, stroke=0):
    d.text(xy, text, font=font, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=INK)


def profile(size=800):
    img = background(size, size)
    e = emblem(int(size * 0.92))
    img.paste(e, ((size - e.width) // 2, (size - e.height) // 2), e)
    return img


def logo(h=600):
    title, sub = cinzel(150), cinzel(52, 500)
    tw = int(max(title.getlength(NAME), sub.getlength("HISTORY  ·  MYSTERIES")))
    w = int(h * 1.05) + tw + 40
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    e = emblem(int(h * 0.9))
    img.paste(e, (int(h * 0.05), int(h * 0.05)), e)
    d = ImageDraw.Draw(img)
    d.text((int(h * 1.0), h // 2 - 40), NAME, font=title, fill=GOLD_LIGHT, anchor="lm")
    d.text((int(h * 1.0) + 6, h // 2 + 85), "HISTORY  ·  MYSTERIES", font=sub, fill=GOLD, anchor="lm")
    return img


def banner(w=2560, h=1440):
    """Everything inside YouTube's 1546x423 safe area so it shows on phones too."""
    img = background(w, h, seed=3)
    d = ImageDraw.Draw(img)
    cy = h // 2
    title, sub = cinzel(150), cinzel(44, 500)
    em = 300
    tw = int(max(title.getlength(NAME), sub.getlength(TAGLINE)))
    gap = 50
    x0 = (w - (em + gap + tw)) // 2
    e = emblem(em)
    img.paste(e, (x0, cy - em // 2), e)
    tx = x0 + em + gap
    d.text((tx, cy - 40), NAME, font=title, fill=GOLD_LIGHT, anchor="lm")
    d.text((tx + 4, cy + 85), TAGLINE, font=sub, fill=GOLD, anchor="lm")
    d.line([(x0 - 260, cy), (x0 - 40, cy)], fill=GOLD, width=3)
    d.line([(tx + tw + 40, cy), (tx + tw + 260, cy)], fill=GOLD, width=3)
    return img


def main():
    OUT.mkdir(exist_ok=True)
    profile().save(OUT / "profile-800.png")
    profile(200).save(OUT / "profile-200.png")  # TikTok minimum is 20x20; 200 keeps it light
    logo().save(OUT / "logo-transparent.png")
    banner().save(OUT / "youtube-banner-2560x1440.png")
    emblem(150).save(OUT / "watermark-150.png")  # YouTube "branding watermark"
    print("written to", OUT)


if __name__ == "__main__":
    main()
