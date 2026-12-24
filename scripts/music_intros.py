"""Give each background track the shape the owner likes (24 Dec 2026): calm under the title and hook, then a gradual rise.

    python scripts/music_intros.py <folder with the original tracks>

The owner found a sudden hit too harsh, and a 7 s rise too slow and too quiet, so nothing jumps and it is full by 3.5 s: the track starts inside its strong part, quiet and muffled, stays calm for
CALM seconds and then opens up smoothly (volume and highs together) until RISE_END. Whole bars repeat until SECONDS and the loudness
matches assets/music-lib/referencia-simao.mp3. Needs librosa (not in requirements.txt). Writes assets/music-lib/<name>.mp3."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

LIB = Path(__file__).resolve().parents[1] / "assets" / "music-lib"
TRACKS = ["kick-shock", "electro-swing", "nonstop", "shine-blitz"]
CALM, RISE_END, SECONDS, SR = 0.5, 3.5, 95.0, 44100
QUIET_DB, CUTOFFS = -8.0, (1500.0, 18000.0)  # start level against the full music; low-pass at the start and at the end of the rise


def lufs(path: Path) -> float:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])


def build(src: Path) -> tuple[np.ndarray, float, float]:
    y, _ = librosa.load(src, sr=SR, mono=False)
    y = np.atleast_2d(y)
    y = np.vstack([y, y]) if y.shape[0] == 1 else y
    mono = librosa.resample(y.mean(0), orig_sr=SR, target_sr=22050)
    _, beats = librosa.beat.beat_track(y=mono, sr=22050, units="time")
    rms = librosa.feature.rms(y=mono, hop_length=512)[0]
    level = lambda a, b: rms[int(a * 22050 / 512):int(b * 22050 / 512)].mean()  # noqa: E731
    total = y.shape[1] / SR
    # Start on a beat that opens a loud, steady passage and still leaves at least 32 beats to repeat.
    beat = float(np.median(np.diff(beats)))
    cand = [b for b in beats if .1 < b < total - 34 * beat and b < 45]
    hit = max(cand, key=lambda b: level(b, b + 8) - .5 * abs(level(b, b + 2) - level(b + 2, b + 8)))
    after = beats[beats >= hit - .01]
    n = (len(after) - 2) // 16 * 16  # whole 4-bar blocks, away from the ending
    a, b = int(hit * SR), int(after[n] * SR)
    xf = int(.012 * SR)
    ramp = np.linspace(0, 1, xf)
    body = y[:, a:b].copy()
    while body.shape[1] < SECONDS * SR:
        seg = y[:, a - xf:b].copy()
        body[:, -xf:] = body[:, -xf:] * (1 - ramp) + seg[:, :xf] * ramp
        body = np.hstack([body, seg[:, xf:]])
    out = body[:, :int(SECONDS * SR)]
    n_head = int((RISE_END + 1) * SR)
    spec = librosa.stft(out[:, :n_head], n_fft=2048, hop_length=512)
    f = librosa.fft_frequencies(sr=SR, n_fft=2048)
    k = np.clip((np.arange(spec.shape[-1]) * 512 / SR - CALM) / (RISE_END - CALM), 0, 1)
    k = k * k * (3 - 2 * k)  # smooth start and end of the rise
    cut = CUTOFFS[0] * (CUTOFFS[1] / CUTOFFS[0]) ** k
    lowpass = 1 / np.sqrt(1 + (f[:, None] / cut[None, :]) ** 6)
    mask = (lowpass * (1 - k) + k) * 10 ** (QUIET_DB * (1 - k) / 20)
    head = librosa.istft(spec * mask[None], hop_length=512, length=n_head)
    fade = np.linspace(0, 1, SR // 2)  # after RISE_END the mask is 1, so this seam is inaudible
    head[:, -len(fade):] = head[:, -len(fade):] * (1 - fade) + out[:, n_head - len(fade):n_head] * fade
    out = np.hstack([head, out[:, n_head:]])
    out[:, :int(.3 * SR)] *= np.linspace(0, 1, int(.3 * SR))
    out[:, -SR:] *= np.linspace(1, 0, SR)
    return out, hit, n * beat


def main() -> int:
    src = Path(sys.argv[1])
    target = lufs(LIB / "referencia-simao.mp3")
    for name in TRACKS:
        f = next(p for p in src.iterdir() if p.stem == name)
        out, hit, loop = build(f)
        wav = LIB / f"{name}.wav"
        sf.write(wav, out.T / max(1, np.abs(out).max()), SR)
        gain = target - lufs(wav)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", f"volume={gain:.2f}dB,alimiter=limit=0.95:level=false", "-ar", str(SR),
                        "-b:a", "160k", str(LIB / f"{name}.mp3")], check=True)
        wav.unlink()
        print(f"{name}: starts at {hit:.2f} s of the original, repeats {loop:.1f} s, gain {gain:+.1f} dB, now {lufs(LIB / (name + '.mp3')):.1f} LUFS (target {target:.1f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
