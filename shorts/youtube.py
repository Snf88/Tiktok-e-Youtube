"""Uploads a video to YouTube with the Data API v3 using a stored refresh token."""
from __future__ import annotations

import os

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"]


def _service():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    creds = Credentials(
        None,
        refresh_token="".join(os.environ["YOUTUBE_REFRESH_TOKEN"].split()),
        token_uri="https://oauth2.googleapis.com/token",
        client_id="".join(os.environ["YOUTUBE_CLIENT_ID"].split()),
        client_secret="".join(os.environ["YOUTUBE_CLIENT_SECRET"].split()),
        scopes=SCOPES,
    )
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def configured() -> bool:
    return all(os.environ.get(k) for k in ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN"))


def upload(path: str, meta: dict, cfg: dict) -> str:
    from googleapiclient.http import MediaFileUpload

    yt_cfg = cfg["publish"]["youtube"]
    lang = cfg["channel"]["language"]
    body = {
        "snippet": {
            "title": meta["title"][:100],
            "description": meta["full_description"][:4900],
            "tags": meta["tags"],
            "categoryId": yt_cfg.get("category_id", "27"),
            "defaultLanguage": lang,
            "defaultAudioLanguage": lang,
        },
        "status": {
            "privacyStatus": yt_cfg.get("privacy", "private"),
            "selfDeclaredMadeForKids": bool(yt_cfg.get("made_for_kids", False)),
            "containsSyntheticMedia": bool(yt_cfg.get("ai_disclosure", True)),
        },
    }
    req = _service().videos().insert(
        part="snippet,status", body=body,
        media_body=MediaFileUpload(path, mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True),
    )
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    video_id = resp["id"]
    if meta.get("thumbnail"):
        try:  # needs a phone-verified channel; harmless if it fails
            _service().thumbnails().set(videoId=video_id, media_body=MediaFileUpload(meta["thumbnail"])).execute()
        except Exception as e:
            print(f"  youtube thumbnail skipped: {str(e)[:150]}")
    return video_id
