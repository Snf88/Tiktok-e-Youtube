"""Builds a vertical thumbnail/cover: first scene image, dark gradient, big hook text, channel name."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

from .config import ROOT


def font(size: int) -> ImageFont.FreeTypeFont:
    for candidate in (ROOT / "assets" / "fonts" / "Anton-Regular.ttf", "DejaVuSans-Bold.ttf"):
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
    img = ImageEnhance.Brightness(img).enhance(0.75)
    shade = Image.new("L", (1, h))
    for y in range(h):  # darker at the top where the text sits
        shade.putpixel((0, y), int(200 * max(0.0, 1 - y / (h * 0.6))))
    img.paste(Image.new("RGB", (w, h), (0, 0, 0)), (0, 0), shade.resize((w, h)))
    d = ImageDraw.Draw(img)
    size = 190
    while size > 90:
        f = font(size)
        lines = _wrap(d, hook_text, f, w - 140)
        if len(lines) <= 4:
            break
        size -= 10
    y = 260
    for i, line in enumerate(lines):
        colour = (255, 229, 0) if i % 2 == 0 else (255, 255, 255)
        d.text((w // 2, y), line, font=f, fill=colour, anchor="ma", stroke_width=10, stroke_fill=(0, 0, 0))
        y += int(size * 1.08)
    name = cfg["channel"].get("name")
    if name:
        d.text((w // 2, h - 170), name.upper(), font=font(64), fill=(255, 255, 255), anchor="ma",
               stroke_width=5, stroke_fill=(0, 0, 0))
    img.save(out, "JPEG", quality=88)
    return out
