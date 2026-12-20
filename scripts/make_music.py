"""Background music and sound effects made from scratch (numpy + ffmpeg), so there is no copyright question at all.

    python scripts/make_music.py          # writes assets/music-lib/*.mp3 and assets/sfx/*.wav

Each track is a quiet minor-key loop for history mysteries: a slow pad, a soft plucked arpeggio, a low pulse and a
simple echo. The video mixes it under the voice at video.music_volume and ducks it while the narrator speaks.
Owner, 20 Dec 2026: music must already be inside every video; he adds nothing by hand.
"""
from __future__ import annotations

import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SR = 44100


def note(n: int) -> float:  # MIDI note number -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)


def env(n: int, a: float, r: float) -> np.ndarray:
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-3)) * np.exp(-t / max(r, 1e-3))


def pad(freqs, secs, bright=.3):
    t = np.arange(int(secs * SR)) / SR
    out = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.12):  # three slightly detuned voices per note = a soft chorus
            ff = f * 2 ** (det / 12)
            out += np.sin(2 * np.pi * ff * t) + bright * np.sin(2 * np.pi * 2 * ff * t) * .5
    fade = np.minimum(1, np.minimum(t / 1.2, (secs - t) / 1.2))
    return out * fade / (len(freqs) * 3)


def pluck(f, secs=1.6):
    n = int(secs * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * 2 * f * t) + .15 * np.sin(2 * np.pi * 3 * f * t))
    return s * env(n, .005, .45)


def pulse(f, secs=.5):
    n = int(secs * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * env(n, .01, .18)


def echo(x, delay=.42, fb=.38, mix=.35):
    d = int(delay * SR)
    y = x.copy()
    for k in range(1, 6):
        if d * k >= len(x):
            break
        y[d * k:] += x[:-d * k] * (fb ** k) * mix
    return y


def track(chords, bpm=76, bars_per_chord=2, arp=(0, 1, 2, 1), root_oct=48, seed=0):
    """chords: list of semitone triads relative to the key root (e.g. [0, 3, 7])."""
    rng = np.random.default_rng(seed)
    beat = 60 / bpm
    chord_s = beat * 4 * bars_per_chord
    total = chord_s * len(chords)
    out = np.zeros(int(total * SR) + SR * 3)
    for ci, ch in enumerate(chords):
        t0 = int(ci * chord_s * SR)
        p = pad([note(root_oct + 12 + c) for c in ch], chord_s + 1.0)
        out[t0:t0 + len(p)] += .55 * p
        steps = int(bars_per_chord * 8)
        for s in range(steps):  # eighth-note arpeggio, a few notes left out at random so it breathes
            if rng.random() < .22:
                continue
            n = root_oct + 24 + ch[arp[s % len(arp)]] + (12 if s % 8 == 6 else 0)
            x = pluck(note(n)) * (.32 if s % 2 == 0 else .22)
            a = t0 + int(s * beat / 2 * SR)
            out[a:a + len(x)] += x[:len(out) - a]
        for b in range(int(bars_per_chord * 4)):  # low heartbeat pulse on every beat
            x = pulse(note(root_oct - 12 + ch[0])) * (.5 if b % 2 == 0 else .3)
            a = t0 + int(b * beat * SR)
            out[a:a + len(x)] += x[:len(out) - a]
    out = echo(out)[:int(total * SR)]
    n = len(out)
    edge = int(.08 * SR)  # tiny fades so the loop seam does not click
    out[:edge] *= np.linspace(0, 1, edge)
    out[-edge:] *= np.linspace(1, 0, edge)
    return out / (np.max(np.abs(out)) + 1e-9) * .8


def save(x: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    stereo = np.stack([x, np.roll(x, int(.012 * SR))], axis=1)  # 12 ms offset = a little width
    pcm = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
    tmp = path.with_suffix(".wav")
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    if path.suffix != ".wav":
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-b:a", "128k", str(path)], check=True)
        tmp.unlink()


def whoosh(secs=.45):
    n = int(secs * SR)
    rng = np.random.default_rng(7)
    noise = rng.standard_normal(n)
    t = np.linspace(0, 1, n)
    out, y = np.zeros(n), 0.0
    for i in range(n):  # one-pole low-pass whose cut-off sweeps up then down
        a = .02 + .25 * np.sin(np.pi * t[i])
        y += a * (noise[i] - y)
        out[i] = y
    return out * np.sin(np.pi * t) ** 2 / (np.max(np.abs(out)) + 1e-9) * .9


def pop(secs=.12):
    n = int(secs * SR)
    t = np.arange(n) / SR
    f = 900 * np.exp(-t * 18) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .03) * .9


TRACKS = {  # A minor / D minor / E phrygian moods; chord tones relative to the root
    "mystery-a-minor": dict(chords=[[0, 3, 7], [-4, 0, 3], [-7, -4, 0], [-5, -2, 2]], bpm=74, seed=1),
    "ledger-d-minor": dict(chords=[[0, 3, 7], [3, 7, 10], [-2, 2, 5], [-5, -2, 2]], bpm=80, root_oct=50, seed=2),
    "fog-e-phrygian": dict(chords=[[0, 3, 7], [1, 5, 8], [0, 3, 7], [-2, 1, 5]], bpm=70, root_oct=52, seed=3),
    "odd-tale-c-minor": dict(chords=[[0, 3, 7], [5, 8, 12], [3, 7, 10], [7, 11, 14]], bpm=84, seed=4),
}


def main() -> int:
    for name, kw in TRACKS.items():
        x = track(**kw)
        x = np.concatenate([x, x])  # two cycles: ~50-60 s before the renderer loops it
        save(x, ROOT / "assets" / "music-lib" / f"{name}.mp3")
        print("music", name, f"{len(x) / SR:.0f}s")
    save(whoosh(), ROOT / "assets" / "sfx" / "whoosh.wav")
    save(pop(), ROOT / "assets" / "sfx" / "pop.wav")
    print("sfx whoosh, pop")
    return 0


if __name__ == "__main__":
    sys.exit(main())
