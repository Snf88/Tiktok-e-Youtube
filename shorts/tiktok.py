"""Optional TikTok Content Posting API (direct post). Needs an approved TikTok developer app.

Unaudited apps can only post with privacy SELF_ONLY (visible only to you)."""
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
    size = Path(path).stat().st_size
    headers = {"Authorization": f"Bearer {_access_token()}", "Content-Type": "application/json; charset=UTF-8"}
    caption = f'{meta["title"]} {" ".join(cfg["channel"].get("hashtags", []))}'[:2200]
    init = requests.post(f"{API}/post/publish/video/init/", headers=headers, timeout=30, json={
        "post_info": {"title": caption, "privacy_level": cfg["publish"]["tiktok"].get("privacy", "SELF_ONLY"),
                      "is_aigc": True},
        "source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1},
    })
    init.raise_for_status()
    data = init.json()["data"]
    with open(path, "rb") as f:
        put = requests.put(data["upload_url"], data=f, timeout=300, headers={
            "Content-Type": "video/mp4", "Content-Length": str(size),
            "Content-Range": f"bytes 0-{size - 1}/{size}"})
    put.raise_for_status()
    return data["publish_id"]
