"""Text-to-speech with per-word timings (used for animated subtitles)."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from pathlib import Path

from .media import duration, run


@dataclass
class Word:
    start: float
    end: float
    text: str


def estimate_words(text: str, total: float) -> list[Word]:
    """Spread words over `total` seconds proportionally to their length."""
    tokens = text.split()
    if not tokens:
        return []
    weights = [len(t) + 2 for t in tokens]
    scale = total / sum(weights)
    words, t = [], 0.0
    for tok, w in zip(tokens, weights):
        d = w * scale
        words.append(Word(t, t + d, tok))
        t += d
    return words


async def _edge(text: str, voice: str, rate: str, pitch: str, out: Path) -> list[Word]:
    import edge_tts

    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    words: list[Word] = []
    with open(out, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = chunk["offset"] / 1e7
                words.append(Word(s, s + chunk["duration"] / 1e7, chunk["text"]))
    return words


_KOKORO: dict = {}


def _kokoro(text: str, voice: str, speed: float, out: Path) -> list[Word]:
    """Kokoro-82M (Apache-2.0, free, CPU). Voice names start with a/b (American/British). Word times from tokens."""
    import numpy as np
    import soundfile as sf
    from kokoro import KPipeline

    lang = "b" if voice.startswith("b") else "a"
    pipe = _KOKORO.setdefault(lang, KPipeline(lang_code=lang))
    chunks, words, offset = [], [], 0.0
    for res in pipe(text, voice=voice, speed=speed):
        audio = np.asarray(res.audio if hasattr(res, "audio") else res[2], dtype=np.float32)
        for tok in (getattr(res, "tokens", None) or []):
            if tok.start_ts is not None and tok.end_ts is not None and any(c.isalnum() for c in tok.text):
                words.append(Word(offset + tok.start_ts, offset + tok.end_ts, tok.text))
        chunks.append(audio)
        offset += len(audio) / 24000
    wav = out.with_suffix(".wav")
    sf.write(wav, np.concatenate(chunks), 24000)
    run(["ffmpeg", "-y", "-i", str(wav), "-b:a", "128k", str(out)])
    return words


def _attach_punctuation(words: list[Word], text: str) -> list[Word]:
    """Edge boundaries drop punctuation and join some words ("in 1892", "Saint Louis"); this gives back the source
    tokens, one Word each, and shares the time of a joined boundary by length."""
    tokens = text.split()
    if len(tokens) == len(words):
        return [Word(w.start, w.end, tok) for w, tok in zip(words, tokens)]
    key = lambda x: "".join(c for c in x.lower() if c.isalnum())  # noqa: E731
    out, i = [], 0
    for w in words:
        n = 1
        while i + n < len(tokens) and len(key("".join(tokens[i:i + n]))) < len(key(w.text)):
            n += 1
        group = tokens[i:i + n]
        if key("".join(group)) != key(w.text):
            return words
        t, step = w.start, (w.end - w.start) / max(1, sum(map(len, group)))
        for tok in group:
            out.append(Word(t, t + step * len(tok), tok))
            t = out[-1].end
        i += n
    return out if i == len(tokens) else words


def synthesize(text: str, cfg: dict, out: Path) -> tuple[float, list[Word]]:
    """Writes audio to `out` and returns (duration_seconds, word timings)."""
    v = cfg["voice"]
    if v.get("engine") == "silent":
        secs = max(1.5, len(text.split()) / cfg["video"]["words_per_second"])
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", f"{secs:.2f}",
             "-q:a", "9", str(out)])
        return secs, estimate_words(text, secs)

    if v.get("engine") == "kokoro":
        try:
            words = _kokoro(text, v["name"], float(v.get("speed", 1.05)), out)
            secs = duration(out)
            words = _attach_punctuation(words, text) if words else estimate_words(text, secs)
            return secs, words
        except Exception as e:  # never lose a video because of the voice: fall back to Edge (Brian)
            print(f"  kokoro failed ({str(e)[:160]}); using Edge")
            v = {**v, "name": v.get("edge_fallback", "en-US-BrianMultilingualNeural"), "rate": "+15%", "pitch": "+2Hz"}

    last: Exception | None = None
    for _ in range(3):
        try:
            words = asyncio.run(_edge(text, v["name"], v.get("rate", "+0%"), v.get("pitch", "+0Hz"), out))
            secs = duration(out)
            words = _attach_punctuation(words, text) if words else estimate_words(text, secs)
            return secs, words
        except Exception as e:  # network hiccups
            last = e
    print(f"  edge-tts failed ({last}); using gTTS fallback")
    return _gtts(text, cfg, out)


def _gtts(text: str, cfg: dict, out: Path) -> tuple[float, list[Word]]:
    """Backup voice (Google Translate TTS, free). Less natural; timings are estimated."""
    from gtts import gTTS

    fb = cfg["voice"].get("fallback", {})
    gTTS(text, lang=fb.get("lang", "en"), tld=fb.get("tld", "com")).save(str(out))
    secs = duration(out)
    return secs, estimate_words(text, secs)
