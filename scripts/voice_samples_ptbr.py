"""Make samples of free, open-source voices speaking Brazilian Portuguese (owner, 24 Dec 2026: the current ones sound robotic).

    python scripts/voice_samples_ptbr.py episode|kokoro|chatterbox|qwen|vox-m|vox-f|pokka|supertonic|rapido <out folder>

Run by .github/workflows/voice-samples.yml. Nothing is published. Licences: Kokoro and Qwen3-TTS Apache-2.0, Chatterbox MIT; round 2 (the owner liked
none of the first ten): VoxCPM2, Pokka and Rapido Apache-2.0, Supertonic 3 OpenRAIL-M."""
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


# VoxCPM2 invents a voice from a description, so these belong to nobody.
VOX = {"m": (("contador", "A Brazilian man in his thirties, energetic and playful storyteller, warm natural voice, lively pace, native Brazilian Portuguese accent"),
             ("documentario", "A Brazilian man in his forties, deep and intriguing documentary narrator, natural and human, native Brazilian Portuguese accent"),
             ("amigo", "A young Brazilian man telling an unbelievable story to a friend, amused, casual and spontaneous, native Brazilian Portuguese accent")),
       "f": (("contadora", "A Brazilian woman in her thirties, energetic and playful storyteller, warm natural voice, lively pace, native Brazilian Portuguese accent"),
             ("amiga", "A young Brazilian woman telling an unbelievable story to a friend, amused, casual and spontaneous, native Brazilian Portuguese accent"))}


def vox(kind):
    from voxcpm import VoxCPM
    model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    for name, voice in VOX[kind]:
        yield name, model.generate(text=f"({voice}){TEXT}", cfg_value=2.0, inference_timesteps=10), model.tts_model.sample_rate


def pokka():
    from pokka import PokkaTTS
    tts = PokkaTTS.from_pretrained("bgub/pokka", variant="pokka")
    # Its only Portuguese voice is "pt" (sample 20, picked as promising); the others are foreign voices reading Portuguese.
    for name in ("es", "es-m", "it", "fr", "en-us-m", "en-us-f", "en-gb-m2", "en-intl-m"):
        wav, _ = tts.generate(TEXT, lang="pt", voice=name, variety="pt-BR", temp=.4)
        yield name, wav, tts.SAMPLE_RATE


def episode():
    """Full check of the TikTok voices: the narration of a real episode, exactly as the daily video records it."""
    import json
    import tempfile
    import soundfile as sf
    sys.path.insert(0, ".")
    from shorts import vox as tiktok
    from shorts.config import load_config
    texts = [s["narration"] for s in json.loads(Path(
        "assets/flat-ptbr/um-homem-morto-venceu-esta-corrida-de-cavalos/script.json").read_text(encoding="utf-8"))["scenes"]]
    for voice, part in zip(load_config()["voice"]["tiktok_rotation"], (texts[:3], texts[:3], texts, texts, texts)):
        with tempfile.TemporaryDirectory() as tmp:
            outs = [Path(tmp) / f"{i}.wav" for i in range(len(part))]
            for text, words in zip(part, tiktok.speak(part, voice, outs)):
                print(" ".join(f"{w}[{a:.2f}-{b:.2f}]" for a, b, w in words))
            takes = [sf.read(o) for o in outs]
            yield voice["name"], np.concatenate([t[0] for t in takes]), takes[0][1]


def supertonic():
    from supertonic import TTS
    tts = TTS(auto_download=True)
    for name in ("M1", "M3", "F1", "F3"):
        wav, _ = tts.synthesize(TEXT, voice_style=tts.get_voice_style(voice_name=name), lang="pt")
        yield name, np.asarray(wav).squeeze(), getattr(tts, "sample_rate", 44100)


def rapido():
    sys.path.insert(0, "rapido-tts")
    from rapido import Config, Rapido
    r = Rapido(Config(device="cpu", steps=16, guidance=4.0, speed=1.0, seed=0, cpu_threads=4)).synthesize(TEXT)
    yield "padrao", np.asarray(r.output["audio"]).squeeze(), r.output["sample_rate"]


ENGINES = {"episode": episode, "kokoro": kokoro, "chatterbox": chatterbox, "qwen": qwen, "vox-m": lambda: vox("m"), "vox-f": lambda: vox("f"),
           "pokka": pokka, "supertonic": supertonic, "rapido": rapido}


def main() -> int:
    engine, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    n, t = 0, time.time()
    for name, audio, sr in ENGINES[engine]():
        sf.write(out / f"{engine}-{name}.wav", audio, sr)
        print(f"{engine}-{name}: {len(audio) / sr:.1f} s of audio, made in {time.time() - t:.0f} s", flush=True)
        n, t = n + 1, time.time()
    return 0 if n else 1


if __name__ == "__main__":
    sys.exit(main())
