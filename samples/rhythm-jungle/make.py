"""Rhythm video 3: "Dance Monkey" (Tones and I, original single, 3:29) in the jungle, timed to the real recording.

    python samples/rhythm-jungle/make.py still 1.0 6.2 ...   # contact sheet -> /tmp/rhythm-jungle/sheet.jpg
    python samples/rhythm-jungle/make.py audio|cover|video <out>

The video has only a guide beat made here: neither the recording nor its melody is in it. The owner adds the official sound in TikTok.
Beat measured on the official audio (youtu.be/_3E7AnwYFNE), 27 Dec 2026: 98.00 BPM, a bar starts at song second 29.499, kick on every beat from 49.09 to 68.68.
Second 0 of the video = song second SONG_START = second 0 of TikTok's 60 s sound (tiktok.com/music/Dance-Monkey-6729952430877837314), which starts at
song second 29.00, just before "Ooh I see you"; found by matching its loudness curve with the full song (0.987 of 1). For another start (up to second 39):

    SONG_START=27.05 python samples/rhythm-jungle/make.py video out.mp4
"""
from __future__ import annotations

import importlib.util
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rhythm_boss_make", HERE.parent / "rhythm-boss" / "make.py")
g = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = g      # the render workers find it by name
spec.loader.exec_module(g)

LF, RF = g.LF, g.RF
BEAT, BAR0 = 60 / 98, 29.499
SONG_START = float(os.environ.get("SONG_START", 29.0))
FIRST = math.ceil((SONG_START + 4 * BEAT - BAR0) / (4 * BEAT) - 1e-6)      # first song bar with steps, after a count-in of one bar
LEAD_IN = BAR0 + (FIRST - 1) * 4 * BEAT - SONG_START                       # seconds before the count-in
assert 0 <= FIRST <= 4, "the chart covers song bars 0 to 15"

WALK, CLAPS = [(0, LF), (1, RF), (2, LF), (3, RF)], [(1, LF), (3, RF)]
DOUBLE = [(0, LF), (0, RF), (2, LF), (2, RF)]
# one entry per song bar; every step sits on a hit that was measured in the recording
SONG = [CLAPS, CLAPS, CLAPS, CLAPS, WALK, WALK, WALK, [(0, LF), (3, RF)],                             # before the chorus, last bar almost silent
        WALK, WALK, WALK, DOUBLE, [(0, LF), (1, RF), (2, LF), (2.5, RF), (3, LF)], WALK,              # chorus: kick on every beat
        [(0, LF), (.5, RF), (1, LF), (2, RF), (3, LF)], [(0, LF), (1, RF), (2, LF), (3, LF), (3, RF)]]
BARS, CHORUS = len(SONG) - FIRST, 9 - FIRST          # bars with steps; video bar where the chorus starts
g.BEATS = [LEAD_IN + k * BEAT for k in range(4 * (BARS + 1) + 12)]
at = g.at
CHART = [[]] + SONG[FIRST:]
LAST = 4 * (BARS + 1)
g.NOTES = sorted([[round(at(4 * i + b), 4), x] for i, bar in enumerate(CHART) for b, x in bar] + [[round(at(LAST), 4), x] for x in (LF, RF)])
g.END, g.TOTAL = round(at(LAST), 4), round(at(LAST) + 4.4, 2)
_b = [0, 4, 4 * CHORUS, 4 * CHORUS + 16, LAST]
g.LEVELS = [{"a": 0 if i == 0 else round(at(_b[i]) - (.25 if i > 1 else 0), 3), "b": round(at(_b[i + 1]) - (.25 if 0 < i < 3 else 0), 3), "bg": max(0, i - 1), "n": _b[i + 1],
             "name": n, "sub": s} for i, (n, s) in enumerate([("", ""), ("Level 1", "feel the beat"), ("Level 2", "every single beat!"), ("Level 3", "monkey mode!")])]
g.ARTS = [*g.ARTS, HERE / "art.js"]
g.TMP = Path("/tmp/rhythm-jungle")


def music(out: Path) -> Path:
    """Guide only: jungle percussion on the beat and a stomp for every step."""
    import pretty_midi as pm
    kit = pm.Instrument(0, is_drum=True)
    dry = np.zeros(int((g.TOTAL + 1) * g.SR))

    def n(pitch, beat, vel):
        kit.notes.append(pm.Note(int(vel), pitch, at(beat), at(beat) + .1))

    def hit(kind, t, gain):
        x, i = g._drum(kind) * gain, int(t * g.SR)
        dry[i:i + len(x)] += x
    for q in range(4):
        n(76, q, 118)
    for i in range(1, BARS + 1):
        o, lv = 4 * i, 1 if i < CHORUS else 2 if i < CHORUS + 4 else 3
        for q in range(4):
            if lv > 1 or q == 0:
                hit("kick", at(o + q), .7)
            if q % 2:
                hit("clap", at(o + q), .5)
            n(70, o + q, 70), n(70, o + q + .5, 88)
        for b, p in [(0, 64), (.75, 63), (1.5, 63), (2, 64), (2.75, 63), (3.5, 62)] if lv > 1 else [(0, 64), (1.5, 63), (3.5, 63)]:
            n(p, o + b, 92)
        if lv == 3:
            for b in (.5, 1.25, 2.5, 3.25):
                n(60 if b % 1 == .5 else 61, o + b, 84)
    n(49, LAST, 110)
    hit("kick", g.END, 1)
    for t, x in g.NOTES:
        hit("stomp", t, .9 if x == LF else .78)
    loud = g._master({}, kit, dry, g.TMP / "loud.wav", {}, 1.5, .62)
    # percussion alone overshoots when it is encoded to AAC, and the owner mutes this guide in TikTok anyway
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(loud), "-af", "volume=-4dB", str(out)], check=True)
    return out


g.music = music

if __name__ == "__main__":
    g.TMP.mkdir(exist_ok=True)
    what, args = sys.argv[1], sys.argv[2:]
    if what == "still":
        g.still([float(x) for x in args])
    elif what == "cover":
        g.still([at(4 * CHORUS + 5.8)], "cover", Path(args[0]))
    else:
        {"audio": music, "video": g.video}[what](Path(args[0]))
