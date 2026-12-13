"""Send samples of Kokoro voices (free open-source TTS, Apache-2.0, runs on CPU) to the owner's Telegram.

Run by .github/workflows/kokoro-samples.yml. Nothing is published."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
import requests  # noqa: E402
import soundfile as sf  # noqa: E402

from shorts import notify  # noqa: E402

TEXT = ("In 1958, the most cursed diamond on Earth was dropped in the mail, wrapped in plain brown paper. "
        "Insured for one million dollars, it cost just two dollars and forty-four cents to send.")
VOICES = [  # (lang code, voice, label)
    ("a", "am_michael", "Michael - American man, warm"),
    ("a", "am_fenrir", "Fenrir - American man, deep"),
    ("a", "am_puck", "Puck - American man, lively"),
    ("a", "af_heart", "Heart - American woman, natural"),
    ("a", "af_bella", "Bella - American woman, expressive"),
    ("b", "bm_george", "George - British man, narrator"),
    ("b", "bm_fable", "Fable - British man, storyteller"),
    ("b", "bf_emma", "Emma - British woman"),
]


def main() -> int:
    from kokoro import KPipeline
    if not notify.configured():
        print("Telegram not configured")
        return 1
    out = Path("kokoro_samples")
    out.mkdir(exist_ok=True)
    pipes = {}
    notify.send_text("🎙️ Vozes NOVAS (Kokoro, grátis e mais naturais). Ouve as 8 e responde com os números "
                     "das que gostas, por exemplo: K2, K6.")
    for i, (lang, voice, label) in enumerate(VOICES, 1):
        pipe = pipes.setdefault(lang, KPipeline(lang_code=lang))
        audio = np.concatenate([np.asarray(a) for _, _, a in pipe(TEXT, voice=voice, speed=1.05)])
        wav, mp3 = out / f"k{i}.wav", out / f"k{i}.mp3"
        sf.write(wav, audio, 24000)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-b:a", "128k", str(mp3)], check=True)
        with open(mp3, "rb") as fh:
            r = requests.post(notify._api("sendAudio"), timeout=120,
                              data={"chat_id": notify._chat(), "caption": f"K{i}. {label}", "title": f"K{i}. {label}"},
                              files={"audio": (mp3.name, fh, "audio/mpeg")})
        print(voice, r.ok)
    return 0


if __name__ == "__main__":
    sys.exit(main())
