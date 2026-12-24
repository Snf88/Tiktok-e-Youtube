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


TELEGRAM_MB = 49   # bots may send files of up to 50 MB (sendVideo answers 413 above that)


def fit(path: str, limit_mb: float = TELEGRAM_MB) -> str:
    """The same video, or a slightly smaller copy when it is over Telegram's limit (26 Dec 2026: the one-minute
    toon episodes weigh 56 to 61 MB and never reached the owner). The full-quality file stays where it is."""
    if os.path.getsize(path) <= limit_mb * 1e6:
        return path
    from .media import duration, run
    out = str(path)[:-4] + "-telegram.mp4"
    kbps = int(limit_mb * 0.94 * 8000 / duration(path)) - 192
    run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-c:v", "libx264", "-preset", "medium", "-b:v", f"{kbps}k",
         "-maxrate", f"{int(kbps * 1.3)}k", "-bufsize", f"{kbps * 2}k", "-pix_fmt", "yuv420p", "-c:a", "copy",
         "-movflags", "+faststart", out])
    print(f"  telegram copy: {os.path.getsize(path) / 1e6:.0f} MB to {os.path.getsize(out) / 1e6:.0f} MB")
    return out


def send_video(path: str, caption: str, name: str = "short.mp4", tries: int = 3) -> None:
    """name: the file name the owner sees and saves; TikTok reads it when indexing, so pass a descriptive one.
    A dropped connection (seen 20 Dec 2026: 'Connection reset by peer') is retried, 20 s apart."""
    path = fit(path)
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
