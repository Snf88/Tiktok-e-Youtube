"""Download a few Kevin MacLeod tracks from incompetech.com into assets/music-lib (daily-video.yml runs it when the folder has no tracks).

The tracks are licensed Creative Commons Attribution 4.0: free, commercial use allowed, as long as every video
description credits them. assets/music-lib/CREDITS.json maps each file to its credit line, and the pipeline adds
the line of the track it used to the YouTube description. Owner, 20 Dec 2026: the music made from code was boring;
use music composed by people.
"""
from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "music-lib"
# Light, curious, a little mysterious: fits absurd history stories under a narrator.
TRACKS = ["Investigations", "Sneaky Snitch", "Hidden Agenda", "Cipher"]  # not the overused comedy ones (Monkeys Spinning Monkeys...)
BASE = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/"
CREDIT = ('"{t}" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 License '
          "http://creativecommons.org/licenses/by/4.0/")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    credits_file = OUT / "CREDITS.json"
    credits = json.loads(credits_file.read_text(encoding="utf-8")) if credits_file.exists() else {}
    for t in TRACKS:
        name = t.lower().replace(" ", "-") + ".mp3"
        url = BASE + urllib.parse.quote(t) + ".mp3"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (music fetch for a video channel)"})
            data = urllib.request.urlopen(req, timeout=60).read()
            if len(data) < 100_000 or not (data[:3] == b"ID3" or data[:2] == b"\xff\xfb"):
                raise ValueError(f"not an mp3 ({len(data)} bytes)")
            (OUT / name).write_bytes(data)
            credits[name] = CREDIT.format(t=t)
            print(f"ok   {t}: {len(data) // 1024} KB")
        except Exception as e:
            print(f"FAIL {t}: {e}")
    credits_file.write_text(json.dumps(credits, indent=2) + "\n", encoding="utf-8")
    return 0 if credits else 1


if __name__ == "__main__":
    sys.exit(main())
