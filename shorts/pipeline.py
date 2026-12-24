"""End-to-end: topic -> script -> voice -> images -> captions -> MP4 -> publish."""
from __future__ import annotations

import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

from . import feedback, history, images, notify, script, stats, subtitles, tiktok, tts, youtube
from .thumbnail import make_thumbnail
from .config import ROOT
from .media import duration
from .render import render
from .tts import Word


def slug(text: str) -> str:
    import unicodedata
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()  # "Sibéria" -> "siberia"
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:50] or "video"


def merge(base: dict, extra: dict) -> dict:
    """Copy of `base` with `extra` laid over it, nested dicts merged key by key."""
    out = dict(base)
    for k, v in extra.items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def per_day(cfg: dict, day: str) -> int:
    """Scheduled videos allowed on `day`: publish.per_day, or publish.per_day_on[day] for a one-off change."""
    pub = cfg.get("publish", {})
    return int((pub.get("per_day_on") or {}).get(day, pub.get("per_day", 1)))


def pick_voice(cfg: dict, sc: dict) -> dict:
    """Owner wants different voices across videos: voice.rotation lists the ones he picked.
    The choice depends only on the title, so a preview and the published video use the same voice."""
    import zlib
    rot = [r for r in (cfg["voice"].get("rotation") or []) if isinstance(r, dict) and r.get("name")]
    fixed = sc.get("voice") if isinstance(sc.get("voice"), dict) else None
    choice = fixed or (rot[zlib.crc32(sc["title"].encode()) % len(rot)] if rot else None)
    if not choice or cfg["voice"].get("engine") == "silent":
        return cfg
    print(f"  voice: {choice['name']}")
    return {**cfg, "voice": {**cfg["voice"], **{k: choice[k] for k in ("name", "rate", "pitch", "engine", "speed") if k in choice}}}


def tiktok_voice(cfg: dict, sc: dict) -> dict | None:
    """The VoxCPM2 voice of a TikTok episode (owner, 24 Dec 2026): one per day, so TT1 and TT2 can be compared."""
    from datetime import date
    v, day = cfg["voice"], str(sc.get("day") or "")
    voices = v.get("tiktok_rotation") or []
    if (not voices or v.get("engine") == "silent" or not str(sc.get("slot") or "").upper().startswith("TT")
            or day < str(v.get("tiktok_from", ""))):
        return None
    return voices[date.fromisoformat(day).toordinal() % len(voices)]


def record_voices(cfg: dict, sc: dict, audios: list[Path]) -> list[tuple[float, list[Word]]]:
    """(seconds, word times) of every scene. If the TikTok voice fails, the WHOLE video uses the usual voice."""
    texts, voice = [s["narration"] for s in sc["scenes"]], tiktok_voice(cfg, sc)
    if voice:
        from . import vox
        try:
            timed = vox.speak(texts, voice, audios)
            print(f"  voice: {voice['name']} (VoxCPM2)")
            return [(duration(a), [Word(*w) for w in words]) for a, words in zip(audios, timed)]
        except Exception as e:  # never lose a video because of the voice
            print(f"::warning::TikTok voice {voice['name']} failed ({str(e)[:200]}); using the usual voice")
    cfg = pick_voice(cfg, sc)
    return [tts.synthesize(t, cfg, a) for t, a in zip(texts, audios)]  # Edge is deterministic: same text, same voice


def rotate_music(cfg: dict, sc: dict) -> dict:
    """Owner, 24 Dec 2026: every day's videos rotate between the tracks he picked (it wins over the music_file copied
    into script.json). TT1 and TT2 share the day's track, so they can be compared; YT1 and YT2 get different ones."""
    from datetime import date
    v, day, slot = cfg["video"], str(sc.get("day") or ""), str(sc.get("slot") or "").upper()
    files = v.get("music_rotation") or []
    start = (v.get("music_rotation_from") or {}).get(slot[:2])
    if not files or not start or day < str(start):
        return cfg
    pick = files[(date.fromisoformat(day).toordinal() + (2 if slot == "YT2" else 0)) % len(files)]
    print(f"  music: {pick}")
    return {**cfg, "video": {**v, "music_file": pick, "music_duck": True,
                             "music_volume": v.get("music_rotation_volume", v["music_volume"])}}


def make_video(cfg: dict, topic: str | None = None, offline: bool = False, out_root: Path | None = None,
               revise: Path | None = None) -> dict:
    """revise = folder of an earlier video (its script.json, plus images/voice if kept): re-render THAT video
    with today's code and rules instead of writing a new one (owner asked: fixes, not a brand-new video)."""
    if offline:
        cfg = {**cfg, "voice": {**cfg["voice"], "engine": "silent"},
               "images": {**cfg["images"], "providers": ["placeholder"]}}
    queued = None
    if not topic and not offline:
        topic = queued = history.pop_queued_idea(cfg, consume=False)

    if revise:
        print(f"[1/5] script (revising {revise.name})")
        sc = json.loads((revise / "script.json").read_text(encoding="utf-8"))
        cfg = merge(cfg, sc.get("config_overrides") or {})  # e.g. a pt-BR version: language, hashtags, voice fallback
        cfg = merge(cfg, (cfg.get("looks") or {}).get(sc.get("look") or "", {}))  # e.g. "toon": full-screen, own captions
        cfg = rotate_music(cfg, sc)
        sc = script.fix_hook(sc, cfg)
    else:
        print(f"[1/5] script (topic: {topic or 'AI choice'})")
        winners = [] if offline else stats.top_topics(cfg)
        notes = [] if offline else feedback.recent_notes()
        sc = script.write_script(cfg, topic, history.recent_titles(cfg), offline=offline, winners=winners,
                                 notes=notes)

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    work = (out_root or ROOT / "output") / f"{stamp}-{slug(sc['title'])}"
    work.mkdir(parents=True, exist_ok=True)

    print("[2/5] voice")
    audios = [work / f"voice_{i:02d}.mp3" for i in range(len(sc["scenes"]))]
    gap = cfg["video"].get("scene_gap", 0.15)
    t0, all_words, scenes = 0.0, [], []
    for audio, (secs, words) in zip(audios, record_voices(cfg, sc, audios)):
        seconds = secs + gap
        all_words += [Word(w.start + t0, w.end + t0, w.text) for w in words]
        scenes.append({"audio": audio, "seconds": seconds,
                       "words": [[w.text, round(w.start, 3), round(w.end, 3)] for w in words]})
        t0 += seconds

    print("[3/5] images")
    from . import flat
    # A folder with its own scenes (assets/flat/<slug> or a translated copy in assets/flat-ptbr/<slug>) uses them.
    flat_dir = revise if revise and (revise / "scene_00.html").exists() else flat.scene_dir(slug(sc["title"]))
    toon = flat.toon_scenes(sc, revise, cfg)
    video_seed = sc.get("seed") or int(datetime.now(timezone.utc).strftime("%Y%m%d")) % 100000
    sc["seed"] = video_seed
    for i, s in enumerate(sc["scenes"]):
        s["_seed"] = video_seed
        img = work / f"img_{i:02d}.jpg"
        old = revise / img.name if revise else None
        if old and old.exists():
            shutil.copy(old, img)
            src = "kept from the earlier version"
        else:
            src = images.fetch_image(s, cfg, img, i)
        scenes[i]["image"] = img
        scenes[i]["graphic"] = s.get("graphic")
        if toon:
            scenes[i]["flat"], scenes[i]["graphic"] = toon[0][i], None
            src = f"toon scene {toon[0][i].art}"
        elif flat_dir and (flat_dir / f"scene_{i:02d}.html").exists():
            scenes[i]["flat"] = flat_dir / f"scene_{i:02d}.html"
            scenes[i]["graphic"] = None  # the flat scene draws its own dates and labels
            src += " + style B scene"
        print(f"  scene {i + 1}: {src}")

    (work / "script.json").write_text(json.dumps({**sc, "scenes": [{k: v for k, v in x.items() if k != "_seed"}
                                                                    for x in sc["scenes"]]},
                                                 indent=2, ensure_ascii=False), encoding="utf-8")
    print("[4/5] render")
    ass = work / "subs.ass"
    ass.write_text(subtitles.build_ass(all_words, cfg, sc["hook_text"]), encoding="utf-8")
    final = render(scenes, ass, {**cfg, "_title": sc["title"]}, work, work / "final.mp4")
    thumb_img = work / "thumb_art.jpg"
    if toon and flat.still(toon[1], cfg, thumb_img):
        pass
    elif flat_dir and (flat_dir / "thumb.html").exists() and flat.still(flat_dir / "thumb.html", cfg, thumb_img):
        pass
    elif revise and (revise / thumb_img.name).exists():
        shutil.copy(revise / thumb_img.name, thumb_img)
    else:
        try:
            images.fetch_image({"image_prompt": sc["thumbnail_prompt"], "_full_frame": True, "_seed": video_seed},
                               cfg, thumb_img, 99)
        except Exception as e:
            print(f"  thumbnail art failed ({e}); using scene 1")
            thumb_img = scenes[0]["image"]
    thumb = make_thumbnail(thumb_img, sc["hook_text"], cfg, work / "thumbnail.jpg")

    hashtags = script.youtube_hashtags(sc.get("hashtags", []), cfg["channel"].get("hashtags", []),
                                       int(cfg["channel"].get("max_hashtags", 3)))
    tag_line = " ".join(hashtags)
    for s in sc["scenes"]:
        s.pop("_seed", None)
    meta = {**{k: sc[k] for k in ("topic", "title", "description", "tags", "hook_text")},
            "tiktok_caption": (script.tidy_caption(sc.get("tiktok_caption", ""))
                               + (music_credit({**cfg, "_title": sc["title"]}) if sc.get("tiktok_caption") else "")),
            "experiment": sc.get("experiment", ""),  # owner rule 12: the deliberate improvement this video tests
            "hashtags": hashtags,
            "full_description": f"{sc['description']}\n\n{tag_line}" + music_credit({**cfg, "_title": sc["title"]}),
            "caption": f"{sc['title']} {tag_line}",
            "language": cfg["channel"].get("language", "en"), "order": sc.get("order"),
            "day": sc.get("day"), "slot_label": sc.get("slot"),  # day-before delivery (shorts/dayplan.py)
            "seconds": round(t0, 1), "video": str(final), "thumbnail": str(thumb), "queued": queued}
    (work / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"done: {final} ({meta['seconds']}s)")
    return meta


def music_credit(cfg: dict) -> str:
    """CC BY music must be credited in the description: the credit line of the track this title uses (same pick as render)."""
    from .render import pick_music
    m = pick_music(cfg)
    if not m:
        return ""
    cf = m.parent / "CREDITS.json"
    credits = json.loads(cf.read_text(encoding="utf-8")) if cf.exists() else {}
    return f"\n\nMusic: {credits[m.name]}" if m.name in credits else ""


def slot_time(cfg: dict, index: int, now=None) -> str | None:
    """Owner, 20 Dec 2026: both of the day's videos must be in Telegram by 08:00 Lisbon. The morning run makes them
    all and schedules each YouTube upload for its afternoon slot (publish.youtube.slots, UTC). None = publish now."""
    from datetime import datetime, timezone
    slots = cfg["publish"]["youtube"].get("slots") or []
    if not cfg["publish"].get("morning") or index >= len(slots):
        return None
    now = now or datetime.now(timezone.utc)
    hh, mm = (int(x) for x in str(slots[index]).split(":"))
    at = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    return at.strftime("%Y-%m-%dT%H:%M:%SZ") if at > now else None


def lisbon(iso: str) -> str:
    """'2026-12-21T16:17:00Z' -> '16:17' in Lisbon time (the owner's clock)."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=ZoneInfo("UTC")).astimezone(
        ZoneInfo("Europe/Lisbon")).strftime("%H:%M")


def publish(meta: dict, cfg: dict) -> dict:
    print("[5/5] publish")
    pub, results = cfg["publish"], {}
    if pub["youtube"].get("enabled") and youtube.configured():
        try:
            results["youtube_id"] = youtube.upload(meta["video"], meta, cfg)
            print(f"  youtube: https://youtube.com/shorts/{results['youtube_id']}")
        except Exception as e:
            results["youtube_error"] = str(e)[:300]
            print(f"  youtube failed: {e}")
    if pub["tiktok"].get("enabled") and tiktok.configured():
        try:
            results["tiktok_publish_id"] = tiktok.upload(meta["video"], meta, cfg)
        except Exception as e:
            results["tiktok_error"] = str(e)[:300]
            print(f"  tiktok failed: {e}")
    import os
    if os.environ.get("NO_TELEGRAM"):
        print("  telegram: skipped (already sent earlier)")
    elif pub["telegram"].get("enabled") and notify.configured() and meta.get("day") and meta.get("slot_label"):
        from . import dayplan
        try:
            dayplan.announce(meta, cfg)
            results["telegram"] = "sent"
            print("  telegram: sent")
        except Exception as e:
            results["telegram_error"] = str(e)[:300]
            print(f"  telegram failed: {e}")
    elif pub["telegram"].get("enabled") and notify.configured():
        try:
            yt = f"\nYouTube: https://youtube.com/shorts/{results['youtube_id']}" if "youtube_id" in results else ""
            if meta.get("publish_at"):
                when = lisbon(meta["publish_at"])
                notify.send_text(f"🕗 Vídeo {meta.get('slot', 1)} de hoje: {meta['title']}\n"
                                 f"YouTube: fica público sozinho às {when} (hora de Lisboa); até lá podes pôr a capa.\n"
                                 f"TikTok: publica-o às {when} com a legenda que vem a seguir.")
            if meta.get("previewed") and not meta.get("publish_at"):  # owner already got this video as a preview: no duplicate, just today's reminder
                notify.send_text(f"📅 Hoje sai: {meta['title']}\nO vídeo já te foi enviado antes como "
                                 f"pré-visualização. Publica-o no TikTok com a legenda abaixo.{yt}")
            if meta.get("language") == "pt-BR":  # 17 Dec 2026: Brazilian versions are for TikTok only
                n = f" n.º {meta['order']}" if meta.get("order") else ""
                notify.send_text(f"🇧🇷 Vídeo em português do Brasil{n}, só para o TikTok: {meta['title']}")
            cover_note = "Capa / thumbnail (TikTok)"
            if "youtube_id" in results:
                cover_note = shorts_cover_steps(results["youtube_id"], bool(meta.get("youtube_thumbnail")))
            notify.send_photo(meta["thumbnail"], cover_note)  # always: the TikTok cover, and the YouTube one if needed
            if not meta.get("previewed") or meta.get("publish_at"):  # the morning run always sends the file itself
                notify.send_video(meta["video"], f"{meta['caption']}{yt}\n\n"
                                  "Feedback? Responde a este vídeo (ex.: 👍 / 👎 voz rápida / mais imagens) "
                                  "e o próximo já aplica.", name=f"{slug(meta['title'])}.mp4")
            if meta.get("tiktok_caption"):  # owner rule: TikTok caption always ready to copy
                notify.send_text(meta["tiktok_caption"])
                if pub["telegram"].get("tiktok_tips"):
                    notify.send_text(TIKTOK_TIPS)
            results["telegram"] = "sent"
            print("  telegram: sent")
        except Exception as e:
            results["telegram_error"] = str(e)[:300]
            print(f"  telegram failed: {e}")
    return results


def shorts_cover_steps(video_id: str, api_ok: bool) -> str:
    """Telegram note sent with the cover after every YouTube upload.

    The Data API's thumbnails.set only changes the 16:9 thumbnail (search, desktop home). The vertical cover in the
    channel's Shorts grid and the Shorts shelf (i.ytimg.com/vi/<id>/oar2.jpg) stays a frame YouTube picks from the
    video, and no API can change it (checked 16 Dec 2026: the API said "set" for tCR_vThtDbQ, the grid still showed a
    video frame). So the owner sets it by hand every time, and the note must say so even when the API call worked."""
    first = ("✅ Capa posta pela API nas pesquisas do YouTube." if api_ok
             else "⚠️ O YouTube recusou a capa pela API.")
    return (f"{first}\n👉 Falta 1 passo teu (a API não chega à grelha de Shorts): guarda esta imagem e põe-na à mão.\n"
            "Telemóvel: app YouTube > abre o Short > ✏️ (lápis) > Editar capa > Galeria > escolhe esta imagem > Guardar.\n"
            "Computador: studio.youtube.com > Conteúdo > Shorts > este vídeo > Miniatura > Carregar > Guardar.\n"
            f"Vídeo: https://youtube.com/shorts/{video_id}")


# Sent after the TikTok caption (17 Dec 2026: every TikTok stops near 150 views, the first test batch).
TIKTOK_TIPS = ("📱 TikTok: capa = a imagem acima (Editar capa > Carregar). Na 1.ª hora responde a cada "
               "comentário e não apagues nem repostes vídeos fracos.")


def daily(cfg: dict, topic: str | None = None, do_publish: bool = True, revise: Path | None = None) -> dict:
    import os
    from datetime import datetime, timezone
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if (os.environ.get("GITHUB_EVENT_NAME") == "schedule" and not revise
            and sum(e.get("date") == today for e in history.load(cfg)) >= per_day(cfg, today)):
        print(f"today's videos are already made ({today}); the scheduled run skips")
        return {"skipped": True}
    if not os.environ.get("NO_LEARNING"):  # test-branch runs leave stats and Telegram messages to the main runs
        print(f"stats updated for {stats.refresh(cfg)} videos")
        print(f"feedback notes added: {feedback.collect(ack=True)}")
    ready = None
    if not revise and not topic:  # a style-B video already made by hand for the next queued topic
        from . import flat
        ready = flat.ready_for(history.pop_queued_idea(cfg, consume=False))
        if ready:
            print(f"using the ready-made video in {ready}")
    meta = make_video(cfg, topic=topic, revise=revise or ready)
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and not revise:
        made = sum(e.get("date") == today for e in history.load(cfg))
        meta["slot"] = made + 1
        meta["publish_at"] = slot_time(cfg, made)
    if ready:
        meta["queued"] = meta.get("queued") or meta["topic"]
        meta["previewed"] = bool(json.loads((ready / "script.json").read_text(encoding="utf-8")).get("previewed"))
    results = publish(meta, cfg) if do_publish else {}
    if revise:
        return {**meta, **results}  # same story, already in history
    if meta.get("queued") and not topic:
        history.pop_queued_idea(cfg, consume=True)
    history.add(cfg, {"topic": meta["topic"], "title": meta["title"], **results,
                      **({"experiment": meta["experiment"]} if meta.get("experiment") else {})})
    if "(part 1)" in meta["title"].lower():
        history.queue_first(cfg, f'Part 2 of "{meta["title"].replace("(Part 1)", "").strip()}": continue and finish '
                                 "the same story; recap part 1 in one sentence; put (Part 2) in the title")
    return {**meta, **results}
