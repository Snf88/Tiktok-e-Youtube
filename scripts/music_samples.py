"""Send lively background-music options to the owner's Telegram as numbered 30-second clips.

Owner, 20 Dec 2026: the video and animation are good, but the music must be livelier; send music options only.
All tracks are Kevin MacLeod (incompetech.com), Creative Commons Attribution 4.0 (credited in the description).
Run by daily-video.yml with revise_run=music-samples.
"""
from __future__ import annotations

import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shorts import notify  # noqa: E402

BASE = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/"
# Upbeat and playful, fits absurd history; leaves out the most overused ones (Monkeys Spinning Monkeys, Carefree...).
OPTIONS = [("Run Amok", "agitado e cómico"), ("Funky Chunk", "funk com groove"), ("Hyperfun", "rápido e alegre"),
           ("Pixel Peeker Polka - faster", "polka rápida e divertida"), ("Sneaky Adventure", "aventura marota"),
           ("Galway", "celta, animado"), ("Spazzmatica Polka", "polka maluca"), ("Dances and Dames", "anos 20, swing")]


def main() -> int:
    if not notify.configured():
        print("Telegram not configured")
        return 1
    out = Path("music_samples")
    out.mkdir(exist_ok=True)
    notify.send_text("🎵 Opções de música mais viva (só música, 30 s de cada). Responde com os números das que gostas, "
                     "ex.: 2, 5. Todas são de Kevin MacLeod, grátis com o nome dele na descrição.")
    n = 0
    for title, mood in OPTIONS:
        try:
            req = urllib.request.Request(BASE + urllib.parse.quote(title) + ".mp3", headers={"User-Agent": "Mozilla/5.0"})
            full = out / "full.mp3"
            full.write_bytes(urllib.request.urlopen(req, timeout=60).read())
            n += 1
            clip = out / f"{n}.mp3"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "8", "-t", "30", "-i", str(full),
                            "-af", "afade=t=in:d=0.5,afade=t=out:st=28.5:d=1.5", "-b:a", "128k", str(clip)], check=True)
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
