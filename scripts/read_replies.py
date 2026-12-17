"""Owner's latest Telegram messages, encrypted for the Claude session that asked (public key passed in).

Run by .github/workflows/read-replies.yml. Logs of a public repo are public, so nothing is printed in clear:
the output is AES-encrypted with a random key that is itself RSA-encrypted with the given public key.
Uses getUpdates WITHOUT an offset, so the daily feedback collection still sees the same messages."""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import requests  # noqa: E402

from shorts import notify  # noqa: E402


def _download(file_id: str) -> str:
    """Screenshots (TikTok numbers) come as photos: include them, encrypted like the text."""
    try:
        info = requests.get(notify._api("getFile"), params={"file_id": file_id}, timeout=30).json()
        path = info["result"]["file_path"]
        token = notify._api("getFile").rsplit("/", 1)[0]
        data = requests.get(token.replace("/bot", "/file/bot", 1) + "/" + path, timeout=60).content
        return base64.b64encode(data).decode()
    except Exception as exc:  # noqa: BLE001
        return f"error: {type(exc).__name__}"


def main() -> int:
    pub = os.environ.get("PUBKEY", "").strip()
    if not pub or not notify.configured():
        print("missing PUBKEY or Telegram secrets")
        return 1
    r = requests.get(notify._api("getUpdates"), params={"timeout": 0}, timeout=30)
    r.raise_for_status()
    out = []
    for u in r.json().get("result", [])[-30:]:
        m = u.get("message") or {}
        if str(m.get("chat", {}).get("id")) != notify._chat():
            continue
        rep = m.get("reply_to_message") or {}
        item = {"date": m.get("date"), "text": m.get("text") or m.get("caption") or "",
                "reply_to": (rep.get("caption") or rep.get("text") or "")[:120]}
        photo = (m.get("photo") or [None])[-1] or (m.get("document") or None)
        if photo and photo.get("file_id"):
            item["image_b64"] = _download(photo["file_id"])
        out.append(item)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "pub.pem").write_text(base64.b64decode(pub).decode())
        (d / "msg.json").write_text(json.dumps(out, ensure_ascii=False))
        key = os.urandom(32).hex()
        (d / "key").write_text(key)
        subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-pass", f"file:{d / 'key'}",
                        "-in", d / "msg.json", "-out", d / "msg.enc"], check=True)
        subprocess.run(["openssl", "pkeyutl", "-encrypt", "-pubin", "-inkey", d / "pub.pem",
                        "-in", d / "key", "-out", d / "key.enc"], check=True)
        print("KEY:" + base64.b64encode((d / "key.enc").read_bytes()).decode())
        print("MSG:" + base64.b64encode((d / "msg.enc").read_bytes()).decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
