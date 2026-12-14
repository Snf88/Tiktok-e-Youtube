# Growth log

Daily notes from the improvement run: what works now in history/mystery Shorts and TikTok, what we changed, what to
test next. Our own numbers come from `data/history.json`, `data/tiktok_stats.json` and `data/feedback.json`.

## 2026-12-14
**Our numbers.** YouTube: Pied Piper 186 views, pig trial 5 (both Shorts still private-upload limited until the API
audit). TikTok (owner, 13 Dec): Hope Diamond 150 views, Pied Piper 153 views and 11 likes, 0 new followers.
Owner liked the style B videos ("Muito muito bom este video") and asked for rotating voices (done 13 Dec).

**Found (web, 14 Dec):**
- YouTube Shorts: the first 3 seconds decide the swipe; test 15-35 s and let retention decide; 2-3 topical
  hashtags, more stop helping; most of a Short's push happens in the first 24-72 h; post daily rather than in
  bursts ([vidIQ](https://vidiq.com/blog/post/get-more-views-youtube-shorts/)).
- TikTok search/SEO: the first words of the caption weigh most; say the keyword aloud and show it on screen in the
  first 3 s (TikTok transcribes speech); 1-2 specific hashtags (never more than 5), skip #fyp/#viral; TikTok reads
  the video's file name when indexing ([Metricool](https://metricool.com/tiktok-seo/)).

**Changed:**
- YouTube hashtags capped at 3 (`channel.max_hashtags`), the story's own tags first, then #history (was up to 9
  mixed tags, which dilutes them; the first 3 show above the title).
- TikTok caption is tidied for every video (`script.tidy_caption`): text kept, generic tags removed, at most 4
  hashtags. The script prompt now asks for a first line that starts with the searchable story name.
- The video sent to Telegram is now named after the title (`the-soldier-who-kept-fighting-until-1974.mp4`
  instead of `short.mp4`), so the file the owner posts to TikTok carries the keywords.
- New ready-made videos say their keyword in the first sentence and show it on screen from frame one (Roanoke:
  the carved CROATOAN post; Onoda: the 1945 -> 1974 year counter).

**Test next:** compare TikTok views of the next 4 videos (tidy captions + descriptive file name) with the 150-153
baseline; try one 25-30 s video against the usual 35-40 s; ask the owner for YouTube Studio's "viewed vs swiped
away" figure once a Short is public.
