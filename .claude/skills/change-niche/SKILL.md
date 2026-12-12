---
name: change-niche
description: Change the channel's niche, language, voice, tone or hashtags. Use when the owner wants a different theme, Portuguese instead of English, a new voice or style.
---
Only `config.yaml` changes; code is niche-agnostic.
1. `channel.niche`, `channel.style`, `channel.audience`, `channel.hashtags` — the script prompt is built from these.
2. Language: set `channel.language` (e.g. `pt-PT`) AND a matching voice in `voice.name`:
   en: en-US-AndrewMultilingualNeural, en-US-AvaMultilingualNeural, en-GB-RyanNeural ·
   pt-PT: pt-PT-DuarteNeural, pt-PT-RaquelNeural · pt-BR: pt-BR-AntonioNeural, pt-BR-FranciscaNeural ·
   es: es-ES-AlvaroNeural. Full list: `python -m edge_tts --list-voices | grep <lang>`.
3. `images.style_suffix` sets the visual style (e.g. "2D flat cartoon", "dark cinematic", "anime").
4. Clear `data/ideas_queue.txt` if queued topics no longer fit. Keep `data/history.json`.
5. Test: `python -m pytest -q -x`, and if a key is available `python -m shorts make --no-publish`.
