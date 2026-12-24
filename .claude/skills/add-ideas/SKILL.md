---
name: add-ideas
description: Fill the topic queue with new video ideas for the channel's niche. Use when the owner asks for ideas, a content plan, or wants specific topics posted next.
---
1. Read `config.yaml` → `channel` only, and the `topic` fields of the last ~100 items of `data/history.json`
   (`python -c "import json;print('\n'.join(h['topic'] for h in json.load(open('data/history.json'))[-100:]))"`).
2. Write ideas that are TRUE, specific, have a hook or twist, and are not in history or already queued.
   One line each: `<topic>: <one-line angle>`.
3. Check them on YouTube (CLAUDE.md rule 15): dispatch `yt-stats.yml` with `topics="Topic A: x | Topic B: x"` and keep only `UNIQUE` ones whose
   "closest" titles tell another story. Then do the TikTok check of `docs/format.md`, item 4. Look for stories in old magazines and newspapers, not in
   lists of weird facts: those are nearly always told already. Few unique ideas are better than many used ones.
4. Append to `data/ideas_queue.txt` (the daily run takes the first non-comment line and removes it).
5. Tell the owner (pt-PT) how many were added and the next 3 that will be published.
