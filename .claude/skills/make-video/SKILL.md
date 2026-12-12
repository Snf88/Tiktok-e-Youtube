---
name: make-video
description: Make a test video locally (offline or real, never published) and check how it looks. Use when asked to try, preview or test a video, captions, voice or images.
---
1. Offline (no keys): `python -m shorts make --offline`. Real content, no upload: `python -m shorts make --no-publish --topic "..."` (needs GEMINI_API_KEY in env).
2. Find the folder printed after `done:`. Inspect cheaply:
   - `cat <dir>/script.json` for the text
   - `ffprobe -v error -show_entries format=duration -of csv=p=0 <dir>/final.mp4`
   - 2-3 frames: `ffmpeg -v error -ss <t> -i <dir>/final.mp4 -frames:v 1 -vf scale=360:-1 /tmp/f<t>.png`, then view them.
3. Check: captions inside the frame and not covering faces, 1-3 words per line, duration 30-58 s, hook in first 3 s.
4. Tune `config.yaml` (subtitles.size, margin_v, words_per_chunk, video.target_seconds) before touching code.
5. Never run without `--offline`/`--no-publish` unless the owner explicitly asks to publish.
