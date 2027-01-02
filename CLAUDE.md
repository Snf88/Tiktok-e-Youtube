# Lost Ledger: automated faceless Shorts and TikTok channel

A Python pipeline that writes, voices, illustrates, animates and edits one vertical short every day, then delivers
it for publishing. It runs on GitHub Actions at zero cost.

**Owner:** Simão (Portugal). Reply to him in European Portuguese (pt-PT), in simple words and step by step.
Code, comments and commit messages are in English.

## Project map (read only what the task needs)

| Area | Files |
| --- | --- |
| Settings | `config.yaml`: every channel setting (niche, language, voice, captions, animation, models, publishing). Change behaviour here first. |
| Orchestration | `shorts/pipeline.py`: `make_video()` then `publish()`; `daily()` runs both and updates history. |
| Script | `shorts/script.py`: prompt, validation, self-review, hook fix, fact check, weekly themes (`SAMPLE_SCRIPT` is used offline). |
| Language model | `shorts/llm.py`: Groq (main) or Gemini, JSON output, model fallback. |
| Voice | `shorts/tts.py`: Edge TTS or Kokoro (free, open-source, CPU) with word timings; Edge and gTTS fallbacks. `shorts/vox.py`: the TikTok voices (VoxCPM2, about 10 min per episode, and Pokka, fast; own Python environment). |
| Images | `shorts/images.py`: Cloudflare Workers AI, then Pexels, Pollinations and a placeholder. |
| Style B (chosen 13 Dec 2026) | `shorts/flat.py` renders hand-made flat 2D vector scenes (`assets/flat/<video-slug>/scene_NN.html`, `thumb.html`, `script.json`) with shared pieces in `assets/flat/lib.js` (people, poses, labels, counters, props). The daily run uses a ready folder when its `script.json` topic equals the next queued idea; `previewed: true` means the owner already got it, so publish day sends only a reminder and the TikTok caption. Preview a folder: `daily-video` with `mode=review`, `revise_run=assets/flat/<slug>`. |
| Toon look (all videos from 26 Dec 2026) | `assets/toon/lib.js` (explorer, people, animals, places), one `art.js` per story shared by the English and pt-BR folders, `looks.toon` in `config.yaml`, `scripts/preview_toon.py`. How to make a day: `docs/format.md`. |
| Weekly long video (16:9, Sundays 15:00 Lisbon) | `shorts/longform.py`, `long-video.yml`, `assets/long/<slug>/`, `config.yaml` `long`. How to make one: `docs/format.md`. |
| Animation | `shorts/animate.py`: 2.5D parallax (subject cut-out, inpainted background, dust, light). `shorts/render.py`: ffmpeg assembly, captions and music. `shorts/media.py`: ffmpeg helpers. |
| Captions | `shorts/subtitles.py`: ASS captions with word highlight, title band and brand. |
| Thumbnail | `shorts/thumbnail.py`. |
| Topic check | `scripts/topic_check.py`: is the story ours alone? (`scripts/old_pages.py` finds the stories: full-text search of old newspapers and magazines, free.) Counts rivals' videos and views (via `yt-stats.yml`, input `topics`; free, 202 of 10,000 daily API units per topic). |
| Learning | `shorts/stats.py` (YouTube views to best topics), `shorts/feedback.py` (owner's Telegram messages to rules, receipts, TikTok numbers). |
| Reports | `shorts/report.py`: weekly report. `docs/animation-research.md`: daily animation research log. |
| Publishers | `shorts/youtube.py`, `shorts/tiktok.py` (inbox or direct), `shorts/notify.py` (Telegram). Each has `configured()`. |
| Health check | `shorts/smoke.py`: live check of every service (`python -m shorts smoke`). |
| Branding | `branding/` (chosen logo in `branding/escolhido/`), `scripts/make_branding.py`, `scripts/ai_logos.py`, `.claude/skills/lost-ledger-brand`, `canvas-design` skill (Anthropic, Apache-2.0), fonts Anton and Cinzel (OFL) in `assets/fonts/`. |
| Data | `data/history.json` (past videos), `data/ideas_queue.txt` (manual topic queue), `data/feedback.json` (permanent rules and notes), `data/tiktok_stats.json`, `data/weekly.json`. |
| Workflows | `daily-video.yml` (daily video; modes publish, review, none; `revise_run`), `telegram-inbox.yml` (receipts every 15 min), `weekly-report.yml` (Monday report), `read-replies.yml` (owner's Telegram messages, encrypted for the session's RSA key, because logs are public), `send-images.yml`, `voice-samples.yml`, `video-to-release.yml` (temporary copy of a video for manual upload; delete it afterwards), `smoke-test.yml`, `logo-concepts.yml`, `ci.yml`, `claude.yml`. |

## Commands

- Tests (fast, offline): `python -m pytest -q -x`
- Offline sample video (no keys or network, about 50 s): `python -m shorts make --offline` writes `output/<stamp>-<slug>/final.mp4`
- Real video without publishing: `python -m shorts make --no-publish` (needs `GROQ_API_KEY` or `GEMINI_API_KEY`)
- Fix an earlier video instead of making a new one: `python -m shorts make --revise <folder> --review`
- Configured secrets: `python -m shorts check` · Telegram inbox: `python -m shorts inbox` · Weekly report: `python -m shorts report --no-send`
- Inspect one frame: `ffmpeg -v error -ss 3 -i output/*/final.mp4 -frames:v 1 -vf scale=360:-1 /tmp/f.png`, then view `/tmp/f.png`

## Engineering rules

- **Zero cost is a hard requirement.** Never add a paid API or service. Use free tiers only and state which limit applies.
- Never print, log or commit secrets. Keys live only in GitHub Actions secrets or environment variables.
- Never publish (YouTube, TikTok or Telegram) from a local session unless the owner asks. Use `--no-publish` or `--offline`.
- Do not open `output/` media or large files unless you are debugging a render; extract a single 360 px frame instead.
- Keep the pipeline resilient: each publisher fails on its own, image providers and language models fall back, and animation falls back to the plain zoom.
- Run the tests after every code change. While fixing, re-run only the failing test.
- No copyrighted material. Music in `assets/music/` must be royalty-free (for example, the YouTube Audio Library).

## Owner's standing rules (Simão, 12 December 2026)

1. **Telegram receipts.** Every message he sends in Telegram gets a reply from the bot: "✅ Recebido: mensagem de <data>" (`telegram-inbox.yml`, every 15 minutes). When you work in the Claude project, also tell him there which Telegram messages you read.
2. **Weekly report, every Monday at 09:00 Lisbon time** (`weekly-report.yml`, sent to Telegram and saved in `reports/<date>.md`). It covers: what went wrong and what was improved; skills used and added; YouTube and TikTok view trends and blockers; new monetisation ideas, new apps or platforms, and new channel ideas (never repeated); animation progress; and whether to move from 1 to 2 videos per day. He sends TikTok numbers in Telegram as "tiktok <views> views <n> seguidores".
3. **Autonomy and continuous improvement.** The work never ends: keep looking for fixes and improvements across the whole system (scripts, voice, images, animation, captions, thumbnails, growth, reliability, reports) without asking permission. A daily scheduled task does this. Still ask before sending real emails, accepting deals, spending money or publishing publicly in a new way. Tell the owner only if there is literally nothing left to improve.
4. **Content plan.** Themed weeks (`channel.weekly_themes`); every video stands on its own. Use "Part 1/2" only for stories too big for one short; Part 2 is queued for the next day automatically.
5. **Owner's plan (20 Dec 2026).** YouTube "Wonky Yore" (English): 2 videos per day (YT1, YT2). TikTok "Torto no Tempo" (pt-BR): 2 series episodes per day (TT1, TT2, "HISTÓRIAS ABSURDAS #N", over 1 minute), for now the same stories as YouTube, translated and longer. All four of tomorrow reach Telegram by 18:00 Lisbon today for approval (silence = approved; "parar YT1" holds one back, "parar YT1 2/1" one of a later day), are kept in the `dia-<date>` release and copied to `Documentos\Lost Ledger\Wonky Yore` (YouTube) and `Documentos\Lost Ledger\Torto no Tempo` (TikTok) on his PC as "<date> YT1 - <title>.mp4/.jpg". The scheduled runs at 16:17 and 19:47 UTC publish YT1 and YT2 (`shorts/dayplan.py`, `python -m shorts post --slot N`) and send "Vídeo N do dia (título) postado às HH:MM". Music at volume 0.71 (`video.music_rotation_volume`; 0.31 and then 0.45 were too quiet for him; the videos of 25 Dec keep 0.45), always the same distance below the voice: TikTok (from 25 Dec) and YouTube (from 26 Dec) rotate between the five tracks the owner picked (`video.music_rotation`, applied automatically, credit added to the description or caption); TT1 and TT2 share the day's track, YT1 and YT2 get different ones. His two favourites (24 Dec 2026), `electro-swing.mp3` (the samples' track) and `referencia-simao.mp3` (the usual one), play 3 times in 9 each and the other three once each, from the videos of 27 Dec. Any new track must start calm under the hook and rise gradually until about 3.5 s (7 s was too slow for him), never with a sudden hit (`scripts/music_intros.py`). One daily Claude task writes the stories and runs the delivery.
6. **Retouches.** When he asks for a fix, change only what he named. Use revise mode, which re-renders the same story and reuses its images, voice and thumbnail art.
7. **TikTok caption.** Every video comes with a ready-to-paste TikTok caption, sent as a separate Telegram message.
8. **Facts first.** The title, thumbnail text and captions must match the story's facts (`script.fact_check`).
9. **Animation.** The "toon" look of `docs/format.md` is the channel style for all four daily videos from 26 December 2026 (owner's choice; before: style B). Keep videos made ahead in `assets/flat/`, write the script yourself and check every fact. The goal is to move from still images to real animation (flat 2D motion graphics: animated dates, counters and labels are live in `shorts/motion.py`; vector characters that move are next). The daily task researches free options, logs them in `docs/animation-research.md` and ships tested improvements (commit prefix `animation:`).
10. **Style.** One art style for every scene and the thumbnail. Captions never cover the picture. Voices rotate between the four the owner picked (Edge Brian and Ava, Kokoro am_puck and af_heart; `voice.rotation`, chosen per title so a preview and its published video match). From 25 Dec 2026 the TikTok episodes use only the five voices he picked (two VoxCPM2, three Pokka), one per day (`voice.tiktok_rotation`, `shorts/vox.py`); never set another voice for TT1 or TT2. Main characters appear front and centre on thumbnails.
11. **Next step: a Brazilian Portuguese channel.** Once Lost Ledger is well tuned, launch a second channel in pt-BR that reuses this system (separate config and secrets). Every weekly report says whether Lost Ledger is ready. Ready means: two weeks of daily videos with no failed runs, no owner corrections in the last 7 days, the YouTube audit approved, and stable views.

12. **Every video improves (14 December 2026).** Each new video must be better than the earlier ones, in the niche or topic or in the look, until a pattern of success shows up. Every ready-made video carries at least one deliberate improvement, logged in `docs/growth-log.md` with the number it should move (views, likes, followers); later runs check the result and keep what works. **TikTok opening test (from 25 Dec 2026):** write TT1 with the opening rule in `docs/growth-log.md` (entry 2026-12-24) and leave TT2 with the old opening as the control; change nothing else between the two until the result is read.
13. **Copy every video to the owner's PC (15 December 2026).** Every finished video and its cover also go to `Documentos\Lost Ledger\videos` on his computer, numbered in order (`08-<short-name>.mp4` and `08-<short-name>-thumbnail.jpg`, then 09, ...). A cloud session cannot reach that folder: publish a temporary release (`video-to-release.yml`) and send the download links and file names to the project's coordinator, which hands them to the session that has access. Covers must fit TikTok's 3:4 cover window (`shorts/thumbnail.py`, `thumbnail.safe_3x4`).
14. **Check before proposing (18 December 2026).** The channel must stand out from generic AI "digital junk", not look like it. Before proposing any name, topic, title, hook, art style or idea, check that other channels have not already used it up: search YouTube, TikTok and Instagram (handles and channel names, similar titles) and say what you checked. Never propose a name that many channels already use ("Lost Ledger" is shared by 20+ YouTube channels). Prefer surprising, specific, well-researched angles over generic ones.

15. **Choosing topics and slots (system improvement under rule 3, 24 December 2026; for videos of 26 Dec on).** a) Check every topic on YouTube before making it, and before adding
    it to the queue: run `yt-stats.yml` with `topics=queue` (or `topics="Topic A: what happened | Topic B: what happened"`) and read the log
    (`scripts/topic_check.py`). **Owner, 24 Dec 2026: only unique stories, on YouTube and on TikTok**, so that the platforms have nothing similar to
    show instead. Use only `UNIQUE` topics (at most 5 rival videos with under 10,000 views together), read the "closest" titles as well, and do the
    TikTok check of `docs/format.md` (item 4) for each story. No exceptions for famous stories, and "nobody told it with our angle" does not count.
    The queue may be short: never refill it from a list of weird facts to reach a number of lines (this wins over the daily task's prompt). If it
    is empty, find the day's two stories in old pages. b) Of the two stories of the day, the stronger one goes in YT1 (afternoon) and the other in YT2. Stronger = the fact is
    impossible to believe and can be seen in frame one; if equal, the one with fewer rival views. TT1 and TT2 follow the same order. c) Log the
    rival views of each video in `docs/growth-log.md` and review this rule on 9 January 2027 (first reading, 2 January: views fell, cause not proven; see the log). The toon look started the same day (26 Dec, owner's choice), so the numbers of 26 Dec to 1 Jan mix both changes: say so when reading them.
16. **Be different (owner, 24 December 2026; top priority in every video).** The channel must not be one more channel of generic AI videos.
    Find stories in old magazines and newspapers, keep the page as proof, compare a second source, and follow `docs/format.md`.
    **The owner approved the toon look with the lantern explorer on 24 December 2026, for all four videos of the day from 26 Dec.** This wins
    over any older text that says style B, 6 scenes, one shared `scene_NN.html` per scene or a fixed `music_file`, the daily task's prompt included.
    **Before writing the videos of a day**, look for folders whose `script.json` already has that `day` and slot, and for the release `dia-<day>`:
    if they are there, do not write or send them again, only finish what is missing (for example the copy to the owner's PC).
17. **One long YouTube video per week (owner, 25 December 2026),** for consistency: Sundays at 15:00 Lisbon, on a subject he picked and that almost nobody covers. Steps in
    `docs/format.md`. The Losers' Carnival (`assets/long/he-lost-an-election-bet-so-they-buried-him-alive`) is the first; a Short on the same subject reuses its `art.js` drawings and facts.
18. **Click-worthy titles (owner, 26 December 2026),** above all for the long YouTube videos: short, one strong idea, and something left unsaid. His example is the
    cover that says only "HE LOST THE BET". At most 45 characters for a long video (Shorts: 50), no year, place or explanation in the title (they go in the description),
    and the title never repeats the cover: the two together make the question. Rule 8 still holds: the promise must be true and the video must pay it off.
    Check that no other video has the same title. Example: cover "HE LOST THE BET", title "He Bet His Own Funeral".

## Channel facts

- Channel name: **Wonky Yore** since 20 Dec 2026 (owner's choice; was "Lost Ledger", @Lost-Ledgerr). YouTube handle @WonkyYore; logo and banners since 24 Dec 2026: the explorer of the videos (`branding/wonky-yore/toon-*`, both channels). The TikTok account already posts in pt-BR and is renamed **Torto no Tempo**, @tortonotempo (was @_lostledger; handle checked free on YouTube, TikTok and Instagram on 20 Dec 2026; same logo). Business email: losthedger.stories@gmail.com.

## Known limits

- The YouTube API compliance review was approved on 14 Dec 2026: uploads go public (`publish.youtube.privacy: public`). The stored token has the upload, readonly and yt-analytics.readonly scopes (re-authorised 17 Dec 2026; `yt-stats.yml` prints average % viewed), so the API cannot change an existing video's privacy; the owner does that in YouTube Studio.
- YouTube Shorts covers: `thumbnails.set` only changes the 16:9 thumbnail (search). The vertical cover in the Shorts grid and shelf (`i.ytimg.com/vi/<id>/oar2.jpg`) is a frame YouTube picks and no API can change it; Telegram sends the cover with the manual steps after every upload.
- The OAuth consent screen must stay "In production", otherwise the refresh token expires after 7 days.
- TikTok API posts are `SELF_ONLY` until the TikTok app is audited, and TikTok says personal upload tools are not the intended use. The default path is Telegram, then posting from the phone. Never automate TikTok's website (terms of service); reading public pages is fine.
- Pollinations without a key is unreliable from GitHub runners (503 errors). Cloudflare Workers AI is the main image source (10,000 free neurons per day, about 1,500 per video).
- AI image-to-video models are paid (for example, Cloudflare's video model bills per second), so animation is done on CPU.
- GitHub Models was retired in July 2026: do not suggest it.
- Gemini's free tier is unavailable for the owner's EU project. Groq is the main language model; Gemini is optional.
- Learning loop: the owner replies in Telegram; `feedback.collect()` stores the messages in `data/feedback.json`, and the prompt and self-review apply the newest notes. Owner-approved permanent rules live under `rules` there and are always applied.
- Review run: `daily-video` with `mode=review` sends only to Telegram. `voice-samples.yml` sends voice options.
- Email: drafts only. Sending or accepting anything needs the owner's explicit approval (skill `inbox-triage`).
- Scheduled workflows stop after 60 days without commits; the daily history commit keeps them alive.
