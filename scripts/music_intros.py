"""Give each background track the shape the owner likes (24 Dec 2026): calm under the title and hook, then the beat comes in.

    python scripts/music_intros.py <folder with the original tracks>

His reference (assets/music-lib/referencia-simao.mp3) stays about 10 dB lower and without highs for 2.5 s, then hits. For every
track in TRACKS this keeps the lead-in to a strong downbeat quiet and muffled for 2.5 s, starts the full music on that beat, repeats
whole bars until SECONDS and matches the loudness of the reference. Needs librosa (not in requirements.txt). Writes assets/music-lib/<name>.mp3."""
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
INTRO, SECONDS, SR = 2.5, 95.0, 44100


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
    # The hit: the beat with the biggest jump into a loud passage that still leaves at least 32 beats to repeat.
    beat = float(np.median(np.diff(beats)))
    cand = [b for b in beats if INTRO < b < total - 34 * beat and b < 45]
    hit = max(cand, key=lambda b: level(b, b + 8) + .5 * (level(b, b + 1) - level(b - 1, b)))
    after = beats[beats >= hit - .01]
    n = (len(after) - 2) // 16 * 16  # whole 4-bar blocks, away from the ending
    a, b = int(hit * SR), int(after[n] * SR)
    xf = int(.012 * SR)
    ramp = np.linspace(0, 1, xf)
    body = y[:, a:b].copy()
    while body.shape[1] < (SECONDS - INTRO) * SR:
        seg = y[:, a - xf:b].copy()
        body[:, -xf:] = body[:, -xf:] * (1 - ramp) + seg[:, :xf] * ramp
        body = np.hstack([body, seg[:, xf:]])
    lead = y[:, a - int(INTRO * SR):a]
    spec = librosa.stft(lead, n_fft=2048)
    f = librosa.fft_frequencies(sr=SR, n_fft=2048)
    spec *= (1 / (1 + (f / 900) ** 4))[None, :, None]
    lead = librosa.istft(spec, length=lead.shape[1])
    ref = np.sqrt((body[:, :8 * SR] ** 2).mean())
    lead *= ref * 10 ** (-10 / 20) / (np.sqrt((lead ** 2).mean()) + 1e-9) * np.linspace(.6, 1.15, lead.shape[1])
    out = np.hstack([lead, body])[:, :int(SECONDS * SR)]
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
        print(f"{name}: hit at {hit:.2f} s of the original, repeats {loop:.1f} s, gain {gain:+.1f} dB, now {lufs(LIB / (name + '.mp3')):.1f} LUFS (target {target:.1f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
