"""Small ffmpeg/ffprobe helpers."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path


def run(cmd: list[str], cwd: str | Path | None = None) -> None:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(cmd[:6])}...\n{p.stderr[-2000:]}")


def loudness(path: str | Path) -> float:
    """Integrated loudness in LUFS (-70 for silence)."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])


def duration(path: str | Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def even_loudness(video: str | Path, target: float = -18.5) -> bool:
    """Raise a finished video that is clearly quieter than the others (the Kokoro voices come out 5 to 6 dB lower),
    voice and music together, with a limiter against clipping. The picture is copied. True = the file was changed."""
    video = Path(video)
    now = loudness(video)
    if now <= -50 or now >= target - 1:
        return False
    out = video.with_name(video.stem + "-even.mp4")
    run(["ffmpeg", "-y", "-i", str(video), "-map", "0:v", "-map", "0:a", "-c:v", "copy",
         "-af", f"volume={target - now:.2f}dB,alimiter=limit=0.89:level=disabled,aresample=44100",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)])
    out.replace(video)
    return True
