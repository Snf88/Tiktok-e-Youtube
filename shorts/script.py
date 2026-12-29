"""Turns a niche (or a queued topic) into a structured video script."""
from __future__ import annotations

import json
import re

from . import llm

SAMPLE_SCRIPT = {
    "topic": "The Dancing Plague of 1518",
    "title": "The Town That Couldn't Stop Dancing",
    "description": "In 1518, hundreds of people in Strasbourg danced for days. Some never stopped.",
    "tags": ["history", "mystery", "dancing plague", "strasbourg"],
    "hook_text": "THEY DANCED TO DEATH",
    "thumbnail_prompt": "close-up of a frightened young medieval woman dancing, crowd behind her",
    "hashtags": ["#dancingplague", "#strasbourg"],
    "scenes": [
        {"narration": "In July 1518, a woman stepped into a street in Strasbourg and started to dance.",
         "image_prompt": "medieval street in Strasbourg, a lone woman dancing, townspeople staring",
         "graphic": {"type": "date", "text": "JULY 1518"}},
        {"narration": "She did not stop. Not for hours. Not for days.",
         "image_prompt": "exhausted woman dancing at night under torchlight, medieval town"},
        {"narration": "Within a month, four hundred people had joined her, unable to stop.",
         "image_prompt": "crowd of medieval peasants dancing wildly in a town square",
         "graphic": {"type": "counter", "from": 1, "to": 400, "unit": "", "label": "DANCERS IN ONE MONTH"}},
        {"narration": "So what really happened? Tell me your theory in the comments.",
         "image_prompt": "old parchment manuscript with mysterious drawings of dancers, candlelight"},
    ],
}


def weekly_theme(cfg: dict, when=None) -> str | None:
    from datetime import date
    themes = cfg["channel"].get("weekly_themes") or []
    if not themes:
        return None
    return themes[(when or date.today()).isocalendar()[1] % len(themes)]


def weekly_theme_line(cfg: dict) -> str:
    t = weekly_theme(cfg)
    return (f' This week\'s theme is "{t}": pick a story that fits it. The video must make sense on its own '
            "(viewers may never see the others). Only if the story is too big for one short, end with "
            '"Part 2 tomorrow" and put "(Part 1)" in the title.') if t else ""


def build_prompt(cfg: dict, topic: str | None, avoid: list[str], winners: list[str] | None = None,
                 notes: list[str] | None = None) -> str:
    ch, v = cfg["channel"], cfg["video"]
    words = int(v["target_seconds"] * v["words_per_second"])
    subject = (f'The topic is fixed: "{topic}".' if topic else
               f'Pick ONE fascinating, little-known, TRUE topic in the niche "{ch["niche"]}". '
               "Prefer topics with a strong mystery or twist." + weekly_theme_line(cfg))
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
- image_prompt: in ENGLISH, describe ONLY what is shown (characters, place, action, period clothing). Do NOT
  mention any art style, medium, camera or lighting: the style is fixed by the channel. Re-describe recurring
  characters the same way in every scene (same age, hair, clothes) so they look consistent. No text, no living people.
- thumbnail_prompt: in ENGLISH, a close-up of the story's main character(s) FRONT AND CENTRE, big expressive faces,
  the key mysterious detail visible, simple background (owner rule: the main characters must be obvious at first glance).
- title: max 50 characters, one strong idea that leaves the best part unsaid (like "He Bet His Own Funeral"); no year, place or explanation; it must be true.
- description: 2-3 sentences for YouTube search: what the story is, main keywords, a question.
- tags: 5-10 lowercase keywords.
- hook_text: 3-6 word ALL CAPS line shown above the picture for the whole video and on the thumbnail. It must be instantly clear to someone who knows nothing about the story: name the subject (who/where) plus the mystery, e.g. "9 HIKERS FLED THEIR TENT. WHY?". No vague teasers, no names the viewer doesn't know yet.
- hashtags: 3-5 specific hashtags for this story (with #).
- graphic (optional, per scene, use in 2-3 scenes at most): an animated on-screen graphic for a key fact said in
  that scene. One of {{"type": "date", "text": "1947"}}, {{"type": "counter", "from": 0, "to": 23, "unit": "",
  "label": "CREW FOUND DEAD"}}, {{"type": "label", "text": "NO SURVIVORS"}}. Only facts stated in the narration.
- tiktok_caption: ready-to-paste TikTok caption. Line 1 starts with the words people would search for (the story's
  name, e.g. "The Great Emu War of 1932:") and ends on a curiosity hook (max 100 characters, can use 1 emoji); line 2
  asks viewers what they think; then 3-4 hashtags, mostly specific to the story plus #history (TikTok SEO 2026: the
  first words of the caption weigh most; no #fyp/#viral). Must match the narration's facts.

Reply with JSON only:
{{"topic": "...", "title": "...", "description": "...", "tags": ["..."], "hook_text": "...", "hashtags": ["#..."], "thumbnail_prompt": "...", "tiktok_caption": "...",
  "scenes": [{{"narration": "...", "image_prompt": "...", "graphic": null}}]}}"""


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
        from .motion import valid
        g = valid(s.get("graphic"))
        if g:
            s["graphic"] = g
        else:
            s.pop("graphic", None)
    script["scenes"] = scenes
    script["title"] = str(script["title"]).strip()[:95]
    script["tags"] = [str(t).strip().lstrip("#") for t in script["tags"]][:15]
    script["hook_text"] = " ".join(str(script.get("hook_text") or script["title"]).strip().upper().split())
    tags = [("#" + str(h).strip().lstrip("#")).replace(" ", "") for h in script.get("hashtags", [])]
    script["hashtags"] = [h for h in tags if len(h) > 1][:5]
    script["thumbnail_prompt"] = str(script.get("thumbnail_prompt") or script["scenes"][0]["image_prompt"])
    cap = str(script.get("tiktok_caption") or "").strip()
    if not cap or "#" not in cap:
        first = str(script.get("description", "")).split(".")[0].strip()
        cap = (f"{first}. What do you think happened? 👇\n\n"
               + " ".join(dict.fromkeys(script["hashtags"] + ["#history", "#mystery", "#unsolvedmysteries"])))
    script["tiktok_caption"] = tidy_caption(cap)[:2200]
    return script


GENERIC_TAGS = {"#fyp", "#foryou", "#foryoupage", "#viral", "#xyzbca", "#trending", "#fy", "#explore", "#shorts"}


COMMENT_PROMPT = "Did you know this one? Tell me below 👇"


def tidy_caption(cap: str, max_tags: int = 4) -> str:
    """TikTok caption: keep the text, then at most `max_tags` hashtags with generic ones (#fyp, #viral) removed.
    2026 TikTok SEO guides: 1-4 specific hashtags beat long generic lists; the first line carries the keywords."""
    cap = str(cap or "").strip()
    tags = list(dict.fromkeys(h.lower() for h in re.findall(r"#(?!\d+\b)\w+", cap)))
    text = re.sub(r"[ \t]*#(?!\d+\b)\w+", "", cap)
    text = "\n".join(line.rstrip() for line in text.splitlines()).strip()
    keep = [h for h in tags if h not in GENERIC_TAGS][:max_tags]
    if text and "?" not in text and "👇" not in text:  # TikTok pushes videos people comment on: always end on a question
        text = f"{text}\n{COMMENT_PROMPT}"
    return f"{text}\n\n{' '.join(keep)}".strip() if keep else text


def youtube_hashtags(specific: list, channel: list, n: int = 3) -> list:
    """YouTube shows the first 3 hashtags above the title and guides advise 2-3: the story's own tags first,
    then the channel's broad ones."""
    out = list(dict.fromkeys(("#" + str(h).lstrip("#")).lower() for h in list(specific)[:max(1, n - 1)] + list(channel)))
    return out[:n]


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


STOPWORDS = {"OF", "THE", "A", "AN", "TO", "AND", "OR", "IN", "ON", "AT", "FOR", "WITH", "FROM", "BY", "WHO", "THAT",
             "WHAT", "HOW", "WHY", "WHEN", "WHERE", "IS", "WAS", "WERE", "ARE", "THEIR", "HIS", "HER", "ITS", "THIS"}


def hook_ok(hook: str) -> bool:
    words = hook.rstrip("?!.").split()
    if not 2 <= len(words) <= 8:
        return False
    last = words[-1].strip(".,:;!?")
    return last not in STOPWORDS or (hook.endswith("?") and last in {"WHY", "HOW", "WHO", "WHAT", "WHERE", "WHEN"})


def fix_hook(sc: dict, cfg: dict, offline: bool = False) -> dict:
    """The hook is shown whole on the video and thumbnail: never cut mid-sentence (owner saw
    "WHAT HAPPENED TO THE CREW OF"). Ask the LLM for a complete short one; else shorten the title cleanly."""
    if hook_ok(sc["hook_text"]):
        return sc
    if not offline:
        try:
            r = llm.generate_json(
                "Write a complete, self-explanatory hook for a history Short, 3-6 words, ALL CAPS, naming who/where "
                "and the mystery, e.g. \"9 HIKERS FLED THEIR TENT. WHY?\". It must be a full phrase, never cut off. "
                f'Title: "{sc["title"]}". Return JSON {{"hook_text": "..."}}', cfg)
            hook = " ".join(str(r.get("hook_text", "")).upper().split())
            if hook_ok(hook):
                sc["hook_text"] = hook
                return sc
        except Exception as e:
            print(f"  hook fix via LLM failed: {str(e)[:120]}")
    sc["hook_text"] = " ".join(sc["title"].upper().split())  # the full title is short and never cut
    return sc


CONSISTENCY = """You check a history Short before it is published. The NARRATION is the source of truth.
Compare the title, hook_text (shown on the thumbnail and on screen), description, tiktok_caption and thumbnail_prompt
with it.
Any word that contradicts the narration or overstates it must be fixed (example of an error: hook says
"CREW VANISHED" while the narration says the crew was found dead). Keep the style and length rules: hook_text 3-6
words ALL CAPS, complete phrase; title under 70 characters. Change nothing that is already accurate.
Return JSON {{"ok": true/false, "problems": ["..."], "title": "...", "hook_text": "...", "description": "...",
"thumbnail_prompt": "...", "tiktok_caption": "...", "graphics_ok": true/false}}
Also check every scene "graphic" against the narration; list wrong ones in problems.
Narration:
{narration}
Current: {fields}"""


def fact_check(sc: dict, cfg: dict) -> dict:
    """Owner rule (12 Dec 2026): title and thumbnail text must match the story's facts."""
    fields = {k: sc[k] for k in ("title", "hook_text", "description", "thumbnail_prompt", "tiktok_caption") if k in sc}
    try:
        r = llm.generate_json(CONSISTENCY.format(narration=" ".join(x["narration"] for x in sc["scenes"]),
                                                 fields=json.dumps(fields, ensure_ascii=False)), cfg)
    except Exception as e:
        print(f"  fact check skipped: {str(e)[:120]}")
        return sc
    if r.get("problems"):
        print(f"  fact check fixed: {r['problems']}")
    for k in fields:
        v = str(r.get(k) or "").strip()
        if v:
            sc[k] = v
    sc["title"] = sc["title"][:95]
    sc["hook_text"] = " ".join(sc["hook_text"].upper().split())
    return fix_hook(sc, cfg)


def write_script(cfg: dict, topic: str | None, avoid: list[str], offline: bool = False,
                 winners: list[str] | None = None, notes: list[str] | None = None) -> dict:
    if offline:
        import copy
        return fix_hook(validate(copy.deepcopy(SAMPLE_SCRIPT), cfg), cfg, offline=True)
    draft = validate(llm.generate_json(build_prompt(cfg, topic, avoid, winners, notes), cfg), cfg)
    if not cfg["llm"].get("self_review", True):
        return fact_check(fix_hook(draft, cfg), cfg)
    return fact_check(fix_hook(self_review(draft, cfg, notes), cfg), cfg)
