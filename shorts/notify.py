"""Sends the finished video + ready-to-paste caption to a Telegram chat (free)."""
from __future__ import annotations

import os
import time

import requests


def configured() -> bool:
    return bool(os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"))


def _api(method: str) -> str:
    return f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN'].strip()}/{method}"


def _chat() -> str:
    return "".join(os.environ["TELEGRAM_CHAT_ID"].split())


def send_video(path: str, caption: str, name: str = "short.mp4", tries: int = 3) -> None:
    """name: the file name the owner sees and saves; TikTok reads it when indexing, so pass a descriptive one.
    A dropped connection (seen 20 Dec 2026: 'Connection reset by peer') is retried, 20 s apart."""
    for i in range(tries):
        try:
            with open(path, "rb") as f:
                r = requests.post(_api("sendVideo"), timeout=300,
                                  data={"chat_id": _chat(), "caption": caption[:1024],
                                        "supports_streaming": "true"},
                                  files={"video": (name, f, "video/mp4")})
            r.raise_for_status()
            return
        except (requests.ConnectionError, requests.Timeout):
            if i == tries - 1:
                raise
            time.sleep(20)


def _retry(fn, tries: int = 3, wait: float = 20.0):
    """Telegram sometimes resets the connection (20 Dec 2026: two of four day-before videos lost): try again."""
    for i in range(tries):
        try:
            return fn()
        except (requests.ConnectionError, requests.Timeout):
            if i == tries - 1:
                raise
            time.sleep(wait)


def send_text(text: str) -> None:
    _retry(lambda: requests.post(_api("sendMessage"), timeout=30,
                                 data={"chat_id": _chat(), "text": text[:4000]}).raise_for_status())


def send_photo(path: str, caption: str = "") -> None:
    def go():
        with open(path, "rb") as f:
            r = requests.post(_api("sendPhoto"), timeout=120,
                              data={"chat_id": _chat(), "caption": caption[:1024]},
                              files={"photo": ("thumbnail.jpg", f, "image/jpeg")})
        r.raise_for_status()
    _retry(go)
