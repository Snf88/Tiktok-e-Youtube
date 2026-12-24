"""Voices of the pt-BR TikTok episodes. Both models are free, Apache-2.0 and run on the CPU.

VoxCPM2 (entries with `ref`) is about 7x slower than real time; each reference in assets/voices/ is a voice it invented,
so it belongs to nobody. Pokka (entries with `pokka`) is fast and brings its own studio voices. They have their own Python
(VOX_PYTHON), because their library versions clash with the pipeline's. All scenes are spoken in one call. Whisper
(MIT) listens to every scene: it gives the word times for the captions and catches a scene that was not said right."""
from __future__ import annotations

import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# What the two reference recordings say (scripts/voice_samples_ptbr.py).
REF_TEXT = ("Este gato era um espião da CIA. E a primeira missão pode ter acabado debaixo de um táxi. Um veterinário escondeu "
            "um microfone no ouvido dele. A conta, segundo um ex-agente: vinte milhões de dólares!")
MIN_MATCH = 0.75   # share of the words Whisper must recognise
UNITS = ("zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete "
         "dezoito dezenove").split()
TENS = "_ _ vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()
HUNDREDS = "_ cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos".split()
MASCULINE = {"dias", "gramas", "quilogramas", "programas", "problemas", "mapas", "planetas", "cometas", "atletas"}


def number_words(n: int, feminine: bool = False) -> str:
    """Brazilian Portuguese for 0 to 999,999,999."""
    if n < 20:
        return {1: "uma", 2: "duas"}.get(n, UNITS[n]) if feminine else UNITS[n]
    if n < 100:
        return TENS[n // 10] + (f" e {number_words(n % 10, feminine)}" if n % 10 else "")
    if n == 100:
        return "cem"
    if n < 1000:
        h = HUNDREDS[n // 100]
        h = h[:-2] + "as" if feminine and n >= 200 else h
        return h + (f" e {number_words(n % 100, feminine)}" if n % 100 else "")
    size, one, many = (1_000_000, "um milhão", "milhões") if n >= 1_000_000 else (1000, "mil", "mil")
    high, low = divmod(n, size)
    head = one if high == 1 else f"{number_words(high, feminine and size == 1000)} {many}"
    if not low:
        return head
    return head + (" e " if low < 100 or low % 100 == 0 and low < 1000 else " ") + number_words(low, feminine)


def spoken(text: str) -> list[str]:
    """One entry per source word, with plain numbers written out (captions keep the digits)."""
    tokens, out = text.split(), []
    for i, tok in enumerate(tokens):
        m = re.fullmatch(r"(\W*)(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?([%]?)(\W*)", tok)
        n = int(m[2].replace(".", "")) if m else 0
        if not m or n > 999_999_999:
            out.append(tok)
            continue
        after = re.sub(r"\W", "", tokens[i + 1]).lower() if i + 1 < len(tokens) else ""
        fem = not m[5] and after not in MASCULINE and (after.endswith("as") or after == "vezes" or n == 1 and after.endswith("a"))
        words = number_words(n, fem and not m[3])
        if m[3]:
            words += " vírgula " + " ".join(UNITS[int(d)] for d in m[3])
        out.append(m[1] + words + (" por cento" if m[4] else "") + m[5])
    return out


def _norm(word: str) -> str:
    return re.sub(r"\W", "", word).lower()


def align(text: str, heard: list, total: float) -> tuple[float, list[tuple[float, float, str]]]:
    """Fit the source words to Whisper's [word, start, end] list. Returns (share recognised, [(start, end, word)])."""
    source = text.split()
    want = [(i, w) for i, s in enumerate(spoken(text)) for w in map(_norm, s.split()) if w]
    got = []
    for word, start, end in heard:
        parts = [w for s in spoken(word.strip()) for w in map(_norm, s.split()) if w]
        step = (end - start) / max(1, len(parts))
        got += [(w, start + k * step, start + (k + 1) * step) for k, w in enumerate(parts)]
    times: list = [None] * len(want)
    blocks = difflib.SequenceMatcher(None, [w for _, w in want], [g[0] for g in got], autojunk=False).get_matching_blocks()
    for b in blocks:
        for k in range(b.size):
            times[b.a + k] = got[b.b + k][1:]
    share = sum(b.size for b in blocks) / max(1, len(want))
    i = 0
    while i < len(want):   # words Whisper wrote differently share the gap between their neighbours, by length
        if times[i]:
            i += 1
            continue
        j = i
        while j < len(want) and not times[j]:
            j += 1
        a, b = times[i - 1][1] if i else 0.0, times[j][0] if j < len(want) else total
        weights = [len(w) + 2 for _, w in want[i:j]]
        t, scale = a, max(0.0, b - a) / sum(weights)
        for k, weight in enumerate(weights):
            times[i + k] = (t, t + weight * scale)
            t += weight * scale
        i = j
    spans: dict = {}
    for (idx, _), (start, end) in zip(want, times):
        spans[idx] = (spans.get(idx, (start,))[0], end)
    return share, [(*spans[i], w) for i, w in enumerate(source) if i in spans]


def speak(texts: list[str], voice: dict, outs: list[Path]) -> list[list[tuple[float, float, str]]]:
    """Pipeline side: record every scene to `outs` and return their word times. Raises if any scene is not good."""
    python = os.environ.get("VOX_PYTHON", "")
    if not Path(python).is_file():
        raise RuntimeError("VOX_PYTHON is not set up")
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "job.json").write_text(json.dumps({"texts": texts, "voice": voice}), encoding="utf-8")
        subprocess.run([python, "-m", "shorts.vox", tmp], cwd=ROOT, check=True, timeout=45 * 60)
        words = json.loads((Path(tmp) / "words.json").read_text(encoding="utf-8"))
        for i, out in enumerate(outs):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/{i}.wav", "-b:a", "160k", str(out)], check=True)
    return words


def _speaker(voice: dict):
    """(say(text, seed) -> samples, sample rate) for one entry of voice.tiktok_rotation."""
    if voice.get("pokka"):
        from pokka import PokkaTTS
        tts = PokkaTTS.from_pretrained("bgub/pokka", variant="pokka")
        return (lambda text, seed: tts.generate(text, lang="pt", voice=voice["pokka"], variety="pt-BR", temp=.4,
                                                seed=470 + seed)[0]), tts.SAMPLE_RATE
    import torch
    from voxcpm import VoxCPM
    from voxcpm.model import voxcpm2
    if " avx512_bf16" not in Path("/proc/cpuinfo").read_text():   # some GitHub machines: the model's bfloat16 is far slower there
        voxcpm2.pick_runtime_dtype = lambda device, configured: "float32"
    model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False).tts_model
    ref = str(ROOT / voice["ref"])
    cache = model.build_prompt_cache(prompt_text=REF_TEXT, prompt_wav_path=ref, reference_wav_path=ref)   # once per video

    def say(text: str, seed: int):
        torch.manual_seed(seed)
        wav, _, _ = next(model._generate_with_prompt_cache(
            target_text=text, prompt_cache=cache, max_len=4096, inference_timesteps=10, cfg_value=2.0, retry_badcase=True))
        return wav.squeeze(0).numpy()
    return say, model.sample_rate


def _worker(folder: Path) -> None:
    """Runs inside VOX_PYTHON."""
    import librosa
    import numpy as np
    import soundfile as sf
    from faster_whisper import WhisperModel

    job = json.loads((folder / "job.json").read_text(encoding="utf-8"))
    say, sr = _speaker(job["voice"])
    ears, result = WhisperModel("small", device="cpu", compute_type="int8"), []
    for i, text in enumerate(job["texts"]):
        best = None
        for seed in range(2):
            wav = np.asarray(say(" ".join(spoken(text)), seed)).squeeze()
            loud = np.flatnonzero(np.abs(wav) > 0.01)
            if not len(loud):
                continue
            wav = wav[max(0, loud[0] - sr // 20): loud[-1] + sr // 8]
            wav = wav * min(0.1 / np.sqrt(np.mean(wav ** 2)), 0.95 / np.abs(wav).max())   # same level in every scene
            wav = wav.astype(np.float32)
            # The samples go in directly: faster-whisper's own file reader breaks with the newest PyAV.
            segments, _ = ears.transcribe(librosa.resample(wav, orig_sr=sr, target_sr=16000), language="pt", word_timestamps=True)
            heard = [(w.word, w.start, w.end) for s in segments for w in (s.words or [])]
            share, words = align(text, heard, len(wav) / sr)
            print(f"  scene {i + 1}, try {seed + 1}: {len(wav) / sr:.1f} s, {share:.0%} of the words recognised", flush=True)
            if best is None or share > best[0]:
                best = (share, words, wav)
            if share >= 0.8:   # names are often heard wrong; a second try costs minutes
                break
        if best is None or best[0] < MIN_MATCH:
            raise SystemExit(f"scene {i + 1} was not said clearly")
        sf.write(folder / f"{i}.wav", best[2], sr)
        result.append(best[1])
    (folder / "words.json").write_text(json.dumps(result), encoding="utf-8")


if __name__ == "__main__":
    _worker(Path(sys.argv[1]))
