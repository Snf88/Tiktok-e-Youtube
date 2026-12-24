"""Builds a vertical thumbnail/cover: first scene image, dark gradient, big hook text, channel name."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

from .config import ROOT


def font(size: int, name: str = "Anton-Regular.ttf") -> ImageFont.FreeTypeFont:
    for candidate in (ROOT / "assets" / "fonts" / name, "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(str(candidate), size)
        except OSError:
            continue
    return ImageFont.load_default()


def _wrap(draw: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + ([cur] if cur else [])


def make_thumbnail(image: Path, hook_text: str, cfg: dict, out: Path) -> Path:
    w, h = cfg["video"]["width"], cfg["video"]["height"]
    img = Image.open(image).convert("RGB").resize((w, h))
    # TikTok's cover picker and profile grid show only the centre 3:4 of a 9:16 cover (y 240..1680 at 1920 px):
    # owner saw the main character cut at the bottom. Lift the art so its lower part (where characters stand)
    # lands inside that window, and keep the text and channel name inside it too.
    top = (h - w * 4 // 3) // 2 if cfg.get("thumbnail", {}).get("safe_3x4", True) else 0
    if top > 0 and not (cfg.get("thumbnail") or {}).get("already_lifted"):
        lifted = Image.new("RGB", (w, h))
        lifted.paste(img.crop((0, top, w, h)), (0, 0))
        lifted.paste(img.crop((0, h - 1, w, h)).resize((w, top)), (0, h - top))
        img = lifted
    t = cfg.get("thumbnail") or {}  # a look can change the font, the colours and how dark the art gets
    face, first, ink = t.get("font", "Anton-Regular.ttf"), tuple(t.get("colour", (255, 229, 0))), tuple(t.get("ink", (0, 0, 0)))
    img = ImageEnhance.Brightness(img).enhance(t.get("brightness", 0.75))
    shade = Image.new("L", (1, h))
    for y in range(h):  # darker at the top where the text sits
        shade.putpixel((0, y), int(t.get("shade", 200) * max(0.0, 1 - y / (h * 0.6))))
    img.paste(Image.new("RGB", (w, h), ink), (0, 0), shade.resize((w, h)))
    d = ImageDraw.Draw(img)
    size = 190 if not top else 150  # inside the 3:4 window the text must leave room for the characters
    while size > 90:
        f = font(size, face)
        lines = _wrap(d, hook_text, f, w - 140)
        if len(lines) <= (4 if not top else 3):
            break
        size -= 10
    name = cfg["channel"].get("name")
    if top and name:
        d.text((w // 2, top + 30), name.upper(), font=font(50, face), fill=(255, 255, 255), anchor="ma",
               stroke_width=4, stroke_fill=ink)
    y = 260 if not top else top + 110
    for i, line in enumerate(lines):
        colour = first if i % 2 == 0 else (255, 255, 255)
        d.text((w // 2, y), line, font=f, fill=colour, anchor="ma", stroke_width=10, stroke_fill=ink)
        y += int(size * 1.08)
    if name and not top:
        d.text((w // 2, h - 170), name.upper(), font=font(64), fill=(255, 255, 255), anchor="ma",
               stroke_width=5, stroke_fill=(0, 0, 0))
    img.save(out, "JPEG", quality=88)
    return out
