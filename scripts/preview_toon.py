"""Contact sheet of a toon-look folder, no voice needed: python scripts/preview_toon.py <folder> [art ...]

Renders the scenes (or only the named ones) at four moments, plus the cover. Word times are estimated from the narration, so
labels appear roughly where the voice will say them. Writes /tmp/preview-<folder>.jpg. Used to catch layout problems early.
"""
from __future__ import annotations

import io
import json
import sys
from concurrent.futures import ProcessPoolExecutor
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


def _shots(job: tuple) -> list:
    """Four moments of one scene (the cover: one)."""
    s, text, W, H, width, th = job
    words = guess_words(text) if text else []
    T = words[-1][2] + .15 if words else 1
    with sync_playwright() as p:
        b = _browser(p)
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.on("pageerror", lambda e: print(f"{s.art}: {e}", flush=True))
        pg.set_content(_page(s, W, H, words))
        pg.evaluate("document.fonts.ready")
        out = []
        for k in ((.06, .35, .65, .95) if text else (1,)):
            try:
                pg.evaluate(f"draw({T * k}, {T})")
            except Exception as e:   # one broken scene must not hide the others
                print(f"{s.art}: {str(e).splitlines()[0]}", flush=True)
            out.append(Image.open(io.BytesIO(pg.screenshot(type="jpeg", quality=85))).resize((width, th)))
        b.close()
    return out


def sheet(folder: Path, only: list[str], width: int = 0) -> None:
    sc = json.loads((folder / "script.json").read_text(encoding="utf-8"))
    cfg = merge(load_config(), sc.get("config_overrides") or {})
    scenes, cover = toon_scenes(sc, folder, cfg)
    rows = [(s, x["narration"]) for s, x in zip(scenes, sc["scenes"]) if not only or s.art in only]
    W, H = (1920, 1080) if sc.get("format") == "long" else (1080, 1920)
    width = width or (480 if W > H else 250)
    th, cols = width * H // W, 4 if W > H else 8
    rows = [*rows, (cover, "")] if not only or "thumb" in only else rows
    with ProcessPoolExecutor(4) as ex:
        cells = [im for ims in ex.map(_shots, [(s, text, W, H, width, th) for s, text in rows]) for im in ims]
    # a long video has 50 or more scenes: 10 per sheet, numbered
    per = cols * 10 if W > H else len(cells)
    for n in range(0, len(cells), per):
        part = cells[n:n + per]
        out = Image.new("RGB", (width * cols, th * -(-len(part) // cols)), "#222")
        for i, im in enumerate(part):
            out.paste(im, (i % cols * width, i // cols * th))
        dest = Path(f"/tmp/preview-{folder.name}{f'-{n // per}' if per < len(cells) else ''}.jpg")
        out.save(dest, quality=88)
        print(dest)


if __name__ == "__main__":
    sheet(Path(sys.argv[1]), sys.argv[2:])
