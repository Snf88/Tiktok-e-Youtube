"""Checks every free service from wherever it runs (GitHub Actions) WITHOUT publishing or sending anything.

    python -m shorts smoke
"""
from __future__ import annotations

import os
import tempfile
import traceback
from pathlib import Path

from . import images, llm, notify, tts, youtube


def _check(name: str, fn, results: list) -> None:
    try:
        detail = fn()
        results.append((name, "OK", detail or ""))
    except Exception as e:
        results.append((name, "FAIL", f"{type(e).__name__}: {str(e)[:200]}"))
        traceback.print_exc()


def run(cfg: dict) -> int:
    tmp = Path(tempfile.mkdtemp())
    results: list = []
    text = "Smoke test. This is the Lost Ledger voice, checking word timings."

    def edge():
        import asyncio
        v = cfg["voice"]
        words = asyncio.run(tts._edge(text, v["name"], v["rate"], v["pitch"], tmp / "edge.mp3"))
        assert (tmp / "edge.mp3").stat().st_size > 1000, "empty audio"
        assert words, "no word timings"
        return f"{len(words)} words, {tts.duration(tmp / 'edge.mp3'):.1f}s"

    def gtts():
        secs, _ = tts._gtts(text, cfg, tmp / "g.mp3")
        return f"{secs:.1f}s"

    def pollinations():
        scene = {"image_prompt": "an old leather ledger on a candlelit desk"}
        c = {**cfg, "images": {**cfg["images"], "providers": ["pollinations"]}}
        images.fetch_image(scene, c, tmp / "p.jpg", 0)
        return f"{(tmp / 'p.jpg').stat().st_size // 1024} KB"

    def cloudflare():
        if not os.environ.get("CLOUDFLARE_API_TOKEN"):
            return "skipped (no key)"
        try:  # one call costs ~200 of the 10,000 free daily neurons
            img = images._cloudflare("an old leather ledger on a candlelit desk", 512, 640, 7)
        except RuntimeError as e:
            if "daily free allocation" in str(e):
                return "WARN free daily quota used up (resets 00:00 UTC); the daily video falls back to other providers"
            raise
        return f"{len(img) // 1024} KB"

    def pexels():
        if not os.environ.get("PEXELS_API_KEY"):
            return "skipped (no key)"
        c = {**cfg, "images": {**cfg["images"], "providers": ["pexels"]}}
        images.fetch_image({"image_prompt": "old library"}, c, tmp / "x.jpg", 0)
        return "image ok"

    def ai():
        if not (os.environ.get("GROQ_API_KEY") or os.environ.get("GEMINI_API_KEY")):
            raise RuntimeError("no GROQ_API_KEY / GEMINI_API_KEY secret")
        from . import script
        sc = script.validate(llm.generate_json(script.build_prompt(cfg, None, []), cfg), cfg)
        return f"real script ok: {sc['title'][:60]!r}, {len(sc['scenes'])} scenes"

    def yt():
        if not youtube.configured():
            return "skipped (no YouTube secrets)"
        resp = youtube._service().channels().list(part="snippet", mine=True).execute()
        items = resp.get("items", [])
        return f"channel: {items[0]['snippet']['title']}" if items else "token ok, but no channel on this account"

    def tg():
        if not notify.configured():
            return "skipped (no Telegram secrets)"
        import requests
        r = requests.get(notify._api("getMe"), timeout=30)
        r.raise_for_status()
        bot = r.json()["result"]["username"]
        chat = notify._chat()
        c = requests.get(notify._api("getChat"), params={"chat_id": chat}, timeout=30)
        if not c.ok:
            shape = f"{len(chat)} chars, digits only: {chat.lstrip('-').isdigit()}"
            raise RuntimeError(f"bot @{bot} ok, but chat id rejected: {c.json().get('description')} ({shape})")
        return f"bot @{bot}, chat ok (no message sent)"

    for name, fn in [("Edge TTS voice", edge), ("gTTS backup voice", gtts), ("Cloudflare AI images", cloudflare), ("Pollinations images (no key, optional)", pollinations),
                     ("Pexels images", pexels), ("AI scripts (Groq/Gemini)", ai), ("YouTube login", yt),
                     ("Telegram bot", tg)]:
        _check(name, fn, results)

    print("\n=== SMOKE TEST ===")
    for name, status, detail in results:
        print(f"{status:4} {name}: {detail}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as f:
            f.write("| Serviço | Estado | Detalhe |\n|---|---|---|\n")
            for name, status, detail in results:
                f.write(f"| {name} | {'✅' if status == 'OK' else '❌'} | {detail.replace('|', '/')} |\n")
    optional = {"Pollinations images (no key, optional)", "gTTS backup voice"}
    return 1 if any(s == "FAIL" and n not in optional for n, s, _ in results) else 0
