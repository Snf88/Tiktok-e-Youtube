"""Same scene in two art styles (current illustrated vs flat 2D vector), sent to the owner's Telegram so he can
choose. Run by .github/workflows/style-samples.yml. Images are also saved to branding/style-samples/."""
from __future__ import annotations

import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image, ImageDraw  # noqa: E402

from shorts import notify  # noqa: E402
from shorts.config import load_config  # noqa: E402
from shorts.images import _cloudflare, _pollinations  # noqa: E402
from shorts.thumbnail import font  # noqa: E402

SCENES = [
    "two sailors on the deck of an old 1940s cargo ship at night, one pointing at a glowing radio room door, "
    "calm dark sea, lanterns",
    "a First World War soldier in a trench looking up at a giant tank emerging from smoke",
]
FLAT = ("flat 2D vector illustration, simple geometric shapes, minimal shading, clean thick outlines, limited muted "
        "palette of olive, sand, navy and orange, simple cartoon characters with round heads and dot eyes, "
        "explainer animation style, ")
FLAT_SUFFIX = "vertical 4:5 composition, subject centred, no text, no letters, no watermark, not 3D, not photographic"


def main() -> int:
    cfg = load_config()
    im = cfg["images"]
    styles = [("A - estilo atual (ilustrado)", im["style_prefix"].strip() + " ", ", " + im["style_suffix"].strip()),
              ("B - 2D plano (vetor)", FLAT, ", " + FLAT_SUFFIX)]
    out = Path("branding/style-samples")
    out.mkdir(parents=True, exist_ok=True)
    pairs = []
    for si, scene in enumerate(SCENES):
        row = []
        for label, pre, suf in styles:
            try:
                data = _cloudflare(pre + scene + suf, 768, 960, 4242 + si)
            except Exception as e:  # e.g. daily free neurons used up: fall back to Pollinations
                print(f"cloudflare failed ({str(e)[:80]}); trying pollinations")
                data = _pollinations(pre + scene + suf, 768, 960, 4242 + si)
            img = Image.open(io.BytesIO(data)).convert("RGB").resize((768, 960))
            name = f"{si + 1}{label[0]}.jpg"
            img.save(out / name, quality=90)
            row.append((label, img))
        pairs.append(row)
    for si, row in enumerate(pairs):  # side-by-side sheet per scene
        sheet = Image.new("RGB", (768 * 2 + 30, 960 + 110), (14, 26, 43))
        d = ImageDraw.Draw(sheet)
        for i, (label, img) in enumerate(row):
            sheet.paste(img, (i * (768 + 30), 110))
            d.text((i * (768 + 30) + 20, 25), label, font=font(56), fill=(242, 182, 50))
        path = out / f"comparar-cena-{si + 1}.jpg"
        sheet.save(path, quality=90)
    if notify.configured():
        notify.send_text("🎨 Estilo A (atual) vs B (2D plano). Mesmas cenas, só muda o estilo. Responde A ou B.")
        for si in range(len(pairs)):
            notify.send_photo(str(out / f"comparar-cena-{si + 1}.jpg"), f"Cena {si + 1}: A à esquerda, B à direita")
    return 0


if __name__ == "__main__":
    sys.exit(main())
