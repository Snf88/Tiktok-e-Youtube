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


def _attach_punctuation(words: list[Word], text: str) -> list[Word]:
    """Edge boundaries drop punctuation; copy it back from the source tokens when they line up."""
    tokens = text.split()
    if len(tokens) != len(words):
        return words
    return [Word(w.start, w.end, tok) for w, tok in zip(words, tokens)]


def synthesize(text: str, cfg: dict, out: Path) -> tuple[float, list[Word]]:
    """Writes audio to `out` and returns (duration_seconds, word timings)."""
    v = cfg["voice"]
    if v.get("engine") == "silent":
        secs = max(1.5, len(text.split()) / cfg["video"]["words_per_second"])
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", f"{secs:.2f}",
             "-q:a", "9", str(out)])
        return secs, estimate_words(text, secs)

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
