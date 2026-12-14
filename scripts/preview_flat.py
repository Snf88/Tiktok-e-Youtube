"""Contact sheet of a style-B folder, no voice needed: python scripts/preview_flat.py assets/flat/<slug> [seconds]

Renders each scene at four moments (labels use their fallback times, since there are no word timings) plus the
thumbnail, and writes /tmp/preview-<slug>.png at small size. Used to catch layout problems before a review run.
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

from shorts.flat import _page  # noqa: E402


def sheet(folder: Path, seconds: float = 6.0, width: int = 220) -> Path:
    scenes = sorted(folder.glob("scene_*.html"))
    moments = [0.4, seconds * .35, seconds * .65, seconds * .95]
    w, h = 1080, 1350
    th = int(width * h / w)
    out = Image.new("RGB", (width * (len(moments) + 1), th * len(scenes)), "#222")
    with sync_playwright() as p:
        import os
        exe = os.environ.get("CHROMIUM_PATH") or ("/opt/pw-browsers/chromium" if Path("/opt/pw-browsers/chromium").is_file() else None)
        b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        for r, html in enumerate(scenes):
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.set_content(_page(html, w, h))
            pg.evaluate("document.fonts.ready")
            for c, t in enumerate(moments):
                pg.evaluate(f"(typeof frame === 'function' ? frame : draw)({t}, {seconds})")
                im = Image.open(io.BytesIO(pg.screenshot(type="jpeg", quality=80))).resize((width, th))
                out.paste(im, (c * width, r * th))
            pg.close()
        if (folder / "thumb.html").exists():
            pg = b.new_page(viewport={"width": w, "height": 1920})
            pg.set_content(_page(folder / "thumb.html", w, 1920))
            pg.evaluate("document.fonts.ready")
            pg.evaluate("draw(1, 1)")
            im = Image.open(io.BytesIO(pg.screenshot(type="jpeg", quality=80)))
            im = im.resize((width, int(width * 1920 / w)))
            out.paste(im.crop((0, 0, width, min(im.height, out.height))), (len(moments) * width, 0))
        b.close()
    dest = Path(f"/tmp/preview-{folder.name}.png")
    out.save(dest)
    return dest


if __name__ == "__main__":
    print(sheet(Path(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 6.0))
