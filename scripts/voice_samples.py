"""Send a few free Edge voices to the owner's Telegram so he can pick one (reply with the number).

Run by .github/workflows/voice-samples.yml (secrets live there). Nothing is published."""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import requests  # noqa: E402

from shorts import notify  # noqa: E402
from shorts.tts import _edge  # noqa: E402

TEXT = ("In 1958, the most cursed diamond on Earth was dropped in the mail, wrapped in plain brown paper. "
        "Insured for one million dollars, it cost just two dollars and forty-four cents to send.")
VOICES = [  # (voice, rate, pitch, label) - all free Microsoft Edge voices
    ("en-US-BrianMultilingualNeural", "+15%", "+2Hz", "Brian - energetic storyteller (current)"),
    ("en-US-AndrewMultilingualNeural", "+12%", "+0Hz", "Andrew - warm, confident"),
    ("en-US-ChristopherNeural", "+10%", "+0Hz", "Christopher - deep documentary voice"),
    ("en-US-EricNeural", "+12%", "+0Hz", "Eric - calm, clear"),
    ("en-US-RogerNeural", "+10%", "+0Hz", "Roger - mature, serious"),
    ("en-US-SteffanNeural", "+12%", "+0Hz", "Steffan - friendly, lively"),
    ("en-GB-RyanNeural", "+10%", "+0Hz", "Ryan - British narrator"),
    ("en-GB-ThomasNeural", "+10%", "+0Hz", "Thomas - British, dramatic"),
    ("en-US-EmmaMultilingualNeural", "+12%", "+0Hz", "Emma - clear female voice"),
    ("en-US-AvaMultilingualNeural", "+12%", "+0Hz", "Ava - bright female voice"),
]


def main() -> int:
    if not notify.configured():
        print("Telegram not configured")
        return 1
    out = Path("voice_samples")
    out.mkdir(exist_ok=True)
    notify.send_text("🎙️ Vozes para o Lost Ledger. Ouve as 10 e responde com os números das que gostas (ex.: 1, 3, 7). Os vídeos vão alternar entre as escolhidas.")
    for i, (voice, rate, pitch, label) in enumerate(VOICES, 1):
        f = out / f"{i}.mp3"
        asyncio.run(_edge(TEXT, voice, rate, pitch, f))
        with open(f, "rb") as fh:
            requests.post(notify._api("sendAudio"), timeout=120,
                          data={"chat_id": notify._chat(), "caption": f"{i}. {label}", "title": f"{i}. {label}"},
                          files={"audio": (f"voz-{i}.mp3", fh, "audio/mpeg")}).raise_for_status()
        print(f"sent {i}: {voice}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
