"""Send lively background-music options to the owner's Telegram as numbered 30-second clips.

Owner, 20 Dec 2026: the video and animation are good, but the music must be livelier; send music options only.
Round 3: our own original tracks from assets/music-lib.
Run by daily-video.yml with revise_run=music-samples.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shorts import notify  # noqa: E402

# Round 3 (owner, 20 Dec): our own tracks made from scratch (scripts/compose_music.py) in the style of his two
# reference TikToks: 136 BPM, D major, bright catchy melody, a quiet 2-bar intro for the hook, then the full beat.
# They are ours, so no licence or credit is needed.
OPTIONS = [("ritmo-1-marimba.mp3", "Ritmo 1", "marimba"),
           ("ritmo-2-pluck.mp3", "Ritmo 2", "pluck eletrónico"),
           ("ritmo-3-steel.mp3", "Ritmo 3", "steel drums"),
           ("ritmo-4-whistle.mp3", "Ritmo 4", "assobio")]
LIB = Path(__file__).resolve().parents[1] / "assets" / "music-lib"


def main() -> int:
    if not notify.configured():
        print("Telegram not configured")
        return 1
    out = Path("music_samples")
    out.mkdir(exist_ok=True)
    notify.send_text("🎵 4 músicas nossas, feitas de raiz no estilo das tuas referências (30 s de cada). Os primeiros "
                     "segundos são mais calmos para o gancho, depois entra a batida. Responde com os números das que gostas.")
    n = 0
    for query, title, mood in OPTIONS:
        try:
            full = LIB / query
            n += 1
            clip = out / f"{n}.mp3"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "30", "-i", str(full),
                            "-af", "afade=t=out:st=28.5:d=1.5", "-b:a", "128k", str(clip)], check=True)
            with open(clip, "rb") as fh:
                requests.post(notify._api("sendAudio"), timeout=120,
                              data={"chat_id": notify._chat(), "caption": f"{n}. {title} ({mood})", "title": f"{n}. {title}"},
                              files={"audio": (f"musica-{n}.mp3", fh, "audio/mpeg")}).raise_for_status()
            print(f"sent {n}: {title}")
        except Exception as e:
            print(f"skip {title}: {e}")
    return 0 if n else 1


if __name__ == "__main__":
    sys.exit(main())
