"""Pulls view/like/comment counts of past uploads so the script prompt can learn what works.

Needs the refresh token to include the youtube.readonly scope (see README). Best-effort: never breaks a run."""
from __future__ import annotations

from . import history, youtube
from .config import ROOT


def refresh(cfg: dict) -> int:
    if not youtube.configured():
        return 0
    items = history.load(cfg)
    ids = [h["youtube_id"] for h in items[-50:] if h.get("youtube_id")]
    if not ids:
        return 0
    try:
        resp = youtube._service().videos().list(part="statistics", id=",".join(ids)).execute()
    except Exception as e:
        print(f"  stats skipped: {str(e)[:150]}")
        return 0
    stats = {v["id"]: v.get("statistics", {}) for v in resp.get("items", [])}
    for h in items:
        st = stats.get(h.get("youtube_id"))
        if st:
            h["views"] = int(st.get("viewCount", 0))
            h["likes"] = int(st.get("likeCount", 0))
            h["comments"] = int(st.get("commentCount", 0))
    import json
    (ROOT / cfg["history"]["file"]).write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return len(stats)


def top_topics(cfg: dict, n: int = 5) -> list[str]:
    scored = [h for h in history.load(cfg) if h.get("views")]
    scored.sort(key=lambda h: h["views"], reverse=True)
    return [f'{h["title"]} ({h["views"]} views)' for h in scored[:n]]
