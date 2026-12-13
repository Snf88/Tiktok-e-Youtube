"""Learning loop: the owner's Telegram replies become rules for the next scripts.

The owner answers the daily video in Telegram (e.g. "👎 voice too fast", "👍 great hook", "more Portuguese history").
Each run reads new messages with getUpdates (free), stores them in data/feedback.json and the script prompt
includes the most recent notes. A short self-review pass then checks each new script against them."""
from __future__ import annotations

import json
from datetime import datetime, timezone

from . import notify
from .config import ROOT

FILE = ROOT / "data" / "feedback.json"


def load() -> dict:
    if FILE.exists():
        return json.loads(FILE.read_text(encoding="utf-8"))
    return {"offset": 0, "rules": [], "notes": []}


def save(data: dict) -> None:
    FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


TIKTOK = ROOT / "data" / "tiktok_stats.json"


def _lisbon(ts: int) -> str:
    from zoneinfo import ZoneInfo
    return datetime.fromtimestamp(ts, ZoneInfo("Europe/Lisbon")).strftime("%d/%m às %H:%M")


def _tiktok_numbers(text: str) -> dict | None:
    """Owner reports TikTok numbers by hand (no free API): "tiktok 1200 views 35 seguidores"."""
    import re
    if "tiktok" not in text.lower():
        return None
    def num(label: str) -> int | None:
        m = re.search(r"(\d[\d.,]*)\s*(?:" + label + ")", text.lower())
        return int(m.group(1).replace(".", "").replace(",", "")) if m else None

    views = num("views|visualiza")
    if views is None:  # old short form: "tiktok 1200 ..." (first number)
        nums = re.findall(r"\d[\d.,]*", text)
        if not nums:
            return None
        views = int(nums[0].replace(".", "").replace(",", ""))
    out = {"views": views}
    for key, label in (("likes", "likes|gostos"), ("followers", "seguidores|followers|subs")):
        v = num(label)
        if v is not None:
            out[key] = v
    out["note"] = text.strip()[:120]
    return out


def collect(ack: bool = False) -> int:
    """Pull new Telegram messages from the owner's chat into feedback.json. Returns how many were added.
    ack=True answers each one in Telegram ("Recebido ...") so the owner knows it was read (owner rule)."""
    if not notify.configured():
        return 0
    import requests

    data = load()
    try:
        r = requests.get(notify._api("getUpdates"), params={"offset": data["offset"], "timeout": 0}, timeout=30)
        r.raise_for_status()
        updates = r.json().get("result", [])
    except Exception as e:
        print(f"  feedback skipped: {e}")
        return 0
    added = 0
    for u in updates:
        data["offset"] = max(data["offset"], u["update_id"] + 1)
        msg = u.get("message") or {}
        if str(msg.get("chat", {}).get("id")) != notify._chat():
            continue  # only the owner
        text = (msg.get("text") or msg.get("caption") or "").strip()
        if not text or text.startswith("/"):
            continue
        if ack:
            short = text if len(text) <= 80 else text[:77] + "..."
            try:
                notify.send_text(f"✅ Recebido: mensagem de {_lisbon(msg.get('date', 0))}\n“{short}”\n"
                                 "Fica guardada e o próximo vídeo já a aplica.")
            except Exception as e:
                print(f"  ack failed: {e}")
        tk = _tiktok_numbers(text)
        if tk:
            hist = json.loads(TIKTOK.read_text(encoding="utf-8")) if TIKTOK.exists() else []
            hist.append({"date": datetime.now(timezone.utc).strftime("%Y-%m-%d"), **tk})
            TIKTOK.write_text(json.dumps(hist, indent=2) + "\n", encoding="utf-8")
            continue
        if len(text) <= 3 and text.strip(".!").isdigit():
            continue
        about = (msg.get("reply_to_message") or {}).get("caption", "")[:80]
        data["notes"].append({"date": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "text": text[:500],
                              "about": about})
        added += 1
    save(data)
    return added


def recent_notes(n: int = 12) -> list[str]:
    """Permanent rules (owner-approved, never dropped) first, then the newest Telegram notes."""
    data = load()
    return [f"RULE: {r}" for r in data.get("rules", [])] + [f'{x["date"]}: {x["text"]}' + (f' (about: {x["about"]})' if x.get("about") else "")
            for x in data["notes"][-n:]]
