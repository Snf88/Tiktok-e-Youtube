"""Rhythm video 4: "Kung Fu Fighting" (Carl Douglas) at the cloud temple, animal socks, long notes and two-feet stomps.

    python samples/rhythm-kungfu/make.py still 1.0 6.2 ...   # contact sheet -> /tmp/rhythm-kungfu/sheet.jpg
    python samples/rhythm-kungfu/make.py audio|cover|video <out>

The video has only a guide beat made here: neither the recording nor its melody is in it. The owner adds the official sound in TikTok:
tiktok.com/music/Kung-Fu-Fighting-6935939753351055362 (60 s). Second 0 of the video = second 0 of that sound.
The band plays without a click (102.3 to 103.4 BPM), so BEATS holds the time of every beat, measured in that sound on 28 Dec 2026
(strongest rise in four bands, a local line over 6 beats each side, then each beat's own hits). Bars start at beats 3, 7, 11...: chorus 3 to 34, verse 35 to 66, chorus from 67.
"""
from __future__ import annotations

import importlib.util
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
g.BEATS = [float(x) for x in """0.134 0.721 1.311 1.900 2.489 3.078 3.666 4.256 4.844 5.431 6.020 6.607 7.194 7.781 8.367 8.953 9.540 10.123 10.707 11.291 11.874 12.458
13.040 13.623 14.206 14.790 15.374 15.959 16.545 17.131 17.715 18.302 18.887 19.472 20.057 20.628 21.215 21.811 22.405 22.989 23.569 24.148 24.729 25.309
25.895 26.482 27.065 27.654 28.239 28.822 29.408 29.995 30.578 31.157 31.738 32.329 32.912 33.491 34.071 34.648 35.226 35.811 36.404 36.998 37.600 38.188
38.764 39.347 39.930 40.505 41.088 41.681 42.264 42.841 43.424 44.006 44.585 45.165 45.741 46.317 46.891 47.465 48.059 48.655 49.244 49.831 50.408 50.996
51.584 52.172 52.759 53.348 53.935 54.522 55.109 55.695 56.281""".split()]
at = g.at
BAR1 = 3                                   # beat where the count-in bar starts
B = (LF, RF)


def both(*beats, hold=0):
    return [(b, x, hold) for b in beats for x in B]


# Every step is on a beat and every bar has one on 1 and 3, where the kick is; long notes start and end on a beat, and the other foot keeps the pulse.
# (The first version had lone steps on 4, empty beats after a long note and steps between the beats: the owner felt them as out of time.)
SLOW, WALK = [(0, LF, 0), (2, RF, 0)], [(0, LF, 0), (1, RF, 0), (2, LF, 0), (3, RF, 0)]


def hold(foot, beats, *taps):
    return [(0, foot, beats), *((b, LF + RF - foot, 0) for b in taps)]


CHART = [[], SLOW, SLOW, WALK, WALK, both(0, 2), WALK, both(0, 2),
         hold(LF, 2, 2), hold(RF, 2, 2), hold(LF, 2, 2, 3), hold(RF, 2, 2, 3), hold(LF, 3, 1, 2, 3), hold(RF, 3, 1, 2, 3), WALK, both(0, 2),
         [*both(0), (1, LF, 0), *both(2), (3, RF, 0)], hold(LF, 3, 1, 2, 3), [*both(0), (1, RF, 0), *both(2), (3, LF, 0)], both(0, 1, 2, 3)]
LAST = BAR1 + 4 * len(CHART)
g.NOTES = sorted([[round(at(BAR1 + 4 * i + b), 4), x, round(at(BAR1 + 4 * i + b + d) - at(BAR1 + 4 * i + b), 4) if d else 0]
                  for i, bar in enumerate(CHART) for b, x, d in bar] + [[round(at(LAST), 4), x, 0] for x in B])
g.END, g.TOTAL = round(at(LAST), 4), round(at(LAST) + 4.6, 2)
_b = [0, 7, 35, 67, LAST]
g.LEVELS = [{"a": 0 if i == 0 else round(at(_b[i]) - (.25 if i > 1 else 0), 3), "b": round(at(_b[i + 1]) - (.25 if 0 < i < 3 else 0), 3), "bg": max(0, i - 1), "n": _b[i + 1],
             "name": n, "sub": s} for i, (n, s) in enumerate([("", ""), ("Level 1", "stomp the boards"), ("Level 2", "press and HOLD!"), ("Level 3", "all together!")])]
g.ARTS = [*g.ARTS, HERE / "art.js"]
g.TMP = Path("/tmp/rhythm-kungfu")


def music(out: Path) -> Path:
    """Guide only: light drums on the measured beats, a stomp for every step and a roll while a foot is held."""
    import pretty_midi as pm
    kit = pm.Instrument(0, is_drum=True)
    dry = np.zeros(int((g.TOTAL + 1) * g.SR))

    def n(pitch, beat, vel):
        kit.notes.append(pm.Note(int(vel), pitch, at(beat), at(beat) + .1))

    def hit(kind, t, gain):
        x, i = g._drum(kind) * gain, int(t * g.SR)
        dry[i:i + len(x)] += x
    for q in range(4):
        n(76, BAR1 + q, 118)
    for b in range(BAR1 + 4, LAST):
        q = (b - BAR1) % 4
        hit("clap", at(b), .5) if q % 2 else hit("kick", at(b), .7)
        n(42, b, 80), n(42, b + .5, 62)
        if b >= 67:
            n(76 if q % 2 else 77, b + .5, 84)
    n(49, LAST, 110)
    hit("kick", g.END, 1)
    for t, x, d in g.NOTES:
        hit("stomp", t, .9 if x == LF else .78)
        for k in range(1, int(d / .075)):
            kit.notes.append(pm.Note(58 + min(40, k), 70, t + k * .075, t + k * .075 + .05))
    loud = g._master({}, kit, dry, g.TMP / "loud.wav", {}, 1.5, .62)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(loud), "-af", "volume=-4dB", str(out)], check=True)   # room for the AAC encoder
    return out


g.music = music

if __name__ == "__main__":
    g.TMP.mkdir(exist_ok=True)
    what, args = sys.argv[1], sys.argv[2:]
    if what == "still":
        g.still([float(x) for x in args])
    elif what == "cover":
        g.still([at(20)], "cover", Path(args[0]))
    else:
        {"audio": music, "video": g.video}[what](Path(args[0]))
