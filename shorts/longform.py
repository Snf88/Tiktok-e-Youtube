"""Long horizontal videos (16:9, ~10 min) for the weekly YouTube upload (owner, 21 Dec 2026).

Reuses the Shorts parts: TTS with word timings, Cloudflare images, 2.5D parallax animation, motion-graphic
stamps, ASS captions and the ffmpeg assembly. Differences: full-frame 1920x1080 pictures (captions sit low on the
picture, like the owner's reference video), a 3D-cartoon look for the images, and a per-video image cache in a
GitHub release, so a 72-scene video can be drawn over two days of the free Cloudflare quota (10,000 neurons/day).

Style B (owner, 21 Dec 2026: "Estilo B animado", "vamos manter fiel ao nosso estilo"): when the folder has
`flat/scene_NN.html`, those hand-made flat 2D scenes are filmed in Chromium instead of drawing pictures (no image
quota is used), several scenes at a time, with `flat/story.js` holding the pieces they share.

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
    c["subtitles"].update({"size": 82, "words_per_chunk": 5, "uppercase": False, "margin_v": 54,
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


def _film(job: tuple) -> str:
    """One flat scene to an .mp4 (runs in a worker process)."""
    from .flat import render_scene
    html, seconds, cfg, out, words = job
    return str(render_scene(Path(html), seconds, cfg, Path(out), words) or "")


def _film_all(jobs: list[tuple]) -> dict[int, Path]:
    from concurrent.futures import ProcessPoolExecutor
    n = max(1, min(4, (os.cpu_count() or 2)))
    with ProcessPoolExecutor(n) as ex:
        done = list(ex.map(_film, [j[1:] for j in jobs]))
    return {j[0]: Path(d) for j, d in zip(jobs, done) if d}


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
    flat_dir = folder / "flat"
    flat = flat_dir.is_dir() and (flat_dir / "scene_00.html").exists()
    if flat:  # style B: no pictures needed, a plain frame stands in for the render's image input
        blank = work / "blank.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=0x0b0d12:s=1920x1080",
                        "-frames:v", "1", str(blank)], check=True)
        have = set()
    else:
        have = _cached_images(tag, work) - {f"img_{i:02d}.jpg" for i in (redo or [])}  # redo = draw again
    new_images, built, words, t, jobs = [], [], [], 0.0, []
    gap = cfg["video"]["scene_gap"]
    for i, s in enumerate(scenes):
        audio = work / f"voice_{i:02d}.mp3"
        secs, w = synthesize(s["narration"], cfg, audio)
        img = work / f"img_{i:02d}.jpg"
        html = flat_dir / f"scene_{i:02d}.html"
        if flat and html.exists():
            jobs.append((i, str(html), secs + gap, cfg, str(work / f"flat_{i:02d}.mp4"),
                         [[x.text, x.start, x.end] for x in w]))
            img = blank
        elif img.name not in have:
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
        built.append({"image": img, "audio": audio, "seconds": seconds,
                      "graphic": None if flat and html.exists() else s.get("graphic")})
        t += seconds
    if jobs:
        print(f"filming {len(jobs)} flat scenes ({t / 60:.1f} min of video)")
        for i, clip in _film_all(jobs).items():
            built[i]["flat"] = clip
        missing = [j[0] for j in jobs if "flat" not in built[j[0]]]
        if missing:
            print(f"  scenes {missing} failed to film; they fall back to the plain frame")
    if new_images:
        _keep_images(tag, new_images[len(new_images) // 10 * 10:])
    ass = work / "captions.ass"
    ass.write_text(build_ass(words, cfg, None))
    out = out_dir / "final.mp4"
    render(built, ass, cfg, work, out)
    print(f"done: {out} ({t / 60:.1f} min, {len(built)} scenes, {len(new_images)} new images)")
    thumb = out_dir / "thumbnail.jpg"
    if flat and (flat_dir / "thumb.html").exists():
        from .flat import still
        still(flat_dir / "thumb.html", cfg, thumb, 2.0, (1920, 1080))
    if send:
        part = f"teste, primeiras {len(built)} cenas, {t:.0f} s" if limit else f"vídeo completo, {t / 60:.1f} min"
        _send(out, thumb, f"Vídeo longo de Natal ({part}): {spec['title']}", tag, full=not limit)
    return out


TELEGRAM_MAX = 48 * 1024 * 1024  # bots can send files up to 50 MB


def _send(video: Path, thumb: Path, caption: str, tag: str, full: bool) -> None:
    """Video (a smaller 720p copy when it is over Telegram's limit), the cover, and the full-quality link."""
    from . import notify
    if not notify.configured():
        return
    send = video
    if video.stat().st_size > TELEGRAM_MAX:
        send = video.with_name("telegram.mp4")
        secs = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                     str(video)], capture_output=True, text=True).stdout or 600)
        kbps = int(TELEGRAM_MAX * 8 / 1024 * .92 / secs) - 128  # leave room for the audio
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", "scale=1280:-2", "-c:v", "libx264",
                        "-preset", "veryfast", "-b:v", f"{kbps}k", "-maxrate", f"{kbps}k", "-bufsize", f"{2 * kbps}k",
                        "-c:a", "aac", "-b:a", "128k", str(send)], check=True)
    notify.send_video(str(send), caption, name="video-longo-natal.mp4" if full else "video-longo-teste.mp4")
    if full and thumb.exists():
        notify.send_photo(str(thumb), "Capa do vídeo longo (16:9, 1920x1080)")
    if full and tag and os.environ.get("GITHUB_REPOSITORY"):
        notify.send_text("Versão em alta qualidade (1920x1080) para descarregar: https://github.com/"
                         f"{os.environ['GITHUB_REPOSITORY']}/releases/download/{tag}/final.mp4")


def publish_existing(folder: Path, tag: str, out_dir: Path, at: str) -> str:
    """Uploads the video kept in the release to YouTube, scheduled: private now, public at `at` (UTC, ISO 8601).
    Title, description and tags come from the folder's youtube.json; the 16:9 cover is set as the thumbnail."""
    from . import notify, youtube
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in ("final.mp4", "thumbnail.jpg"):
        _gh("release", "download", tag, "--pattern", name, "--dir", str(out_dir), "--clobber")
    meta = json.loads((folder / "youtube.json").read_text(encoding="utf-8"))
    meta = {"title": meta["title"], "full_description": meta["description"], "tags": meta["tags"], "publish_at": at,
            "thumbnail": str(out_dir / "thumbnail.jpg") if (out_dir / "thumbnail.jpg").exists() else None}
    vid = youtube.upload(str(out_dir / "final.mp4"), meta, load_config())
    print(f"youtube: https://youtu.be/{vid} scheduled for {at} (thumbnail set: {meta.get('youtube_thumbnail')})")
    if notify.configured():
        notify.send_text(f"Vídeo longo de Natal agendado no YouTube: fica público a {at[:10]} às {at[11:16]} (Lisboa).\n"
                         f"https://youtu.be/{vid}" + ("" if meta.get("youtube_thumbnail") else
                                                      "\nA capa não entrou: põe-na no YouTube Studio."))
    return vid


def send_existing(folder: Path, tag: str, out_dir: Path) -> None:
    """Sends the video already kept in the release (no new render)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in ("final.mp4", "thumbnail.jpg"):
        _gh("release", "download", tag, "--pattern", name, "--dir", str(out_dir), "--clobber")
    spec = json.loads((folder / "scenes.json").read_text())
    _send(out_dir / "final.mp4", out_dir / "thumbnail.jpg", f"Vídeo longo de Natal (vídeo completo): {spec['title']}",
          tag, full=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--release", default="")
    ap.add_argument("--out", default="output/long")
    ap.add_argument("--redo", default="", help="scene numbers (from 0) whose image is drawn again, e.g. 3,8")
    ap.add_argument("--youtube-at", default="", help="upload the kept video to YouTube, public at this UTC time")
    ap.add_argument("--send-existing", action="store_true", help="send the video already in the release")
    a = ap.parse_args()
    if a.youtube_at:
        publish_existing(ROOT / a.folder, a.release, ROOT / a.out, a.youtube_at)
        return
    if a.send_existing:
        return send_existing(ROOT / a.folder, a.release, ROOT / a.out)
    make(ROOT / a.folder, a.limit or None, a.send, a.release, ROOT / a.out,
         [int(x) for x in a.redo.split(",") if x.strip()])


if __name__ == "__main__":
    main()
