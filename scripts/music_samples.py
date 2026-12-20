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
# Round 2 (owner, 20 Dec: none of the Kevin MacLeod options; he wants a catchy, energetic melody that "wakes up" the
# viewer). NCS (NoCopyrightSounds): free in monetised YouTube and TikTok videos; Shorts/TikTok credit = @nocopyrightsounds + #ncs.
NCS = "https://ncs.io/api/download/"
OPTIONS = [(NCS + "energy", "Elektronomia - Energy", "eletrónica, muito energética"),
           (NCS + "SkyHigh2", "Elektronomia - Sky High pt. II", "eletrónica, melodia que fica no ouvido"),
           (NCS + "MontagemToma", "MXZI, SK3TCH01, X972 - Montagem Toma", "phonk/funk, batida forte (está na moda no TikTok)"),
           (NCS + "FAVELA", "MXZI, DENO - FAVELA", "phonk, batida forte"),
           (NCS + "Boogie", "Zachz Winner - Boogie", "dançante e alegre"),
           (NCS + "sixstars", "Amilo - Six Stars", "alegre, ritmo rápido")]


def main() -> int:
    if not notify.configured():
        print("Telegram not configured")
        return 1
    out = Path("music_samples")
    out.mkdir(exist_ok=True)
    notify.send_text("🎵 Ronda 2: músicas com mais energia (30 s de cada). Responde com os números das que gostas, ex.: 1, 3. "
                     "São da NCS (NoCopyrightSounds): grátis no YouTube e TikTok, mesmo com vídeos monetizados.")
    n = 0
    for url, title, mood in OPTIONS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            full = out / "full.mp3"
            full.write_bytes(urllib.request.urlopen(req, timeout=60).read())
            n += 1
            clip = out / f"{n}.mp3"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "30", "-t", "30", "-i", str(full),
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
