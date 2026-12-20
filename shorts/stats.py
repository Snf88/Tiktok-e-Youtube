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
    for vid, pct in retention(ids).items():
        for h in items:
            if h.get("youtube_id") == vid:
                h["pct_viewed"] = pct
    import json
    (ROOT / cfg["history"]["file"]).write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return len(stats)


def top_topics(cfg: dict, n: int = 5) -> list[str]:
    scored = [h for h in history.load(cfg) if h.get("views")]
    scored.sort(key=lambda h: h["views"], reverse=True)
    return [f'{h["title"]} ({h["views"]} views)' for h in scored[:n]]


def retention(ids: list[str]) -> dict[str, float]:
    """Average % viewed per video (YouTube Analytics; the refresh token has yt-analytics.readonly since 17 Dec 2026).
    Returns {} when the API or the scope is missing, so the rest of the stats still work."""
    import os
    from datetime import date
    if not ids or not os.environ.get("YOUTUBE_REFRESH_TOKEN"):
        return {}
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        creds = Credentials(None, refresh_token="".join(os.environ["YOUTUBE_REFRESH_TOKEN"].split()),
                            token_uri="https://oauth2.googleapis.com/token",
                            client_id="".join(os.environ.get("YOUTUBE_CLIENT_ID", "").split()),
                            client_secret="".join(os.environ.get("YOUTUBE_CLIENT_SECRET", "").split()))
        ya = build("youtubeAnalytics", "v2", credentials=creds, cache_discovery=False)
        r = ya.reports().query(ids="channel==MINE", startDate="2026-12-01", endDate=date.today().isoformat(),
                               metrics="averageViewPercentage", dimensions="video",
                               filters="video==" + ",".join(ids[:50])).execute()
        return {row[0]: round(float(row[1]), 1) for row in r.get("rows", [])}
    except Exception as e:
        print(f"  retention skipped: {str(e)[:150]}")
        return {}
