"""Long horizontal videos (16:9, ~10 min) for the weekly YouTube upload (owner, 21 Dec 2026).

Reuses the Shorts parts: TTS with word timings, Cloudflare images, 2.5D parallax animation, motion-graphic
stamps, ASS captions and the ffmpeg assembly. Differences: full-frame 1920x1080 pictures (captions sit low on the
picture, like the owner's reference video), a 3D-cartoon look for the images, and a per-video image cache in a
GitHub release, so a 72-scene video can be drawn over two days of the free Cloudflare quota (10,000 neurons/day).

Usage: python -m shorts.longform assets/long/<slug> [--limit N] [--send] [--release TAG]"""
from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import subprocess
from pathlib import Path

from .config import ROOT, load_config
from .tts import Word

STYLE = ("3D animated feature film still, stylized cartoon characters with big expressive eyes and soft rounded "
         "shapes, warm cinematic lighting, shallow depth of field with a softly blurred background, rich textures, "
         "wide 16:9 composition, no text, no letters, no watermark")


def long_config(cfg: dict) -> dict:
    c = copy.deepcopy(cfg)
    v = c["video"]
    v.update({"width": 1920, "height": 1080, "image_height": 1080, "top_band": 0, "fps": 24, "dust": 30,
              "animation": "parallax", "scene_gap": 0.5, "graphic_seconds": 2.6, "sfx_volume": 0,
              "music_dir": "assets/music-lib", "music_file": "referencia-simao.mp3", "music_volume": 0.16,
              "music_duck": True})
    c["subtitles"].update({"size": 68, "words_per_chunk": 6, "uppercase": False, "margin_v": 54,
                           "title_seconds": 0, "brand": False})
    c["voice"] = {**c["voice"], "engine": "edge", "name": "en-US-BrianMultilingualNeural", "rate": "+0%",
                  "pitch": "+0Hz"}
    c["images"] = {**c["images"], "style_prefix": "", "style_suffix": STYLE,
                   "providers": ["cloudflare", "pollinations", "placeholder"],
                   "request_size": [1344, 768]}
    c["_title"] = "long"
    return c


def _gh(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", *args], capture_output=True, text=True)


def _cached_images(tag: str, dest: Path) -> set[str]:
    """Downloads earlier images of this video from its release; returns the names it got."""
    if not tag or not os.environ.get("GH_TOKEN"):
        return set()
    _gh("release", "download", tag, "--pattern", "img_*.jpg", "--dir", str(dest), "--clobber")
    return {p.name for p in dest.glob("img_*.jpg")}


def _keep_images(tag: str, files: list[Path]) -> None:
    if not tag or not files or not os.environ.get("GH_TOKEN"):
        return
    if _gh("release", "view", tag).returncode != 0:
        _gh("release", "create", tag, "--prerelease", "--title", f"Long video images ({tag})",
            "--notes", "Image cache for a long video; safe to delete after it is published.")
    _gh("release", "upload", tag, "--clobber", *map(str, files))


def _image(scene: dict, cfg: dict, out: Path, index: int, fetch) -> str:
    """Cloudflare first, then Cloudflare again with another seed and a shorter prompt (it sometimes flags a
    harmless prompt), and only then the other providers, which draw in a different style."""
    only_cf = {**cfg, "images": {**cfg["images"], "providers": ["cloudflare"]}}
    tries = [scene, {**scene, "_seed": 7919 + index, "image_prompt": scene["image_prompt"].split(",")[0]}]
    for s in tries:
        try:
            return fetch(s, only_cf, out, index)
        except RuntimeError:
            pass
    if _QUOTA_HIT:  # free daily quota used up: stop, keep what was drawn, run again after 00:00 UTC
        raise QuotaExhausted(f"Cloudflare daily quota reached at scene {index + 1}")
    return fetch(scene, cfg, out, index)


class QuotaExhausted(RuntimeError):
    pass


_QUOTA_HIT = False


def _watch_quota() -> None:
    """Notices Cloudflare's 'daily free allocation' error in the image module's log lines."""
    import builtins
    from . import images
    real = builtins.print

    def spy(*a, **k):
        global _QUOTA_HIT
        msg = " ".join(map(str, a)).lower()
        if "cloudflare" in msg and any(w in msg for w in ("allocation", "neuron", " 429", "4006", "quota")):
            _QUOTA_HIT = True
        real(*a, **k)
    images.print = spy


def make(folder: Path, limit: int | None, send: bool, tag: str, out_dir: Path, redo: list[int] | None = None) -> Path:
    from .images import fetch_image
    from .render import render
    from .subtitles import build_ass
    from .tts import synthesize

    cfg = long_config(load_config())
    spec = json.loads((folder / "scenes.json").read_text())
    scenes = spec["scenes"][:limit] if limit else spec["scenes"]
    work = out_dir / "work"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    _watch_quota()
    have = _cached_images(tag, work) - {f"img_{i:02d}.jpg" for i in (redo or [])}  # redo = draw again
    new_images, built, words, t = [], [], [], 0.0
    gap = cfg["video"]["scene_gap"]
    for i, s in enumerate(scenes):
        audio = work / f"voice_{i:02d}.mp3"
        secs, w = synthesize(s["narration"], cfg, audio)
        img = work / f"img_{i:02d}.jpg"
        if img.name not in have:
            try:
                print(f"scene {i + 1}/{len(scenes)}: image from {_image(s, cfg, img, i, fetch_image)}")
            except QuotaExhausted as e:
                _keep_images(tag, new_images)
                raise SystemExit(f"{e}; kept {len(new_images)} new images, run again after 00:00 UTC")
            new_images.append(img)
            if len(new_images) % 10 == 0:
                _keep_images(tag, new_images[-10:])  # save as we go
        seconds = secs + gap
        words += [Word(x.start + t, x.end + t, x.text) for x in w]
        built.append({"image": img, "audio": audio, "seconds": seconds, "graphic": s.get("graphic")})
        t += seconds
    _keep_images(tag, new_images[len(new_images) // 10 * 10:])
    ass = work / "captions.ass"
    ass.write_text(build_ass(words, cfg, None))
    out = out_dir / "final.mp4"
    render(built, ass, cfg, work, out)
    print(f"done: {out} ({t / 60:.1f} min, {len(built)} scenes, {len(new_images)} new images)")
    if send:
        from . import notify
        if notify.configured():
            part = f"primeiros {len(built)} cenas, {t:.0f} s" if limit else f"vídeo completo, {t / 60:.1f} min"
            notify.send_video(str(out), f"Vídeo longo de Natal (teste, {part}): {spec['title']}",
                              name="video-longo-teste.mp4")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--release", default="")
    ap.add_argument("--out", default="output/long")
    ap.add_argument("--redo", default="", help="scene numbers (from 0) whose image is drawn again, e.g. 3,8")
    a = ap.parse_args()
    make(ROOT / a.folder, a.limit or None, a.send, a.release, ROOT / a.out,
         [int(x) for x in a.redo.split(",") if x.strip()])


if __name__ == "__main__":
    main()
