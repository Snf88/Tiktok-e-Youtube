# Lost Ledger — faceless Shorts/TikTok bot

Python pipeline that makes one vertical short per day and publishes it, run by GitHub Actions at zero cost.
Owner speaks Portuguese (Portugal): reply to him in pt-PT, simple words, step by step. Code and comments in English.

## Map (read only what you need)
- `config.yaml` — ALL channel settings (niche, language, voice, captions, models, publish targets). Change behaviour here first.
- `shorts/pipeline.py` — orchestration: `make_video()` then `publish()`; `daily()` = both + history.
- `shorts/script.py` — Gemini prompt + validation (`SAMPLE_SCRIPT` used offline).
- `shorts/llm.py` Gemini JSON call with model fallback, then Groq if GROQ_API_KEY · `shorts/tts.py` Edge TTS + word timings
- `shorts/images.py` cloudflare → pexels → pollinations → placeholder · `shorts/smoke.py` live check of all services (`python -m shorts smoke`) · `shorts/subtitles.py` ASS word-highlight captions
- `shorts/render.py` ffmpeg (zoompan per scene, concat, captions, music) · `shorts/media.py` ffmpeg helpers
- `shorts/thumbnail.py` cover image · `shorts/stats.py` view counts → best topics fed back into the prompt
- `shorts/youtube.py`, `shorts/tiktok.py` (inbox|direct), `shorts/notify.py` (Telegram) — publishers, each has `configured()`.
- `branding/` + `scripts/make_branding.py` channel logo/banner · `scripts/ai_logos.py` AI logo concepts → Telegram · `shorts/feedback.py` owner Telegram replies → prompt rules · `assets/fonts/` Anton + Cinzel (OFL)
- `.claude/skills/lost-ledger-brand` brand rules + chosen logo · `canvas-design` (Anthropic, Apache-2.0) for graphics · workflows `send-images.yml`, `read-replies.yml` (owner Telegram replies, encrypted for the session's RSA key; logs are public)
- `data/history.json` past topics (committed by the daily run) · `data/ideas_queue.txt` manual topic queue.
- `shorts/report.py` weekly report · `.github/workflows/daily-video.yml` daily cron · `ci.yml` tests · `claude.yml` @claude on issues.

## Commands
- Tests (fast, offline): `python -m pytest -q -x`
- Offline sample video (no keys/network, ~15 s): `python -m shorts make --offline` → `output/<stamp>-<slug>/final.mp4`
- Real video without publishing: `python -m shorts make --no-publish` (needs GROQ_API_KEY or GEMINI_API_KEY)
- Which secrets are set: `python -m shorts check`
- Check a frame: `ffmpeg -v error -ss 3 -i output/*/final.mp4 -frames:v 1 -vf scale=360:-1 /tmp/f.png` then view /tmp/f.png

## Rules
- Zero cost is a hard requirement: never add a paid API or service. Free tiers only, and say which limit applies.
- Never print, log or commit secrets. Keys live only in GitHub Actions secrets / env vars.
- Never publish (YouTube/TikTok/Telegram) from a local session without the owner asking; use `--no-publish` or `--offline`.
- Don't open `output/` media or big files unless debugging a render; prefer a single extracted frame at 360 px.
- Keep the pipeline resilient: each publisher fails independently; image providers fall back; LLM tries next model.
- After changing code run the tests. Only re-run the failing test while fixing.
- No reproductions of copyrighted material; music in `assets/music/` must be royalty-free (e.g. YouTube Audio Library).

## Owner's standing rules (Simão, 12 Dec 2026)
- Every Telegram message from him gets a "✅ Recebido: mensagem de <data>" reply (telegram-inbox.yml, every 15 min).
  When working in the Claude project, also tell him there which Telegram messages you read.
- Weekly report every Monday (weekly-report.yml → Telegram + reports/<date>.md): what went wrong and what was improved,
  skills used/added, YouTube + TikTok view evolution and blockers, and NEW (never repeated) monetization ideas,
  new apps/platforms and new channel ideas. TikTok numbers: he sends "tiktok <views> views <n> seguidores".
- You don't need permission to add or improve anything in the system. Still ask before sending emails, accepting deals,
  spending money or publishing publicly in a new way.
- Content plan: themed weeks (`channel.weekly_themes`), every video stands alone; "Part 1/2" only for stories too big for one short.
- When he asks for a retouch, change ONLY what he named (revise mode below).
- Every video comes with a ready-to-paste TikTok caption, sent as its own Telegram message (easy to copy).
- Title, thumbnail text and captions must match the story's facts (script.fact_check).

## Known limits
- YouTube API projects that haven't passed Google's free audit upload as private only (locked). Owner must submit the
  audit form; until then videos also go to Telegram for manual posting.
- OAuth consent screen must be "In production", otherwise the refresh token dies after 7 days.
- TikTok API posts are SELF_ONLY until the TikTok app is audited, and TikTok says personal upload tools aren't the
  intended use. Default path is Telegram → post from phone. Never automate TikTok's website (ToS).
- Pollinations without a key is flaky from GitHub runners (503 seen); Cloudflare Workers AI is the main image source.
- GitHub Models was retired (July 2026): don't suggest it.
- Gemini free tier is unavailable for the owner's (EU) project: Groq is the main LLM; Gemini optional.
- Learning loop: owner replies to the daily Telegram video; feedback.collect() stores them in data/feedback.json and the prompt + self-review apply the newest notes. Owner-approved permanent rules go in `rules` there (always applied).
- Owner review run: daily-video workflow with mode=review sends only to Telegram; voice-samples.yml sends voice options.
- Owner asks for fixes to a video → dispatch daily-video with revise_run=<run id> (+ mode=review): same story re-rendered with current code, NOT a new video. Change ONLY what the owner named; images, voice and thumbnail art are reused from the run artifact (kept since 12 Dec).
- Email: drafts only; sending or accepting anything needs the owner's explicit OK (skill inbox-triage).
- Scheduled workflows stop after 60 days without commits; the daily history commit keeps them alive.
