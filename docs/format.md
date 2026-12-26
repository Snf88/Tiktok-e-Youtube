# What makes the channel different

Owner's goal (24 Dec 2026): not one more channel of generic AI videos. This file is the test each story has to pass.

## What we found (24 Dec 2026)
- Ten YouTube searches for our own topics and for "weird history" returned Shorts from about 80 channels. Nearly all of the 70 covers
  viewed are simple cartoon people on a bright background with big captions, the same look as ours. Many tell our stories too: meat shower
  (10+ channels), eggnog riot (9), Wojtek (9), Mike the chicken (9).
- Every topic checked from `data/ideas_queue.txt` (Norton, Dexter, Baychimo, Mincemeat, the bucket, the cheese) already had a page of Shorts.
  The likely reason is that AI tools suggest the same famous "weird facts". This is an inference, not proven.
- YouTube will not monetise generic, repetitive or template-like content (inauthentic content policy).

## Applies now, in any art style
1. **Find the story in an old page, not in a list of weird facts.** Read digitised magazines and newspapers. Full-text search of all archive.org
   from a cloud session: `python scripts/old_pages.py '"a novel race"' '"cat race"'` (phrases a reporter of the time would use as a headline work
   best), then `python scripts/old_pages.py --read <item id> "<words on the page>"` prints the article. A story from an AI list or a listicle is only a last resort.
2. **Keep the page.** Save the item id, date, page number and scan. If no page can be found, say what the source is.
3. **Compare a second source** and say so in the video when they disagree. Never hide a doubt to make the story better.
4. **Check that nobody else tells it** (owner, 24 Dec 2026: only unique stories, on both platforms). Do it before writing the script.
   - *YouTube, automatic:* `yt-stats.yml` with `topics="<subject>: <what happened>"`. The verdict must be `UNIQUE` and none of the "closest" titles
     may tell the same story in other words. A `TOLD` with 8 videos or fewer can be a false alarm (words like "race" match anything): read all the
     titles in the log, and use the story only if every one of them is about something else. Check at most 15 stories a day: on 24 Dec about 40 used
     up YouTube's free daily searches (error 429, back at 08:00 Lisbon). Uploads share that allowance, so never check just before 16:17 or 19:47 UTC.
   - *TikTok, by hand:* TikTok has no free search API and its site must never be automated. Run WebSearch with
     `allowed_domains: ["tiktok.com"]`, once in English and once in Portuguese, with the names, place and year. A test with a famous story (Cardiff
     Giant) found its TikToks at once, so an empty result means something, but a search engine does not list every TikTok: say "found none", never
     "there are none".
   - Log both results in `docs/growth-log.md`. If either finds the story, choose another one.

## The look: "toon" (approved by the owner on 24 Dec 2026; all four daily videos from 26 Dec)
He picked the third sample (`samples/page-style/page3.html`) and asked for it in all 4 videos of the day.
- **Fixed host:** the hooded explorer with the lantern, from the logo. He never speaks; his gold eyes and small mishaps react to the story
  (dusted with flour, dodging the mob). His lantern lights the page. He is in every scene except, at most, a fast opening shot.
- **Full-screen cartoon:** thick dark outline, light-to-shade colours, big eyes, lit skies. Never copy a character or drawing of another channel.
- **The proof:** the real scan is the second scene, with the sentence highlighted, and the last scene stamps the page number.

### How to make a day (2 stories, 4 videos)
1. English folder `assets/flat/<slug>/`: `script.json` (`"look": "toon"`, each scene has `"art"` and `"narration"`), `art.js` (the
   drawings, `SC.<name>=(t,D)=>svg`, plus `SC.thumb`) and `clip.png` (the scan: black text on white, about 1000 px wide).
   Header comment of `art.js`: the sources, with page numbers and links' item ids.
2. pt-BR folder `assets/flat-ptbr/<slug>/`: only `script.json`, with `"source": "assets/flat/<slug>"` and `"order": N`. It reuses the same
   drawings; the 2 to 4 extra scenes of the longer episode are drawn in the same `art.js`. Text inside drawings: `L('English','Português')`.
   Times: `at(L('home','casa'))` is the second a word is spoken.
3. Reuse `assets/toon/lib.js`: `explorer`, `person` and `crowd` (hats, beards, moods, arms), `bee`, `pigeon`, `balloon`, `basket`, `house`, `tent`,
   `tree`, skies, `clip`, `stamp`, `pop`, `bubble`, `flame`. Put a new character there when a later story can use it.
4. `python scripts/preview_toon.py <folder>` makes a contact sheet without voice: check overlaps, text at the edges and heads under captions
   (captions sit at y 1440-1560). Then one review run with the four folders, as before.
Models: the bee race (`12-bees-raced-12-pigeons-guess-who-won`) and the balloon riot (`the-mob-that-sold-a-balloon-in-pieces`).
Cost: no AI pictures; about 0.2 s of CPU time per frame, so the four videos take about 20-25 minutes to render plus the TikTok voices.

## The weekly long video (owner, 25 Dec 2026: one per week, YouTube, Sundays at 15:00 Lisbon)
Same look, 16:9, 6 to 8 minutes, one subject with many short true stories (not one fact stretched). Model: `assets/long/he-lost-an-election-bet-so-they-buried-him-alive`.
1. **Subject:** he chooses from checked ideas. Offer 3 or 4 when none is chosen for the next Sunday; check with `yt-stats.yml`, `topics="--long <subject>: <what
   happened>"` (counts 4-20 minute videos as well), plus a web search on youtube.com and tiktok.com. Two sources for the main story.
2. **Folder** `assets/long/<slug>/`: `script.json` (`"look": "toon"`, `"format": "long"`, `"day"`: the Sunday, scenes with `art`, `narration`, and `chapter` on the
   scene that starts one), `art.js`, `img/` with the real pages and photos, cropped (a scene lists the ones it uses in `"img"`; draw them with `photo(...)`).
   About 1,000 words and 55 scenes of 4 to 9 seconds. Open with the strongest picture and finish that story only near the end.
3. **Drawing for 16:9:** floor at y = 880, captions below y = 930, top corner right belongs to the brand. The first part of the model's `art.js` has a street, a
   club room, a night hill, a grave, a river, a slope, wheelbarrows, a carriage, an organ and a coffin: copy what fits.
4. `python scripts/preview_toon.py <folder> [scenes]`: sheets of 10 scenes, four moments each. Look at every one. Then `python -m shorts.longform make <folder>`
   (about 10 minutes on 4 CPUs; `--only a,b` films only the scenes that were fixed) or the workflow `long-video.yml` (`make`, `telegram` on).
5. **Delivery** by Friday evening, in Telegram and on his PC. The Sunday run of `long-video.yml` uploads it by itself, public at 15:00; he stops it with
   "parar longo". `"hold": true` in `script.json` = it waits for his yes.
6. **Title and cover:** CLAUDE.md rule 18. Write ten titles, drop the ones that explain the story, search YouTube for the best one, and read it next to the cover text.
7. **Viewers come from the Shorts:** a Short of the same day tells one of the small stories, never the main one to the end. He links it by hand in YouTube
   Studio (Short > Related video), because no API can: send him the two links and the steps.

## Copies for the owner's PC
Toon videos weigh 29 to 61 MB, and copying a file to his PC from a cloud session allows 25 MB. Make the copy with
`python -c "from shorts import notify; print(notify.fit('<video>.mp4', 24.5))"` (no visible difference in a side-by-side frame). The full-quality file
stays in the `dia-<date>` release, which is the one published on YouTube.
