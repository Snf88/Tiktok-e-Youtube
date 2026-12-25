"""The weekly long video for YouTube (16:9, about 7 minutes, public on Sundays at 15:00 Lisbon; owner, 25 Dec 2026).

A folder assets/long/<slug>/ has the same parts as a toon Short (docs/format.md): script.json ("look": "toon",
"format": "long"), art.js and img/ with the real pages and photos. A scene can start a chapter ("chapter": "name").

    python -m shorts.longform make <folder> [--limit N] [--only a,b]   film it, keep it in the release long-<slug>
    python -m shorts.longform send <folder>                        send the kept video to Telegram again
    python -m shorts.longform schedule <folder> <UTC time>         YouTube: private now, public at that time
    python -m shorts.longform today                                Sunday's scheduled run

Earlier long video (style B, Dijon 1951): branch claude/project-thread-ka4tuw.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from .config import ROOT, load_config
from .tts import Word

TELEGRAM_MB = 48


def load(folder: Path) -> tuple[dict, dict]:
    """(script, settings) of a long video."""
    from .pipeline import merge
    sc = json.loads((folder / "script.json").read_text(encoding="utf-8"))
    cfg = copy.deepcopy(load_config())
    cfg = merge(cfg, (cfg.get("looks") or {}).get(sc.get("look") or "", {}))
    cfg = merge(merge(cfg, cfg.get("long") or {}), sc.get("config_overrides") or {})
    cfg["_title"] = sc["title"]
    return sc, cfg


def chapters(scenes: list[dict], seconds: list[float]) -> str:
    """'0:00 Name' lines for the description. YouTube needs the first at 0:00, three or more, 10 s or longer each."""
    rows, t = [], 0.0
    for s, d in zip(scenes, seconds):
        if s.get("chapter"):
            rows.append(f"{int(t) // 60}:{int(t) % 60:02d} {s['chapter']}")
        t += d
    return "\n".join(rows) if len(rows) >= 3 and rows[0].startswith("0:00") else ""


def music_bed(tracks: list[str], folder: Path, total: float, out: Path) -> Path:
    """The tracks one after the other, with 3 s crossfades, repeated until the video ends."""
    from .media import duration, run
    seq, t = [], 0.0
    while t < total + 5:
        f = folder / tracks[len(seq) % len(tracks)]
        seq.append(f)
        t += duration(f) - 3
    if len(seq) == 1:
        return seq[0]
    ins = sum((["-i", str(f)] for f in seq), [])
    steps, last = [], "[0:a]"
    for i in range(1, len(seq)):
        steps.append(f"{last}[{i}:a]acrossfade=d=3[x{i}]")
        last = f"[x{i}]"
    run(["ffmpeg", "-y", *ins, "-filter_complex", ";".join(steps), "-map", last, "-t", f"{total + 1:.1f}", str(out)])
    return out


def loud(src: Path, out: Path, target: float = -15) -> None:
    """The mix at YouTube's level (it turns loud videos down but never quiet ones up); the picture is copied."""
    from .media import run
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-vn", "-af", f"loudnorm=I={target}:TP=-1.5:print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    run(["ffmpeg", "-y", "-i", str(src), "-c:v", "copy", "-af",
         f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
         f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
         "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])


def _film(job: tuple) -> str:
    from .flat import render_scene
    scene, seconds, cfg, out, words = job
    return str(render_scene(scene, seconds, cfg, Path(out), words))


def make(folder: Path, out_dir: Path, limit: int = 0, only: tuple = ()) -> dict:
    """`only`: scenes (art names) to film again after a fix; the others come from the last run in the same folder."""
    from concurrent.futures import ProcessPoolExecutor

    from .flat import still, toon_scenes
    from .media import run
    from .render import render
    from .subtitles import build_ass
    from . import tts

    def no_backup(*_):   # one scene in another voice would spoil the video: stop, the run can be repeated
        raise RuntimeError("the voice service failed")

    tts._gtts = no_backup
    sc, cfg = load(folder)
    v = cfg["video"]
    scenes = sc["scenes"][:limit] if limit else sc["scenes"]
    toons, cover = toon_scenes(sc, folder, cfg)
    work = out_dir / "work"
    if not only:
        shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    blank = work / "blank.jpg"
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0d12:s={v['width']}x{v['height']}", "-frames:v", "1", str(blank)])
    jobs, built, words, t = [], [], [], 0.0
    for i, s in enumerate(scenes):
        audio = work / f"voice_{i:02d}.mp3"
        said, film = work / f"voice_{i:02d}.json", work / f"film_{i:02d}.mp4"
        old = json.loads(said.read_text(encoding="utf-8")) if only and said.exists() else {}
        if old.get("text") == s["narration"]:
            secs, w = old["seconds"], [Word(*x) for x in old["words"]]
        else:
            secs, w = tts.synthesize(s["narration"], cfg, audio)
            said.write_text(json.dumps({"text": s["narration"], "seconds": secs,
                                        "words": [[x.start, x.end, x.text] for x in w]}), encoding="utf-8")
        secs += float(s.get("pause", v["scene_gap"]))
        if not (old and film.exists() and s["art"] not in only):
            jobs.append((toons[i], secs, cfg, str(film), [[x.text, x.start, x.end] for x in w]))
        built.append({"image": blank, "audio": audio, "seconds": secs, "flat": film})
        words += [Word(x.start + t, x.end + t, x.text) for x in w]
        t += secs
    print(f"{len(scenes)} scenes, {t / 60:.1f} min; filming {len(jobs)}", flush=True)
    with ProcessPoolExecutor(max(1, min(4, os.cpu_count() or 2))) as ex:   # a scene that fails stops the video
        for clip in ex.map(_film, jobs):
            print("filmed", Path(clip).name, flush=True)
    tracks = v.get("music_tracks") or [v["music_file"]]
    lib = ROOT / v["music_dir"]
    bed = music_bed(tracks, lib, t, work / "bed.wav")
    cfg["video"].update(music_dir=str(bed.parent), music_file=bed.name)
    ass = work / "captions.ass"
    ass.write_text(build_ass(words, cfg, None), encoding="utf-8")
    video, thumb = out_dir / "final.mp4", out_dir / "thumbnail.jpg"
    render(built, ass, cfg, work, work / "mix.mp4")
    loud(work / "mix.mp4", video)
    if not still(cover, cfg, thumb, 2.0, (v["width"], v["height"])):
        raise RuntimeError("no cover")
    credits = json.loads((lib / "CREDITS.json").read_text(encoding="utf-8"))
    marks = chapters(scenes, [b["seconds"] for b in built])
    parts = [sc["description"], "Chapters:\n" + marks if marks else "", " ".join(sc.get("hashtags") or []),
             "\n".join(f"Music: {credits[x]}" for x in dict.fromkeys(tracks) if x in credits)]
    meta = {"title": sc["title"], "topic": sc.get("topic"), "tags": sc["tags"], "seconds": round(t, 1),
            "full_description": "\n\n".join(p for p in parts if p)}
    (out_dir / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"done: {video}, {t / 60:.1f} min")
    return meta


def tag_of(folder: Path) -> str:
    return f"long-{folder.name}"


def keep(folder: Path, out_dir: Path) -> None:
    tag = tag_of(folder)
    if subprocess.run(["gh", "release", "view", tag], capture_output=True).returncode != 0:
        subprocess.run(["gh", "release", "create", tag, "--prerelease", "--title", f"Vídeo longo: {folder.name}",
                        "--notes", "Vídeo longo semanal do Wonky Yore."], check=True)
    subprocess.run(["gh", "release", "upload", tag, "--clobber",
                    *(str(out_dir / n) for n in ("final.mp4", "thumbnail.jpg", "metadata.json"))], check=True)


def fetch(folder: Path, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["gh", "release", "download", tag_of(folder), "--dir", str(out_dir), "--clobber",
                    "--pattern", "final.mp4", "--pattern", "thumbnail.jpg", "--pattern", "metadata.json"], check=True)
    return json.loads((out_dir / "metadata.json").read_text(encoding="utf-8"))


def send(folder: Path, out_dir: Path, meta: dict, part: bool = False) -> None:
    """Telegram: the cover, the video (a smaller copy when it is over the bot's 50 MB) and the full-quality link."""
    from . import notify
    if not notify.configured():
        print("telegram not configured")
        return
    video, secs = out_dir / "final.mp4", meta["seconds"]
    if video.stat().st_size > TELEGRAM_MB * 1024 * 1024:
        small = out_dir / "telegram.mp4"
        kbps = int(TELEGRAM_MB * 8192 * .92 / secs) - 128
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", "scale=1280:-2", "-c:v", "libx264",
                        "-preset", "veryfast", "-b:v", f"{kbps}k", "-maxrate", f"{kbps}k", "-bufsize", f"{2 * kbps}k",
                        "-c:a", "aac", "-b:a", "128k", str(small)], check=True)
        video = small
    size = f"{int(secs) // 60} min {int(secs) % 60:02d} s"
    sc = json.loads((folder / "script.json").read_text(encoding="utf-8"))
    d = str(sc.get("day") or "")
    plan = (f"\nSó sai (domingo {d[8:10]}/{d[5:7]}, 15:00) quando me disseres que está bom." if sc.get("hold") else
            f"\nSai sozinho no domingo {d[8:10]}/{d[5:7]} às 15:00. Para travar, escreve: parar longo") if d and not part else ""
    notify.send_text(f"🎬 Vídeo longo da semana{' (teste, só o início)' if part else ''}\n{meta['title']}\n{size}{plan}")
    notify.send_photo(str(out_dir / "thumbnail.jpg"), "Capa do vídeo longo (16:9)")
    notify.send_video(str(video), meta["title"], name=f"{folder.name}.mp4")
    if not part and os.environ.get("GITHUB_REPOSITORY"):
        notify.send_text("Em qualidade máxima: https://github.com/"
                         f"{os.environ['GITHUB_REPOSITORY']}/releases/download/{tag_of(folder)}/final.mp4")


def schedule(folder: Path, out_dir: Path, at: str) -> str:
    """Uploads the kept video: private now, public at `at` (UTC, for example 2026-12-27T15:00:00Z)."""
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from . import notify, youtube
    when = datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Lisbon"))
    if posted(folder):
        raise SystemExit(f"{folder.name} is already on YouTube (posted.json in its release)")
    meta = fetch(folder, out_dir)
    meta.update(publish_at=at, thumbnail=str(out_dir / "thumbnail.jpg"))
    vid = youtube.upload(str(out_dir / "final.mp4"), meta, load_config())
    print(f"youtube: https://youtu.be/{vid} public at {at}, cover set: {meta.get('youtube_thumbnail')}")
    note = out_dir / "posted.json"   # stops a second upload
    note.write_text(json.dumps({"id": vid, "public_at": at}), encoding="utf-8")
    subprocess.run(["gh", "release", "upload", tag_of(folder), str(note), "--clobber"], check=True)
    if notify.configured():
        notify.send_text(f"📅 Vídeo longo agendado: fica público a {when:%d/%m} às {when:%H:%M} (Lisboa).\nhttps://youtu.be/{vid}"
                         + ("" if meta.get("youtube_thumbnail") else "\nA capa não entrou: põe-na no YouTube Studio."))
    return vid


def held(day: str) -> bool:
    """Did the owner write 'parar longo' in Telegram in the four days up to `day`?"""
    from datetime import date

    from . import feedback
    last = date.fromisoformat(day)
    for n in feedback.load().get("notes", []):
        try:
            age = (last - date.fromisoformat(str(n.get("date")))).days
        except ValueError:
            continue
        if 0 <= age <= 4 and re.search(r"parar\s+(o\s+)?(v[ií]deo\s+)?longo", n.get("text", ""), re.I):
            return True
    return False


def due(day: str, root: Path = ROOT / "assets" / "long") -> Path | None:
    """The folder of that day. "hold": true in script.json = the owner has to say yes first."""
    for f in sorted(root.glob("*/script.json")):
        sc = json.loads(f.read_text(encoding="utf-8"))
        if sc.get("day") == day:
            if sc.get("hold"):
                print(f"{f.parent.name}: waiting for the owner's OK")
                return None
            return f.parent
    print(f"no long video for {day}")
    return None


def today(out_dir: Path) -> None:
    """Sunday run: uploads the day's video, public at 15:00 Lisbon, unless it is on hold, stopped or already up."""
    from datetime import datetime, timedelta, timezone
    from zoneinfo import ZoneInfo

    from . import feedback, notify
    now = datetime.now(ZoneInfo("Europe/Lisbon"))
    day = f"{now:%Y-%m-%d}"
    folder = due(day)
    if not folder:
        return
    try:
        feedback.collect(ack=True)
    except Exception as e:
        print(f"  feedback skipped: {e}")
    if held(day):
        print("held back by the owner")
        if notify.configured():
            notify.send_text("⏸️ O vídeo longo de hoje não foi publicado, como pediste.")
        return
    if posted(folder):
        print("already on YouTube")
        return
    at = max(now.replace(hour=15, minute=0, second=0, microsecond=0), now + timedelta(minutes=30))
    schedule(folder, out_dir, f"{at.astimezone(timezone.utc):%Y-%m-%dT%H:%M:%SZ}")


def posted(folder: Path) -> bool:
    r = subprocess.run(["gh", "release", "view", tag_of(folder), "--json", "assets"], capture_output=True, text=True, check=True)
    return any(a["name"] == "posted.json" for a in json.loads(r.stdout)["assets"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["make", "send", "schedule", "today"])
    ap.add_argument("folder", nargs="?", default="")
    ap.add_argument("at", nargs="?", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", default="", help="scenes to film again, with commas; needs the last run's output")
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--out", default="output/long")
    a = ap.parse_args()
    out = ROOT / a.out
    if a.action == "today":
        today(out)
        return
    if not a.folder:
        ap.error("give the folder")
    folder = ROOT / a.folder.rstrip("/")
    if a.action == "schedule":
        if not a.at:
            ap.error("schedule needs the UTC time")
        schedule(folder, out, a.at)
    elif a.action == "send":
        send(folder, out, fetch(folder, out))
    else:
        meta = make(folder, out, a.limit, tuple(filter(None, a.only.split(","))))
        if a.keep and not a.limit:
            keep(folder, out)
        if a.send:
            send(folder, out, meta, part=bool(a.limit))


if __name__ == "__main__":
    main()
