"""Send lively background-music options to the owner's Telegram as numbered 30-second clips.

Owner, 20 Dec 2026: the video and animation are good, but the music must be livelier; send music options only.
All tracks are Kevin MacLeod (incompetech.com), Creative Commons Attribution 4.0 (credited in the description).
Run by daily-video.yml with revise_run=music-samples.
"""
from __future__ import annotations

import subprocess
import sys
import urllib.parse
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shorts import notify  # noqa: E402

# Round 2 (owner, 20 Dec: none of the Kevin MacLeod options; he wants a catchy, energetic melody that "wakes up" the
# viewer). NCS (NoCopyrightSounds): free in monetised YouTube and TikTok videos; Shorts/TikTok credit = @nocopyrightsounds
# + #ncs. ncs.io refuses automated downloads (403), so the files come from Internet Archive copies of the NCS releases
# (the NCS licence is the same whatever the source).
OPTIONS = [("Elektronomia Energy NCS", "Elektronomia - Energy", "eletrónica, muito energética"),
           ("Elektronomia Sky High NCS", "Elektronomia - Sky High", "eletrónica, melodia que fica no ouvido"),
           ("Alan Walker Spectre NCS", "Alan Walker - Spectre", "eletrónica, melodia forte"),
           ("Different Heaven Nekozilla NCS", "Different Heaven - Nekozilla", "eletrónica com graça, saltitante"),
           ("Jim Yosef Firefly NCS", "Jim Yosef - Firefly", "alegre e rápida"),
           ("Tobu Candyland NCS", "Tobu - Candyland", "alegre, muito viva"),
           ("DEAF KEV Invincible NCS", "DEAF KEV - Invincible", "épica e energética"),
           ("Janji Heroes Tonight NCS", "Janji - Heroes Tonight", "energética com voz")]


def archive_mp3(query: str) -> bytes:
    """First mp3 longer than 1 MB among the Internet Archive items that match the query."""
    s = requests.get("https://archive.org/advancedsearch.php", timeout=60,
                     params={"q": query, "fl[]": "identifier", "rows": 10, "output": "json"}).json()
    for doc in s.get("response", {}).get("docs", []):
        ident = doc["identifier"]
        meta = requests.get(f"https://archive.org/metadata/{ident}", timeout=60).json()
        for f in meta.get("files", []):
            if f.get("name", "").lower().endswith(".mp3") and int(f.get("size", 0)) > 1_000_000:
                r = requests.get(f"https://archive.org/download/{ident}/{urllib.parse.quote(f['name'])}", timeout=120)
                if r.ok and len(r.content) > 1_000_000:
                    print(f"  {query}: {ident}/{f['name']}")
                    return r.content
    raise ValueError("not found on archive.org")


def main() -> int:
    if not notify.configured():
        print("Telegram not configured")
        return 1
    out = Path("music_samples")
    out.mkdir(exist_ok=True)
    notify.send_text("🎵 Ronda 2: músicas com mais energia (30 s de cada). Responde com os números das que gostas, ex.: 1, 3. "
                     "São da NCS (NoCopyrightSounds): grátis no YouTube e TikTok, mesmo com vídeos monetizados.")
    n = 0
    for query, title, mood in OPTIONS:
        try:
            full = out / "full.mp3"
            full.write_bytes(archive_mp3(query))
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
