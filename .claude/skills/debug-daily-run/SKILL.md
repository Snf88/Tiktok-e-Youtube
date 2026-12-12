---
name: debug-daily-run
description: Find out why the daily GitHub Actions video run failed or produced a bad video, and fix it. Use when the owner says no video appeared, the run is red, or upload failed.
---
1. Latest runs: `gh api "repos/{owner}/{repo}/actions/workflows/daily-video.yml/runs?per_page=5" --jq '.workflow_runs[]|[.id,.conclusion,.created_at]|@tsv'`
2. Failed job log tail: `gh api repos/{owner}/{repo}/actions/runs/<id>/jobs --jq '.jobs[0].id'` then
   `gh api repos/{owner}/{repo}/actions/jobs/<job_id>/logs | tail -80`. Read only the tail first.
3. Common causes:
   | Symptom in log | Fix |
   |---|---|
   | `GEMINI_API_KEY is not set` / `NO  GEMINI_API_KEY` | owner adds secret |
   | `All Gemini models failed` + 429 | free-tier limit; retry later or add another free model id in `config.yaml llm.models` |
   | `404` model not found | update `llm.models` with current free model ids |
   | `invalid_grant` (YouTube) | refresh token expired: consent screen not "In production" or revoked; rerun `scripts/youtube_auth.py` |
   | `quotaExceeded` | 10k units/day; only one upload per day |
   | `Edge TTS failed` | transient; rerun. Persisting: bump `edge-tts` version |
   | `image provider pollinations failed` | falls back automatically; add PEXELS_API_KEY for better fallback |
   | `nothing to commit` / push rejected | harmless / rerun |
4. Reproduce locally with `python -m shorts make --offline` when the error is in rendering.
5. Fix, run `python -m pytest -q -x`, then explain the fix to the owner in pt-PT.
