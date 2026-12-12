"""Turns a niche (or a queued topic) into a structured video script."""
from __future__ import annotations

import json

from . import llm

SAMPLE_SCRIPT = {
    "topic": "The Dancing Plague of 1518",
    "title": "The Town That Couldn't Stop Dancing",
    "description": "In 1518, hundreds of people in Strasbourg danced for days. Some never stopped.",
    "tags": ["history", "mystery", "dancing plague", "strasbourg"],
    "hook_text": "THEY DANCED TO DEATH",
    "hashtags": ["#dancingplague", "#strasbourg"],
    "scenes": [
        {"narration": "In July 1518, a woman stepped into a street in Strasbourg and started to dance.",
         "image_prompt": "medieval street in Strasbourg, a lone woman dancing, townspeople staring"},
        {"narration": "She did not stop. Not for hours. Not for days.",
         "image_prompt": "exhausted woman dancing at night under torchlight, medieval town"},
        {"narration": "Within a month, four hundred people had joined her, unable to stop.",
         "image_prompt": "crowd of medieval peasants dancing wildly in a town square"},
        {"narration": "So what really happened? Tell me your theory in the comments.",
         "image_prompt": "old parchment manuscript with mysterious drawings of dancers, candlelight"},
    ],
}


def build_prompt(cfg: dict, topic: str | None, avoid: list[str], winners: list[str] | None = None,
                 notes: list[str] | None = None) -> str:
    ch, v = cfg["channel"], cfg["video"]
    words = int(v["target_seconds"] * v["words_per_second"])
    subject = (f'The topic is fixed: "{topic}".' if topic else
               f'Pick ONE fascinating, little-known, TRUE topic in the niche "{ch["niche"]}". '
               "Prefer topics with a strong mystery or twist.")
    avoid_txt = "\n".join(f"- {t}" for t in avoid[-80:]) or "- (none yet)"
    win_txt = ("\nOur best performing videos so far (learn from their angle and tone, do not repeat them):\n"
               + "\n".join(f"- {w}" for w in winners)) if winners else ""
    notes_txt = ("\nThe channel owner's feedback on past videos. Follow it strictly, newest wins:\n"
                 + "\n".join(f"- {n}" for n in notes)) if notes else ""
    return f"""You write viral faceless short videos (YouTube Shorts / TikTok).
Language for ALL text fields: {ch["language"]}.
Audience: {ch["audience"]}.
Style: {ch["style"]}
{subject}
Do NOT repeat any of these past topics:
{avoid_txt}
{win_txt}{notes_txt}
Rules:
- Total narration about {words} words, split into exactly {v["scenes"]} scenes.
- Scene 1 is the hook: one punchy sentence that creates curiosity in under 3 seconds.
- Short spoken sentences, no emojis, no hashtags, no stage directions in narration.
- Only well-documented facts; say "historians believe" when uncertain.
- Last scene ends with a question that invites comments.
- image_prompt: a concrete visual description in ENGLISH for an AI image generator, no text in image,
  no real living people.
- title: max 70 characters, curiosity-driven, no clickbait lies.
- description: 2-3 sentences for YouTube search: what the story is, main keywords, a question.
- tags: 5-10 lowercase keywords.
- hook_text: 2-5 word ALL CAPS teaser for the thumbnail and the opening frame (not the same as the title).
- hashtags: 3-5 specific hashtags for this story (with #).

Reply with JSON only:
{{"topic": "...", "title": "...", "description": "...", "tags": ["..."], "hook_text": "...", "hashtags": ["#..."],
  "scenes": [{{"narration": "...", "image_prompt": "..."}}]}}"""


def validate(script: dict, cfg: dict) -> dict:
    for k in ("topic", "title", "description", "tags", "scenes"):
        if k not in script:
            raise ValueError(f"script missing '{k}'")
    scenes = [s for s in script["scenes"] if str(s.get("narration", "")).strip()]
    if len(scenes) < 3:
        raise ValueError("script has fewer than 3 scenes")
    for s in scenes:
        s["narration"] = " ".join(str(s["narration"]).split())
        s.setdefault("image_prompt", script["topic"])
    script["scenes"] = scenes
    script["title"] = str(script["title"]).strip()[:95]
    script["tags"] = [str(t).strip().lstrip("#") for t in script["tags"]][:15]
    hook = str(script.get("hook_text") or script["title"]).strip().upper()
    script["hook_text"] = " ".join(hook.split()[:6])
    tags = [("#" + str(h).strip().lstrip("#")).replace(" ", "") for h in script.get("hashtags", [])]
    script["hashtags"] = [h for h in tags if len(h) > 1][:5]
    return script


REVIEW = """You are a strict editor for viral history Shorts. Improve this script and return the SAME JSON shape.
Check and fix: hook in the first sentence (under 12 words, creates curiosity); facts stated carefully (no invented
names, dates or numbers; say "historians believe" when unsure); short spoken sentences; about {words} words over
exactly {scenes} scenes; last scene ends with a question; image_prompt is concrete, visual, no text, no living people;
title under 70 characters; nothing that breaks YouTube policies.
{notes}
Script:
{script}"""


def self_review(sc: dict, cfg: dict, notes: list[str] | None) -> dict:
    v = cfg["video"]
    prompt = REVIEW.format(words=int(v["target_seconds"] * v["words_per_second"]), scenes=v["scenes"],
                           notes=("Owner feedback to respect:\n" + "\n".join(f"- {n}" for n in notes)) if notes else "",
                           script=json.dumps(sc, ensure_ascii=False))
    try:
        return validate(llm.generate_json(prompt, cfg), cfg)
    except Exception as e:  # keep the first draft if the review fails
        print(f"  self-review skipped: {str(e)[:150]}")
        return sc


def write_script(cfg: dict, topic: str | None, avoid: list[str], offline: bool = False,
                 winners: list[str] | None = None, notes: list[str] | None = None) -> dict:
    if offline:
        import copy
        return validate(copy.deepcopy(SAMPLE_SCRIPT), cfg)
    draft = validate(llm.generate_json(build_prompt(cfg, topic, avoid, winners, notes), cfg), cfg)
    if not cfg["llm"].get("self_review", True):
        return draft
    return self_review(draft, cfg, notes)
