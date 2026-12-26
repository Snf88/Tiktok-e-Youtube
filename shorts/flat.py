"""Style B: flat 2D vector scenes animated frame by frame in Chromium.

A scene is an HTML file that defines `draw(t, T)` (t = seconds, T = scene length) and draws on a
W x H page (the picture band). `assets/flat/lib.js` holds shared pieces (people, sea, sky, labels).
Scenes live in `assets/flat/<video-slug>/scene_NN.html`; `thumb.html` (optional) is the thumbnail art.
Any failure returns None so the caller falls back to the illustrated picture.

The "toon" look (owner's choice, 24 Dec 2026; script.json "look": "toon") is full-screen. One `art.js` per story holds every
drawing as `SC.<name>`, and each scene of script.json names the one it uses ("art": "race"). The pt-BR folder has no drawings:
its "source" is the English folder, so one set of drawings serves both videos. Shared pieces: `assets/toon/lib.js`.
"""
from __future__ import annotations

import base64
import json
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .config import ROOT

TOON = ROOT / "assets" / "toon"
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


@dataclass
class Toon:
    """One scene (or the cover, art "thumb") of a toon-look video."""
    folder: Path      # where art.js and clip.png are
    art: str
    locale: str = "en"
    series: str = ""  # badge at the top, e.g. "HISTÓRIAS ABSURDAS #11"
    brand: str = ""
    images: tuple = ()  # files of <folder>/img this scene shows (IMG in the page)


def toon_scenes(sc: dict, folder: Path | None, cfg: dict) -> tuple[list[Toon], Toon] | None:
    """(one Toon per scene, the cover) of a script with "look": "toon", or None."""
    if sc.get("look") != "toon":
        return None
    src = ROOT / sc["source"] if sc.get("source") else folder
    if not src or not (src / "art.js").exists():
        raise FileNotFoundError(f"toon look without art.js in {src}")
    ch = cfg["channel"]
    tt = str(sc.get("slot") or "").upper().startswith("TT") and sc.get("order")
    common = {"folder": src, "locale": ch.get("language", "en"), "brand": ch.get("name", "").upper()}
    series = f"HISTÓRIAS ABSURDAS #{sc['order']}" if tt else ""
    return ([Toon(art=s["art"], series=series, images=tuple(s.get("img") or ()), **common) for s in sc["scenes"]],
            Toon(art="thumb", images=tuple(sc.get("thumb_img") or ()), **common))


def _b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def _toon_page(s: Toon, w: int, h: int, words: list | None = None) -> str:
    fonts = ROOT / "assets" / "fonts"
    clip = s.folder / "clip.png"
    cw, ch, uri = 1000, 530, ""
    if clip.exists():
        from PIL import Image
        cw, ch = Image.open(clip).size
        uri = f"data:image/png;base64,{_b64(clip)}"
    faces = "".join(f"@font-face{{font-family:{n};src:url(data:font/ttf;base64,{_b64(fonts / f)})}}"
                    for n, f in (("Fat", "AbrilFatface-Regular.ttf"), ("FellI", "IMFellEnglish-Italic.ttf")))
    imgs = {}
    for name in s.images:
        from PIL import Image
        f = s.folder / "img" / name
        kind = "png" if f.suffix == ".png" else "jpeg"
        imgs[f.stem] = [f"data:image/{kind};base64,{_b64(f)}", *Image.open(f).size]
    consts = "".join(f"const {k}={json.dumps(v)};" for k, v in {
        "W": w, "H": h, "WORDS": words or [], "ART": s.art, "LOCALE": s.locale, "SERIES": s.series, "BRAND": s.brand,
        "IMG": imgs, "CLIP": uri, "CW": cw, "CH": ch}.items())
    js = (TOON / "lib.js").read_text(encoding="utf-8") + "\n" + (s.folder / "art.js").read_text(encoding="utf-8")
    return (f"<!doctype html><html><head><meta charset=utf-8><style>{faces}html,body{{margin:0;background:#123;overflow:hidden}}"
            f"#root,#grain{{position:absolute;left:0;top:0;width:{w}px;height:{h}px}}#grain{{background:"
            f"url(data:image/png;base64,{_b64(TOON / 'grain.png')});mix-blend-mode:soft-light;opacity:.55}}</style></head><body>"
            "<div id=root></div><div id=grain></div>"
            + "".join(f"<span style='font-family:{n};position:absolute;left:-999px'>a</span>" for n in ("Fat", "FellI"))
            + f"<script>{consts}{js}</script></body></html>")


def _page(html: Path | Toon, w: int, h: int, words: list | None = None) -> str:
    if isinstance(html, Toon):
        return _toon_page(html, w, h, words)
    font = base64.b64encode((ROOT / "assets/fonts/Anton-Regular.ttf").read_bytes()).decode()
    lib = (FLAT / "lib.js").read_text(encoding="utf-8") if (FLAT / "lib.js").exists() else ""
    head = (f"<style>@font-face{{font-family:Anton;src:url(data:font/ttf;base64,{font})}}"
            f"html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:#0b0d12}}</style>"
            f"<script>const W={w},H={h},WORDS={json.dumps(words or [])};{lib}</script>")
    body = html.read_text(encoding="utf-8")
    return body.replace("<head>", "<head>" + head, 1) if "<head>" in body else head + body


def render_scene(html: Path | Toon, seconds: float, cfg: dict, out: Path, words: list | None = None) -> Path | None:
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
            # a toon page is always filmed with draw(): an art.js may have a helper of its own called frame
            call = "draw" if isinstance(html, Toon) else "(typeof frame === 'function' ? frame : draw)"
            for f in range(frames):
                pg.evaluate(f"{call}({f / fps}, {seconds})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            b.close()
        ff.stdin.close()
        return out if ff.wait() == 0 and out.exists() else None
    except Exception as e:  # never lose a video because of style B
        print(f"  flat scene failed ({str(e)[:160]}); using the picture")
        if isinstance(html, Toon):
            raise  # there is no picture to fall back to: an empty background must never be published
        return None


def still(html: Path | Toon, cfg: dict, out: Path, t: float = 2.0, size: tuple[int, int] = (1080, 1920)) -> Path | None:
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
