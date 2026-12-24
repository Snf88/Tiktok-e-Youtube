"""Change only the music of finished videos that are already in a dia-<day> release (picture, voice and captions stay).

    python scripts/remix_music.py 2026-12-25 TT1 TT2 --old 2b8123e [--no-telegram]

The voice is not kept on its own, so the old music is worked out again (same track, volume and ducking as at commit --old) and
taken away while the new one is added. Replaces the release files and sends the new version to Telegram. Needs gh and git."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import yaml  # noqa: E402

from shorts import dayplan, notify  # noqa: E402
from shorts.config import load_config  # noqa: E402
from shorts.media import loudness, run  # noqa: E402
from shorts.pipeline import rotate_music  # noqa: E402
from shorts.render import music_bus, pick_music  # noqa: E402


def remix(video: Path, old_track: Path, old_volume: float, new_track: Path, cfg: dict, out: Path) -> None:
    new, label = music_bus("[2:a]", "[k2]", loudness(video), cfg)
    old = (f"[1:a]volume={old_volume},aformat=channel_layouts=stereo[o0];"
           "[o0][k1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400,volume=-1[old]")
    run(["ffmpeg", "-y", "-i", str(video), "-stream_loop", "-1", "-i", str(old_track), "-stream_loop", "-1", "-i", str(new_track),
         "-filter_complex", f"[0:a]asplit=3[v][k1][k2];{old};{new};[v][old]{label}amix=inputs=3:duration=first:dropout_transition=0:"
         "normalize=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("day")
    p.add_argument("slots", nargs="+")
    p.add_argument("--old", required=True, help="commit the videos were made with")
    p.add_argument("--no-telegram", action="store_true")
    a = p.parse_args()
    cfg, tag, work = load_config(), f"dia-{a.day}", ROOT / "output" / f"remix-{a.day}"
    work.mkdir(parents=True, exist_ok=True)

    def show(path: str) -> bytes:
        return subprocess.run(["git", "show", f"{a.old}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout
    old_cfg = yaml.safe_load(show("config.yaml"))
    files = old_cfg["video"].get("tiktok_music_rotation") or old_cfg["video"]["music_rotation"]
    for slot in a.slots:
        subprocess.run(["gh", "release", "download", tag, "--pattern", f"{a.day}_{slot}_*", "--dir", str(work), "--clobber"], check=True)
        video, side = next(work.glob(f"{a.day}_{slot}_*.mp4")), next(work.glob(f"{a.day}_{slot}_*.json"))
        base = {**cfg, "video": {**cfg["video"], "music_dir": "assets/music-lib", "music_duck": True}}
        new_cfg = rotate_music(base, {"slot": slot, "day": a.day})
        track = pick_music(new_cfg)
        if track.name not in files:
            raise SystemExit(f"{track.name} was not in the old rotation")
        old_track = work / f"old-{track.name}"
        old_track.write_bytes(show(f"assets/music-lib/{track.name}"))
        fixed = work / "fixed" / video.name
        fixed.parent.mkdir(exist_ok=True)
        remix(video, old_track, 0.31, track, new_cfg, fixed)
        subprocess.run(["gh", "release", "upload", tag, str(fixed), "--clobber"], check=True)
        print(f"{slot}: {track.name} remixed, {loudness(video):.1f} -> {loudness(fixed):.1f} LUFS")
        if not a.no_telegram and notify.configured():
            meta = json.loads(side.read_text(encoding="utf-8"))
            notify.send_text(f"🎵 {slot} corrigido: a música está mais alta e ouve-se mais cedo. Usa esta versão e apaga a anterior.")
            dayplan.announce({**meta, "video": str(fixed), "thumbnail": str(next(work.glob(f'{a.day}_{slot}_*.jpg')))}, cfg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
