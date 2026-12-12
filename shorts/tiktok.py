"""Optional TikTok Content Posting API. Needs a TikTok developer app (free) with the Content Posting API.

mode "inbox":  video lands in your TikTok inbox/drafts; you tap the notification and Post (scope video.upload).
mode "direct": posts straight away (scope video.publish). Until TikTok audits the app, posts are SELF_ONLY.
Note: TikTok's guidelines say personal upload tools are not the intended use, so the audit may be refused."""
from __future__ import annotations

import os
from pathlib import Path

import requests

API = "https://open.tiktokapis.com/v2"


def configured() -> bool:
    return all(os.environ.get(k) for k in ("TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "TIKTOK_REFRESH_TOKEN"))


def _access_token() -> str:
    r = requests.post(f"{API}/oauth/token/", timeout=30, data={
        "client_key": os.environ["TIKTOK_CLIENT_KEY"],
        "client_secret": os.environ["TIKTOK_CLIENT_SECRET"],
        "grant_type": "refresh_token",
        "refresh_token": os.environ["TIKTOK_REFRESH_TOKEN"],
    })
    r.raise_for_status()
    return r.json()["access_token"]


def upload(path: str, meta: dict, cfg: dict) -> str:
    tk = cfg["publish"]["tiktok"]
    size = Path(path).stat().st_size
    headers = {"Authorization": f"Bearer {_access_token()}", "Content-Type": "application/json; charset=UTF-8"}
    source = {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1}
    if tk.get("mode", "inbox") == "direct":
        endpoint = f"{API}/post/publish/video/init/"
        body = {"post_info": {"title": meta.get("caption", meta["title"])[:2200],
                              "privacy_level": tk.get("privacy", "SELF_ONLY"),
                              "video_cover_timestamp_ms": 800, "is_aigc": True},
                "source_info": source}
    else:
        endpoint = f"{API}/post/publish/inbox/video/init/"
        body = {"source_info": source}
    init = requests.post(endpoint, headers=headers, timeout=30, json=body)
    init.raise_for_status()
    data = init.json()["data"]
    with open(path, "rb") as f:
        put = requests.put(data["upload_url"], data=f, timeout=300, headers={
            "Content-Type": "video/mp4", "Content-Length": str(size),
            "Content-Range": f"bytes 0-{size - 1}/{size}"})
    put.raise_for_status()
    return data["publish_id"]
