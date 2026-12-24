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
Style: Cap,{font},{size},{primary},{primary},{outline_colour},&H80000000,-1,0,0,0,100,100,0,0,1,{outline},{shadow},2,60,60,{margin_v},1
Style: Title,{font},{title_size},{highlight},{highlight},&H00000000,&H80000000,-1,0,0,0,100,100,2,0,1,5,3,8,50,50,{title_margin},1
Style: Brand,{font},38,&H60FFFFFF,&H60FFFFFF,&H90000000,&H00000000,0,0,0,0,100,100,4,0,1,2,0,2,40,40,28,1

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


def chunk_words(words: list[Word], n: int, max_chars: int = 0) -> list[list[Word]]:
    """Groups of at most n words (and max_chars letters, 0 = no limit), also cut at punctuation."""
    chunks, cur = [], []
    for w in words:
        if cur and max_chars and len(" ".join(x.text for x in [*cur, w])) > max_chars:
            chunks.append(cur)
            cur = []
        cur.append(w)
        if len(cur) >= n or w.text.rstrip()[-1:] in ".!?,;:":
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


def build_ass(words: list[Word], cfg: dict, hook_text: str | None = None) -> str:
    s, v = cfg["subtitles"], cfg["video"]
    hi = s["highlight_colour"]
    out = [HEADER.format(w=v["width"], h=v["height"], font=s["font"], size=s["size"],
                         primary=s["primary_colour"], outline=s["outline"],
                         outline_colour=s.get("outline_colour", "&H00000000"), shadow=s.get("shadow", 3), margin_v=s["margin_v"],
                         title_size=s.get("title_size", 120), highlight=hi,
                         title_margin=max(20, (v.get("top_band", 250) - 2 * s.get("title_size", 84)) // 2))]
    total = words[-1].end if words else 0
    if hook_text and s.get("title", True):
        secs = s.get("title_seconds", 0) or (total + 1)
        out.append(f"Dialogue: 1,{ts(0)},{ts(secs)},Title,,0,0,0,,{_clean(hook_text)}")
    if s.get("brand") and cfg["channel"].get("name"):
        out.append(f"Dialogue: 0,{ts(0)},{ts(total + 1)},Brand,,0,0,0,,{_clean(cfg['channel']['name'].upper())}")
    for chunk in chunk_words(words, s["words_per_chunk"], s.get("max_chars", 0)):
        texts = [_clean(w.text.upper() if s.get("uppercase") else w.text) for w in chunk]
        for i, w in enumerate(chunk):
            end = chunk[i + 1].start if i + 1 < len(chunk) else w.end
            parts = [f"{{\\c{hi}}}{t}{{\\c{s['primary_colour']}}}" if j == i else t
                     for j, t in enumerate(texts)]
            pop = "{\\fscx108\\fscy108\\t(0,90,\\fscx100\\fscy100)}" if i == 0 else ""
            out.append(f"Dialogue: 0,{ts(w.start)},{ts(max(end, w.start + 0.05))},Cap,,0,0,0,,{pop}{' '.join(parts)}")
    return "\n".join(out) + "\n"
