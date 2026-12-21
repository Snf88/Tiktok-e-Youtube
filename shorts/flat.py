"""Style B: flat 2D vector scenes animated frame by frame in Chromium.

A scene is an HTML file that defines `draw(t, T)` (t = seconds, T = scene length) and draws on a
W x H page (the picture band). `assets/flat/lib.js` holds shared pieces (people, sea, sky, labels).
Scenes live in `assets/flat/<video-slug>/scene_NN.html`; `thumb.html` (optional) is the thumbnail art.
Any failure returns None so the caller falls back to the illustrated picture.
"""
from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path

from .config import ROOT

FLAT = ROOT / "assets" / "flat"


def scene_dir(title_slug: str) -> Path | None:
    d = FLAT / title_slug
    return d if d.is_dir() else None


def ready_for(topic: str | None) -> Path | None:
    """A hand-made style-B video waiting for this queued topic (its script.json has the same "topic")."""
    import json
    if not topic or not FLAT.is_dir():
        return None
    for sj in sorted(FLAT.glob("*/script.json")):
        try:
            if json.loads(sj.read_text(encoding="utf-8")).get("topic", "").strip() == topic.strip():
                return sj.parent
        except Exception:
            continue
    return None


def _page(html: Path, w: int, h: int, words: list | None = None) -> str:
    font = base64.b64encode((ROOT / "assets/fonts/Anton-Regular.ttf").read_bytes()).decode()
    lib = (FLAT / "lib.js").read_text(encoding="utf-8") if (FLAT / "lib.js").exists() else ""
    story = html.parent / "story.js"  # optional pieces shared by one video's scenes (long videos)
    if story.exists():
        lib += "\n" + story.read_text(encoding="utf-8")
    head = (f"<style>@font-face{{font-family:Anton;src:url(data:font/ttf;base64,{font})}}"
            f"html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:#0b0d12}}</style>"
            f"<script>const W={w},H={h},WORDS={json.dumps(words or [])};{lib}</script>")
    body = html.read_text(encoding="utf-8")
    return body.replace("<head>", "<head>" + head, 1) if "<head>" in body else head + body


def render_scene(html: Path, seconds: float, cfg: dict, out: Path, words: list | None = None) -> Path | None:
    """MP4 (no audio) of the scene, sized to the picture band.

    `words` are the narration's word timings for this scene, [[text, start, end], ...] in scene seconds;
    the page sees them as WORDS, and lib.js `at("word")` returns when a word is spoken (sync labels to voice).
    """
    try:
        from playwright.sync_api import sync_playwright
        from .motion import _browser
        v = cfg["video"]
        w, h, fps = v["width"], v.get("image_height", v["height"]), v["fps"]
        frames = max(1, int(round(seconds * fps)))
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(fps),
                               "-i", "-", "-frames:v", str(frames), "-c:v", "libx264", "-preset", "veryfast",
                               "-crf", "18", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
        with sync_playwright() as p:
            b = _browser(p)
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.set_content(_page(html, w, h, words))
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(150)
            for f in range(frames):
                pg.evaluate(f"(typeof frame === 'function' ? frame : draw)({f / fps}, {seconds})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            b.close()
        ff.stdin.close()
        return out if ff.wait() == 0 and out.exists() else None
    except Exception as e:  # never lose a video because of style B
        print(f"  flat scene failed ({str(e)[:160]}); using the picture")
        return None


def still(html: Path, cfg: dict, out: Path, t: float = 2.0, size: tuple[int, int] = (1080, 1920)) -> Path | None:
    """One frame as a JPEG (thumbnail art)."""
    try:
        from playwright.sync_api import sync_playwright
        from .motion import _browser
        with sync_playwright() as p:
            b = _browser(p)
            pg = b.new_page(viewport={"width": size[0], "height": size[1]})
            pg.set_content(_page(html, *size))
            pg.evaluate("document.fonts.ready")
            pg.evaluate(f"draw({t}, {t + 1})")
            pg.screenshot(path=str(out), type="jpeg", quality=94)
            b.close()
        return out
    except Exception as e:
        print(f"  flat thumbnail failed ({str(e)[:160]})")
        return None
