"""Sends the finished video + ready-to-paste caption to a Telegram chat (free)."""
from __future__ import annotations

import os

import requests


def configured() -> bool:
    return bool(os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"))


def _api(method: str) -> str:
    return f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN'].strip()}/{method}"


def _chat() -> str:
    return "".join(os.environ["TELEGRAM_CHAT_ID"].split())


def send_video(path: str, caption: str, name: str = "short.mp4") -> None:
    """name: the file name the owner sees and saves; TikTok reads it when indexing, so pass a descriptive one."""
    with open(path, "rb") as f:
        r = requests.post(_api("sendVideo"), timeout=300,
                          data={"chat_id": _chat(), "caption": caption[:1024],
                                "supports_streaming": "true"},
                          files={"video": (name, f, "video/mp4")})
    r.raise_for_status()


def send_text(text: str) -> None:
    requests.post(_api("sendMessage"), timeout=30,
                  data={"chat_id": _chat(), "text": text[:4000]}).raise_for_status()


def send_photo(path: str, caption: str = "") -> None:
    with open(path, "rb") as f:
        r = requests.post(_api("sendPhoto"), timeout=120,
                          data={"chat_id": _chat(), "caption": caption[:1024]},
                          files={"photo": ("thumbnail.jpg", f, "image/jpeg")})
    r.raise_for_status()
