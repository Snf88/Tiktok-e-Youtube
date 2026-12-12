"""Builds an ASS subtitle file with word-by-word highlight (the 'viral captions' look)."""
from __future__ import annotations

from .tts import Word

HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},{size},{primary},{primary},&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,{outline},3,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ts(sec: float) -> str:
    sec = max(0.0, sec)
    cs = int(round(sec * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _clean(t: str) -> str:
    return t.replace("{", "(").replace("}", ")").replace("\\", "/")


def chunk_words(words: list[Word], n: int) -> list[list[Word]]:
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= n or w.text.rstrip()[-1:] in ".!?,;:":
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


def build_ass(words: list[Word], cfg: dict) -> str:
    s, v = cfg["subtitles"], cfg["video"]
    out = [HEADER.format(w=v["width"], h=v["height"], font=s["font"], size=s["size"],
                         primary=s["primary_colour"], outline=s["outline"], margin_v=s["margin_v"])]
    hi = s["highlight_colour"]
    for chunk in chunk_words(words, s["words_per_chunk"]):
        texts = [_clean(w.text.upper() if s.get("uppercase") else w.text) for w in chunk]
        for i, w in enumerate(chunk):
            end = chunk[i + 1].start if i + 1 < len(chunk) else w.end
            parts = [f"{{\\c{hi}}}{t}{{\\c{s['primary_colour']}}}" if j == i else t
                     for j, t in enumerate(texts)]
            pop = "{\\fscx108\\fscy108\\t(0,90,\\fscx100\\fscy100)}" if i == 0 else ""
            out.append(f"Dialogue: 0,{ts(w.start)},{ts(max(end, w.start + 0.05))},Cap,,0,0,0,,{pop}{' '.join(parts)}")
    return "\n".join(out) + "\n"
