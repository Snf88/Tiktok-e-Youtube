"""Contact sheet of a toon-look folder, no voice needed: python scripts/preview_toon.py <folder> [art ...]

Renders the scenes (or only the named ones) at four moments, plus the cover. Word times are estimated from the narration, so
labels appear roughly where the voice will say them. Writes /tmp/preview-<folder>.jpg. Used to catch layout problems early.
"""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

from shorts.config import load_config  # noqa: E402
from shorts.flat import _page, toon_scenes  # noqa: E402
from shorts.motion import _browser  # noqa: E402
from shorts.pipeline import merge  # noqa: E402


def guess_words(text: str, per_char: float = 0.068) -> list[list]:
    out, t = [], 0.1
    for w in text.split():
        d = max(.14, len(w) * per_char)
        out.append([w, round(t, 2), round(t + d, 2)])
        t += d + (.35 if w[-1] in ".?!:" else .03)
    return out


def sheet(folder: Path, only: list[str], width: int = 250) -> Path:
    sc = json.loads((folder / "script.json").read_text(encoding="utf-8"))
    cfg = merge(load_config(), sc.get("config_overrides") or {})
    scenes, cover = toon_scenes(sc, folder, cfg)
    rows = [(s, x["narration"]) for s, x in zip(scenes, sc["scenes"]) if not only or s.art in only]
    th, cols = width * 16 // 9, 8
    cells = []
    with sync_playwright() as p:
        b = _browser(p)
        for s, text in [*rows, (cover, "")]:
            words = guess_words(text) if text else []
            T = words[-1][2] + .15 if words else 1
            pg = b.new_page(viewport={"width": 1080, "height": 1920})
            pg.on("pageerror", lambda e, a=s.art: print(f"{a}: {e}"))
            pg.set_content(_page(s, 1080, 1920, words))
            pg.evaluate("document.fonts.ready")
            for k in ((.06, .35, .65, .95) if text else (1,)):
                pg.evaluate(f"draw({T * k}, {T})")
                cells.append(Image.open(io.BytesIO(pg.screenshot(type="jpeg", quality=85))).resize((width, th)))
            pg.close()
        b.close()
    out = Image.new("RGB", (width * cols, th * -(-len(cells) // cols)), "#222")
    for i, im in enumerate(cells):
        out.paste(im, (i % cols * width, i // cols * th))
    dest = Path(f"/tmp/preview-{folder.name}.jpg")
    out.save(dest, quality=88)
    return dest


if __name__ == "__main__":
    print(sheet(Path(sys.argv[1]), sys.argv[2:]))
