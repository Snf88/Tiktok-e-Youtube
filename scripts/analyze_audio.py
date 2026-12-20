"""Measure the music under two reference TikToks the owner likes (tempo, key, energy, instruments), so new original
tracks can match their style. Owner, 20 Dec 2026. Prints numbers only; the downloaded audio is deleted afterwards.

    python scripts/analyze_audio.py <url> [<url> ...]   (run on GitHub Actions: the TikTok CDN is not reachable here)
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import requests

KEYS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def key_of(chroma: np.ndarray) -> str:
    c = chroma.mean(axis=1)
    best = max(((np.corrcoef(np.roll(prof, k), c)[0, 1], f"{KEYS[k]} {name}") for k in range(12)
                for prof, name in ((MAJOR, "major"), (MINOR, "minor"))))
    return f"{best[1]} (r={best[0]:.2f})"


def analyse(path: Path, tag: str) -> None:
    import librosa
    out = Path("stems")
    subprocess.run([sys.executable, "-m", "demucs", "-n", "htdemucs", "--two-stems=vocals", "-o", str(out), str(path)],
                   check=True, capture_output=True)
    music = next(out.rglob(f"{path.stem}/no_vocals.wav"))
    y, sr = librosa.load(music, sr=22050, mono=True)
    full, _ = librosa.load(path, sr=22050, mono=True)
    print(f"\n=== {tag}: {len(y) / sr:.1f} s")
    print(f"music vs full loudness: {20 * np.log10(np.sqrt(np.mean(y ** 2)) / (np.sqrt(np.mean(full ** 2)) + 1e-9)):.1f} dB")
    h, p = librosa.effects.hpss(y)
    tempo, beats = librosa.beat.beat_track(y=p, sr=sr)
    print(f"tempo: {float(np.atleast_1d(tempo)[0]):.1f} BPM, beats found: {len(beats)}")
    print(f"percussive share of energy: {np.sum(p ** 2) / (np.sum(y ** 2) + 1e-9):.2f}")
    print("key:", key_of(librosa.feature.chroma_cqt(y=h, sr=sr)))
    S = np.abs(librosa.stft(y))
    f = librosa.fft_frequencies(sr=sr)
    bands = {"sub <60": (0, 60), "bass 60-250": (60, 250), "low-mid 250-1k": (250, 1000), "mid 1-4k": (1000, 4000), "high >4k": (4000, 11025)}
    tot = S.sum()
    print("energy by band:", ", ".join(f"{k} {S[(f >= a) & (f < b)].sum() / tot:.2f}" for k, (a, b) in bands.items()))
    print(f"spectral centroid: {np.mean(librosa.feature.spectral_centroid(y=y, sr=sr)):.0f} Hz")
    on = librosa.onset.onset_detect(y=y, sr=sr, units="time")
    print(f"note/hit onsets per second: {len(on) / (len(y) / sr):.1f}")
    rms = librosa.feature.rms(y=y)[0]
    print("loudness curve (8 parts):", " ".join(f"{v:.2f}" for v in np.array_split(rms, 8) and [a.mean() / rms.max() for a in np.array_split(rms, 8)]))
    f0, voiced, _ = librosa.pyin(h, fmin=150, fmax=1500, sr=sr)
    notes = librosa.hz_to_midi(f0[voiced]) if voiced.any() else np.array([])
    if notes.size:
        print(f"lead melody range: {librosa.midi_to_note(int(np.percentile(notes, 5)))}-{librosa.midi_to_note(int(np.percentile(notes, 95)))}, "
              f"voiced share {voiced.mean():.2f}, mean step {np.mean(np.abs(np.diff(np.round(notes)))):.1f} semitones")
    # Instrument hints from the timbre: bright plucks vs sustained pads vs 808-style low end.
    flat = np.mean(librosa.feature.spectral_flatness(y=h))
    print(f"harmonic spectral flatness: {flat:.3f} (low = tonal, e.g. bells/plucks/piano; high = noisy)")
    contrast = np.mean(librosa.feature.spectral_contrast(y=h, sr=sr), axis=1)
    print("spectral contrast by band:", " ".join(f"{c:.1f}" for c in contrast))


def main() -> int:
    for i, url in enumerate((a.strip("'\"") for a in sys.argv[1:]), 1):
        p = Path(f"ref{i}.mp3")
        p.write_bytes(requests.get(url, timeout=60, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.tiktok.com/"}).content)
        try:  # owner, 20 Dec: also send him the downloaded audio (private Telegram chat)
            sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
            from shorts import notify
            if notify.configured():
                with open(p, "rb") as fh:
                    requests.post(notify._api("sendAudio"), timeout=120, data={"chat_id": notify._chat(), "caption": f"Referência {i}", "title": f"Referência {i}"},
                                  files={"audio": (f"referencia-{i}.mp3", fh, "audio/mpeg")}).raise_for_status()
                print(f"reference {i}: sent to Telegram")
        except Exception as e:
            print(f"reference {i}: Telegram failed ({e})")
        try:
            analyse(p, f"reference {i}")
        except Exception as e:
            print(f"reference {i}: failed ({e})")
        p.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
