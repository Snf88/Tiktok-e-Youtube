"""Make samples of free, open-source voices speaking Brazilian Portuguese (owner, 24 Dec 2026: the current ones sound robotic).

    python scripts/voice_samples_ptbr.py kokoro|chatterbox|qwen <out folder>

Run by .github/workflows/voice-samples.yml. Nothing is published. Licences: Kokoro and Qwen3-TTS Apache-2.0, Chatterbox MIT."""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

TEXT = ("Este gato era um espião da CIA. E a primeira missão pode ter acabado debaixo de um táxi. "
        "Um veterinário escondeu um microfone no ouvido dele. A conta, segundo um ex-agente: vinte milhões de dólares!")


def kokoro():
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="p")
    for name in ("pm_alex", "pf_dora", "pm_santa"):
        yield name, np.concatenate([np.asarray(r.audio) for r in pipe(TEXT, voice=name, speed=1.05)]), 24000


def chatterbox():
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    for name, ex, cfg in (("calmo", .5, .5), ("expressivo", .75, .35)):
        yield name, model.generate(TEXT, language_id="pt", exaggeration=ex, cfg_weight=cfg).squeeze(0).numpy(), model.sr


def qwen():
    import torch
    from qwen_tts import Qwen3TTSModel
    model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice", device_map="cpu", dtype=torch.float32)
    for name in ("Ryan", "Aiden", "Serena"):
        wavs, sr = model.generate_custom_voice(text=TEXT, language="Portuguese", speaker=name)
        yield name.lower(), wavs[0], sr


def main() -> int:
    engine, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    n, t = 0, time.time()
    for name, audio, sr in {"kokoro": kokoro, "chatterbox": chatterbox, "qwen": qwen}[engine]():
        sf.write(out / f"{engine}-{name}.wav", audio, sr)
        print(f"{engine}-{name}: {len(audio) / sr:.1f} s of audio, made in {time.time() - t:.0f} s", flush=True)
        n, t = n + 1, time.time()
    return 0 if n else 1


if __name__ == "__main__":
    sys.exit(main())
