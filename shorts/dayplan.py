"""Day-before delivery (owner's plan, 20 Dec 2026).

Every day the next day's four videos are made the evening before and sent to Telegram for approval (silence = approved):
YT1 and YT2 (English, YouTube, published automatically at publish.youtube.slots) and TT1 and TT2 (pt-BR TikTok series
episodes, the owner posts them from his phone). A ready folder takes part when its script.json has
"day": "YYYY-MM-DD" and "slot": "YT1" | "YT2" | "TT1" | "TT2".

The finished files are kept in a GitHub release named dia-YYYY-MM-DD (the next day's posting run and the copy to the
owner's PC read them from there). To hold a video back the owner writes "parar YT1" (or YT2, TT1, TT2) in Telegram.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import feedback, history, notify
from .media import even_loudness
from .script import COMMENT_PROMPT

# "parar YT1" = the next one; "parar YT1 2/1" = the one of 2 January (several days can be ready at once)
SLOT_RE = re.compile(r"parar\s*(yt|tt)\s*([12])(?:\s*(?:de|do dia|dia|do)?\s*(\d{1,2})\s*[/-]\s*(\d{1,2}))?", re.I)
WEEKDAYS = ("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo")


def pretty_day(day: str) -> str:
    """'2026-12-21' -> '21/12'."""
    return f"{day[8:10]}/{day[5:7]}"


def when(day: str) -> tuple[str, str]:
    """How to name the day of a video, and what to add to 'parar YT1' so that it means that day.
    '2026-12-21' -> ('Amanhã, 21/12', '') the day before, ('Segunda, 21/12', ' 21/12') when it is made earlier."""
    from zoneinfo import ZoneInfo
    d = datetime.strptime(day, "%Y-%m-%d").date()
    if d - datetime.now(ZoneInfo("Europe/Lisbon")).date() == timedelta(days=1):
        return f"Amanhã, {pretty_day(day)}", ""
    return f"{WEEKDAYS[d.weekday()]}, {pretty_day(day)}", f" {d.day}/{d.month}"


def slot_hour(cfg: dict, slot: str) -> str | None:
    """'YT1' -> '16:17' (publish.youtube.slots, UTC; Lisbon is UTC+0 in winter, converted anyway)."""
    if not slot.upper().startswith("YT"):
        return None
    slots = cfg["publish"]["youtube"].get("slots") or []
    i = int(slot[2:]) - 1
    if i >= len(slots):
        return None
    from zoneinfo import ZoneInfo
    hh, mm = (int(x) for x in str(slots[i]).split(":"))
    now = datetime.now(timezone.utc).replace(hour=hh, minute=mm, second=0, microsecond=0)
    return now.astimezone(ZoneInfo("Europe/Lisbon")).strftime("%H:%M")


def asset_name(day: str, slot: str, title: str, ext: str) -> str:
    """Release asset name (GitHub turns spaces into dots, so no spaces): 2026-12-21_YT1_<slug>.mp4"""
    from .pipeline import slug
    return f"{day}_{slot.upper()}_{slug(title)}.{ext}"


def announce(meta: dict, cfg: dict) -> None:
    """Telegram for one video of a coming day: header, cover, video, and for TikTok the caption to paste."""
    day, slot = meta["day"], meta["slot_label"].upper()
    label, extra = when(day)
    if slot.startswith("YT"):
        head = (f"📅 {label} · {slot} (YouTube)\n{meta['title']}\n"
                f"Sai sozinho às {slot_hour(cfg, slot)}. Se não disseres nada, fica aprovado. "
                f"Para travar, escreve: parar {slot}{extra}")
    else:
        head = (f"📅 {label} · {slot} (TikTok)\n{meta['title']}\n"
                f"Publicas tu no TikTok com a legenda que vem a seguir. Para travar, escreve: parar {slot}{extra}")
    notify.send_text(head)
    notify.send_photo(meta["thumbnail"], f"{slot} · capa")
    from .pipeline import slug
    notify.send_video(meta["video"], f"{slot} · {meta['title']}", name=f"{day}-{slot}-{slug(meta['title'])}.mp4")
    if slot.startswith("TT") and meta.get("tiktok_caption"):
        cap = meta["tiktok_caption"]
        if str(meta.get("language", "")).startswith("pt"):  # older sidecars: no English question under a Portuguese caption
            cap = cap.replace("\n" + COMMENT_PROMPT, "")
        notify.send_text(cap)


def stash(root: Path = Path("output")) -> int:
    """Upload every finished day/slot video under root to its dia-<day> release. Needs gh and GH_TOKEN."""
    n = 0
    for mf in sorted(root.glob("*/metadata.json")):
        meta = json.loads(mf.read_text(encoding="utf-8"))
        day, slot = meta.get("day"), meta.get("slot_label")
        if not (day and slot) or not Path(meta["video"]).exists():
            continue
        try:
            even_loudness(meta["video"])
        except Exception as e:  # a quiet video is better than none
            print(f"  loudness not evened: {e}")
        tag, tmp = f"dia-{day}", mf.parent / "stash"
        tmp.mkdir(exist_ok=True)
        files = []
        for src, ext in ((meta["video"], "mp4"), (meta["thumbnail"], "jpg")):
            dst = tmp / asset_name(day, slot, meta["title"], ext)
            dst.write_bytes(Path(src).read_bytes())
            files.append(str(dst))
        side = tmp / asset_name(day, slot, meta["title"], "json")
        side.write_text(json.dumps({k: v for k, v in meta.items() if k not in ("video", "thumbnail")},
                                   indent=2, ensure_ascii=False), encoding="utf-8")
        files.append(str(side))
        if subprocess.run(["gh", "release", "view", tag], capture_output=True).returncode != 0:
            subprocess.run(["gh", "release", "create", tag, "--title", f"Vídeos de {day}", "--notes",
                            "Vídeos do dia (YT = YouTube em inglês, TT = TikTok em brasileiro). Criado pelo daily-video.",
                            "--prerelease"], check=True)
        subprocess.run(["gh", "release", "upload", tag, *files, "--clobber"], check=True)
        print(f"  stashed {slot} of {day} in release {tag}")
        n += 1
    return n


def cover(folder: Path, out: Path) -> Path:
    """The cover of a toon folder, drawn again without rendering its video."""
    from . import flat, pipeline, script
    from .config import load_config
    from .thumbnail import make_thumbnail
    sc = json.loads((folder / "script.json").read_text(encoding="utf-8"))
    cfg = pipeline.merge(load_config(), sc.get("config_overrides") or {})
    cfg = pipeline.merge(cfg, (cfg.get("looks") or {}).get(sc.get("look") or "", {}))
    sc = script.fix_hook(sc, cfg)
    art = out.with_name("art.jpg")
    if not flat.still(flat.toon_scenes(sc, folder, cfg)[1], cfg, art):
        raise RuntimeError(f"no cover for {folder}")
    return make_thumbnail(art, sc["hook_text"], cfg, out)


def resend(cfg: dict, day: str, slots: list[str], covers: bool = False) -> None:
    """Send videos of the dia-<day> release to Telegram again, without rendering them. covers = first draw every
    cover of that day again from the repository, replace it in the release and send the new one."""
    tag, work = f"dia-{day}", Path("output") / f"resend-{day}"
    work.mkdir(parents=True, exist_ok=True)
    slots = [s.upper() for s in slots]
    if covers:
        for sf in sorted(Path("assets").glob("flat*/*/script.json")):
            sc = json.loads(sf.read_text(encoding="utf-8"))
            if sc.get("day") != day or sc.get("look") != "toon":
                continue
            slot = sc["slot"].upper()
            new = cover(sf.parent, work / asset_name(day, slot, sc["title"], "jpg"))
            subprocess.run(["gh", "release", "upload", tag, str(new), "--clobber"], check=True)
            print(f"  new cover: {slot}")
            if slot not in slots:
                notify.send_photo(str(new), f"{slot} · capa nova (substitui a anterior)")
    for slot in slots:
        d = work / slot
        subprocess.run(["gh", "release", "download", tag, "--pattern", f"{day}_{slot}_*", "--dir", str(d), "--clobber"],
                       check=True)
        meta = json.loads(next(d.glob("*.json")).read_text(encoding="utf-8"))
        meta["video"], meta["thumbnail"] = str(next(d.glob("*.mp4"))), str(next(d.glob("*.jpg")))
        if even_loudness(meta["video"]):
            subprocess.run(["gh", "release", "upload", tag, meta["video"], "--clobber"], check=True)
            print(f"  louder: {slot}")
        announce(meta, cfg)
        print(f"  telegram: sent {slot}")


def stopped(slot: str, day: str) -> bool:
    """Did the owner write 'parar <slot>' in Telegram yesterday or today, or 'parar <slot> <day>/<month>' at any time
    in the last two weeks?"""
    d = datetime.strptime(day, "%Y-%m-%d")
    prev, oldest = ((d - timedelta(days=n)).strftime("%Y-%m-%d") for n in (1, 14))
    for n in feedback.load().get("notes", []):
        date = n.get("date") or ""
        if not oldest <= date <= day:
            continue
        for m in SLOT_RE.finditer(n.get("text", "")):
            if f"{m.group(1)}{m.group(2)}".upper() != slot.upper():
                continue
            if (int(m.group(3)), int(m.group(4))) == (d.day, d.month) if m.group(3) else date in (prev, day):
                return True
    return False


def post(cfg: dict, index: int, day: str | None = None) -> dict:
    """Publish today's YT<index> from the dia-<today> release on YouTube and tell the owner in Telegram."""
    from . import youtube
    day = day or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    slot = f"YT{index}"
    try:
        print(f"feedback notes added: {feedback.collect(ack=True)}")
    except Exception as e:
        print(f"  feedback skipped: {e}")
    if any(e.get("day") == day and e.get("slot") == slot for e in history.load(cfg)):
        print(f"{slot} of {day} already published")
        return {"skipped": True}
    if stopped(slot, day):
        print(f"{slot} of {day} held back by the owner")
        if notify.configured():
            notify.send_text(f"⏸️ {slot} de hoje não foi publicado, como pediste.")
        return {"stopped": True}
    work = Path("output") / f"post-{day}-{slot}"
    work.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["gh", "release", "download", f"dia-{day}", "--pattern", f"{day}_{slot}_*", "--dir", str(work),
                        "--clobber"], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"no {slot} for {day} in release dia-{day}: {r.stderr.strip()[:300]}")
    side = next(work.glob("*.json"))
    meta = json.loads(side.read_text(encoding="utf-8"))
    meta["video"], meta["thumbnail"] = str(next(work.glob("*.mp4"))), str(next(work.glob("*.jpg")))
    meta.pop("publish_at", None)
    vid = youtube.upload(meta["video"], meta, cfg)
    from zoneinfo import ZoneInfo
    hour = datetime.now(ZoneInfo("Europe/Lisbon")).strftime("%H:%M")
    print(f"  youtube: https://youtube.com/shorts/{vid}")
    history.add(cfg, {"topic": meta.get("topic"), "title": meta["title"], "youtube_id": vid, "day": day, "slot": slot,
                      **({"experiment": meta["experiment"]} if meta.get("experiment") else {})})
    if notify.configured():
        notify.send_text(f"✅ Vídeo {index} do dia ({meta['title']}) postado às {hour}\nhttps://youtube.com/shorts/{vid}")
    return {"youtube_id": vid}
