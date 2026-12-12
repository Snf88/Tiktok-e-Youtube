"""Generates logo concepts with Cloudflare Workers AI (FLUX, free) and sends them to the owner's Telegram.

    python scripts/ai_logos.py            -> branding/concepts/concept-N.png (+ Telegram if configured)
The icon is AI-made; the channel name is typeset with Pillow so the lettering is always clean."""
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shorts import images, notify  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "branding" / "concepts"
NAME = "LOST LEDGER"

BASE = ("modern minimal logo icon for a YouTube Shorts channel about history mysteries, flat vector, bold simple "
        "shapes, centered on plain background, high contrast, app icon style, no text, no letters, no words")
CONCEPTS = [
    ("Livro com buraco de fechadura brilhante", "an open old book whose pages form a glowing keyhole, gold on deep navy, subtle gradient"),
    ("Olho misterioso numa ampulheta", "a stylized hourglass with a mysterious eye inside, neon cyan and gold on black, sleek"),
    ("Pergaminho com lupa", "a rolled ancient scroll with a magnifying glass, vibrant orange and teal, playful modern mascot-like"),
    ("Bússola-relógio antiga", "a vintage compass merged with a clock face pointing to a question mark shape, emerald and gold, premium badge"),
]


def font(size):
    for f in (ROOT / "assets" / "fonts" / "Anton-Regular.ttf",):
        try:
            return ImageFont.truetype(str(f), size)
        except OSError:
            pass
    return ImageFont.load_default()


def compose(icon: Image.Image, label: str) -> Image.Image:
    """Preview card: icon on top, channel name below (how it looks as profile + wordmark)."""
    card = Image.new("RGB", (1080, 1350), (12, 13, 18))
    icon = icon.convert("RGB").resize((900, 900))
    mask = Image.new("L", (900, 900), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 899, 899], fill=255)  # circular crop = how YouTube/TikTok show it
    card.paste(icon, (90, 60), mask)
    d = ImageDraw.Draw(card)
    d.text((540, 1090), NAME, font=font(150), fill=(255, 255, 255), anchor="mm")
    d.text((540, 1240), label, font=font(48), fill=(200, 200, 200), anchor="mm")
    return card


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, (label, idea) in enumerate(CONCEPTS, 1):
        try:
            data = images._cloudflare(f"{idea}, {BASE}", 1024, 1024, 1000 + i)
        except Exception as e:
            print(f"concept {i} failed: {e}")
            continue
        icon = Image.open(io.BytesIO(data))
        icon.save(OUT / f"concept-{i}-icon.png")
        card = compose(icon, f"{i}. {label}")
        card.save(OUT / f"concept-{i}.png")
        print(f"concept {i} ok")
        if notify.configured():
            notify.send_photo(str(OUT / f"concept-{i}.png"), f"Logótipo {i}: {label}")
    if notify.configured():
        notify.send_text("Qual preferes? Responde com o número (ex.: 2) ou diz o que mudar.")


if __name__ == "__main__":
    main()
