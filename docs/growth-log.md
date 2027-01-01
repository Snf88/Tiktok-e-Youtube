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

## 2026-12-15 (midnight analysis the owner asked for)
**Our numbers (TikTok, owner screenshot 14 Dec 22:27 UTC).** Erfurt 149 views / 7 likes (38 s), pig trial 149 / 13
(40 s), Pied Piper 153 / 11 (47 s), Hope Diamond 153 / 1 (53 s), Ourang Medan 0 / 0 (44 s). YouTube: pig 59 views,
Erfurt 0, Children's Crusade just published. Every TikTok stopped at the ~150-view first test batch, whatever its
length. Like rate: pig 8.7%, Piper 7.2%, Erfurt 4.7%, Diamond 0.7%.

**Found (web):**
- A stall at 100-500 views is the normal first test, not a penalty; videos lose it on the first 1-3 s (swipe) and on
  completion. Shares are a rising signal: make the clip easy to send to a friend. One topic per account; never
  repost the same file; check Account status if a video gets 0 views
  ([cut.pro](https://cut.pro/en/blog/tiktok-stuck-at-200-views-2026)). 96% of reach comes in the first 10 days, so
  judge a video after 2-3 days.
- Big faceless Shorts channels win with repeatable formulas and a recognisable recurring visual: "What if you were
  raised by Spartans?", "X vs ancient Y", escalation timelines; personal "you" hooks; several formulas rotated so one
  slowing down does not stall the channel ([AITuber case study, vendor source](https://aituber.app/blog/skeleton-channel-case-study-million-views/)).
  A hand-drawn history channel tags titles "[NO AI]" and gets ~593K views per video, because viewers are tired of
  AI history ([OutlierKit](https://outlierkit.com/channel/animatedhistoryy)).
- History facts: low-medium competition, "most underrated" niche; scary stories and true crime are the bigger
  neighbours ([GhostShorts, vendor estimates](https://ghostshorts.com/blog/best-niches-for-faceless-youtube-shorts-2026)).

**Success pattern to test (hypothesis):** absurd true history (a trial, an animal, a royal delusion, a war lost to
birds) beats sad or "cursed object" stories; the first sentence states the absurd fact in under 10 words; the
ending invites a share or a "what would you do". Our pig (absurd) had the best like rate and the Diamond (curse) the
worst. Older published videos opened with 20+ word sentences, which likely lost the first 3 s.

**Changed (each upcoming video carries one logged improvement, `experiment` in script.json, copied to
data/history.json on publish):**
| Order | Video | Improvement (E = experiment) | Measure at 48 h |
| --- | --- | --- | --- |
| 1 | Cadaver Synod | E2: 8-word absurd-first hook (was 11 + teaser); share prompt in TikTok caption | views > 150, shares |
| 2 | Glass king | E2 control: same short hook, question in caption | compare with 1 |
| 3 | Emu War (moved up) | E3: absurd animal + war, 6 scenes, ~35 s | likes/views > 7% |
| 4 | Onoda | E4: "would you" ending, big characters, year counter from frame one | comments, completion |
| 5 | Roanoke | E5: pure mystery as control vs absurd | views vs 3 |
- Queue reordered: the strongest absurd stories first; Halley's Comet (weakest curiosity) moved back.
- The published voice for the Cadaver Synod and the glass king will start with the new short hook (their Telegram
  previews had the old first sentence).

**Next:** a recurring format to test, "What if you lived in ...?" / "X vs history" (fits style B and the 'you'
hook); a "NO AI" style line is not true for us (the voices are AI), so do not use it.
Ask the owner to run TikTok's Account check for the Ourang Medan 0-view video.

## 2026-12-15 (first 1,000 views)
**YouTube (API, 07:45 UTC):** Erfurt "The Meeting That Ended in a Sewage Pit" 1,070 views / 19 likes in 12 h
(39 s, public 19:49 UTC). Pied Piper 194 / 6 (48 s, 15:33 UTC), pig trial 62 / 0 (41 s, 09:51 UTC), Hope Diamond 5
(54 s, 13:06 UTC), Ourang Medan 3 (45 s). Children's Crusade (19:47 UTC) and Green Children are still private.
**What set Erfurt apart:** the shortest video (39 s); a gross, absurd, very visual hook ("NOBLES FELL INTO A SEWAGE
PIT"); posted in the evening in Europe, which is the US afternoon. The pig (also absurd, 41 s) went out at 09:51 UTC
and stalled, so posting time is the strongest candidate.
**Changed:** E6, scheduled runs moved from 10:17/16:17 to 16:17/19:47 UTC (11:17 and 14:47 in New York). Measure:
YouTube views at 24 h of the next 4 videos against the 10:17 ones. Keep short (under 40 s) and absurd-first hooks.

## 2026-12-15 (daily run, afternoon)
**Health:** one failure in 2 days, the 14 Dec 10:59 UTC daily run: the Ubuntu mirror failed while installing ffmpeg.
A scheduled run failing there would cost a day's video, so the step now retries 3 times (30 s apart).

**Found (web):**
- Loops: since 31 Mar 2025 every replay of a Short counts as a view. The loop works best when the ending echoes the
  opening (callback line) and the last frame looks like the first (visual match cut), with no silence at the seam.
  Shorts of 20-25 s finish most often; over ~35 s they rarely loop. Move the "follow" ask to the caption
  ([Virvid, vendor source](https://virvid.ai/blog/looping-structure-shorts-retention-2026);
  [vidIQ](https://vidiq.com/blog/post/double-youtube-watch-time-looping-shorts)).
- Freshness: big Shorts channels report that videos older than ~28-30 days get far fewer impressions since Sep 2025
  (analyst theory, not confirmed by YouTube) ([Search Engine Journal](https://www.searchenginejournal.com/youtube-shorts-algorithm-may-now-favor-fresh-over-evergreen/562661/)).
  So a steady daily output matters more than back catalogue: keep the 2/day buffer full.
- History TikTok: series and recurring formats build followers; comment-bait questions with set answers help
  ([Metricool](https://metricool.com/tiktok-strategy); [fluxnote](https://fluxnote.io/guides/tiktok-history-strategy)).

**Changed:**
- Engine: `LOOP_OUT` in `lib.js`. The last scene ends on the hook's picture and its final 0.35 s mirrors the opening
  punch-in, so the replay seam looks like one cut (E7). Test guards that it is used only in the last scene.
- Three new ready-made videos with a logged experiment each. Preview renders: Mary Celeste 33.3 s, Voynich 39.7 s,
  Tunguska 37.5 s (the voice is slower than my word-count estimate; the next scripts need ~70 words for 30 s):
| Video | Improvement | Measure at 48 h |
| --- | --- | --- |
| Mary Celeste ("This Ship Was Found With Nobody on Board") | E7: loop seam, 33 s | YouTube views > 150 (replays count), % viewed |
| Voynich ("Nobody Can Read This 600-Year-Old Book") | E8: 7-word "you can't" hook; ending with 3 answers to pick (language, code, hoax) | comments > 0 (every video so far: 0) |
| Tunguska ("Something Exploded Over Siberia and Left No Crater") | E9: new topic family (disaster from the sky), whole forest falls on frame one | 3-s hold, views > 150 |
- Facts: the queued Tunguska line said "80 million trees"; Wikipedia calls that figure an overestimate, so the line
  and the video use the measured area (about 2,150 km², bigger than Greater London's 1,572 km²).
- Queue: 5 new high-curiosity topics (Molasses Flood, SS Baychimo, Dyatlov Pass, Mad Jack Churchill, Acoustic Kitty).

**Test next:** if the loop videos (Mary Celeste, Voynich, Tunguska) beat the 35-40 s ones on YouTube views, make the
loop seam and ~30 s the default for every new video.

## 2026-12-15 (evening: missing cover)
- The Cadaver Synod Short went out on YouTube without its cover (owner added it by hand). The upload code swallowed
  any cover error silently, so the cause is unknown. Now the cover upload retries 3 times (20 s apart, in case
  the new video is still processing), logs the result, and Telegram always gets the cover; if YouTube refused it,
  the message says so and how to add it in YouTube Studio.
- Bug found: scheduled runs never sent Telegram (`inputs.telegram == false` is true when there are no inputs),
  so the publish-day reminder and TikTok caption were skipped. Fixed in daily-video.yml.
- Pope video: 5 views after under 2 h (the 16:17 run started 80 min late, at 17:38 UTC). Judge it at 24-48 h;
  Erfurt needed ~12 h to reach 1,070.

## 2026-12-16 (morning check, owner: "last night's videos did not catch on")
**YouTube (API, 06:40 UTC):** Pope / Cadaver Synod 254 views, 6 likes (38 s, public 17:42 UTC, ~13 h). Children's
Crusade 60 views, 2 likes (39 s, the owner made it public 21:30 UTC, ~9 h). Erfurt 1,214 / 19; Pied Piper 199;
pig 67; Hope Diamond 5; Ourang Medan 4. Channel: 1,570 views, 1 subscriber.
**Reading:** the Pope is our second-best video (3.8x the pig), so the absurd-first hook helped. The Crusade is weak:
its first sentence is 19 words and opens on a date ("In 1212, thousands of young people ... without any weapons"),
and the story is sad, not absurd. It is the only recent video without the short absurd hook (it was made before E2).
**Changed:** the topics made after the pause start with the absurd ones (Molasses Flood, Acoustic Kitty, Mad Jack
Churchill), the darker mysteries (Dyatlov, Baychimo) after them. Rule for new scripts kept: first sentence under 10
words, the absurd fact first, no date first.
**Need from the owner:** TikTok views for the Pope and the Crusade, and YouTube Studio's "Viewed vs swiped away" for
both (the API token cannot read retention).

## 2026-12-17 (retention unlocked)
The refresh token now has yt-analytics.readonly (owner re-authorised 17 Dec); `yt-stats.yml` prints average % viewed.
**Average % viewed (YouTube Analytics, 17 Dec 20:05 UTC):** Erfurt 68.9% (26 s of 39), Pope 54.4%, Pied Piper 54.3%,
pig 47.8%, Children's Crusade 42.4%, Ourang Medan 37.5%. Views now: glass king 1,806 in ~27 h (best so far), Erfurt
1,223, Emu War 363, Pope 313, Onoda 160 (3 h), Crusade 129.
**Reading:** views follow retention. Our two hits are the absurd, very visual stories with a one-line hook
(sewage pit, a king made of glass). Under ~50% viewed, a Short stalls near 100-300 views. Target for every new
video: above 60% viewed.

## 2026-12-20 (quick review after the pause)
**Health:** every scheduled run on 18 and 19 Dec published (4 of 4, no failures); the 07:12 UTC smoke test passed.
**YouTube (API, 20 Dec 13:30 UTC):** channel 8,697 views, 5 subscribers, 15 videos. Glass king 1,827; Erfurt 1,228;
Mary Celeste 1,120; Onoda 1,073; Voynich 1,036; Tunguska 1,011; Roanoke 921 and Shackleton 892 (both under a day old);
Emus 389; Pope 314; Pied Piper 203; Crusade 137; pig 72.
**Average % viewed (Analytics, lags ~2 days):** Erfurt 68.5%, glass king 67.8%, Pope 65.6%, Pied Piper 54.3%,
Voynich 50.9%, Onoda 49.2%, Crusade 48.7%, pig 47.8%, Emus 45.4%. Mary Celeste and Tunguska have no retention yet.
**TikTok:** no new numbers since 17 Dec (every video stuck near 150 views); asked the owner for a fresh screenshot.
**Reading:**
- Since 17 Dec almost every video gets ~900-1,100 views in its first two days: that is the new floor the feed gives
  us. Breaking past it takes retention above ~65%, which only the absurd "a silly thing turns deadly or ridiculous"
  stories reach (Erfurt, glass king, Pope). Serious mysteries (Voynich, Onoda) and sad stories sit near 50%.
- Loop test (E7-E9): Mary Celeste (34 s, loop) 1,120 and Tunguska (35 s, loop) 1,011 in ~2 days, vs Voynich (38 s)
  1,036 and Onoda (42 s) 1,073 in ~3 days: a small edge for the shorter loop videos, not yet clear. Keep the loop
  seam as the default; judge again with retention data on 22 Dec.
- Comments: still 0 on every video, so endings that ask a question are not working by themselves yet.
**Found (web):** vidIQ's 2026 algorithm notes: every start or replay counts as a view, but reach is decided by the
seed audience's viewed-vs-swiped share; the first 1-3 s must state the topic or payoff, and channels with 200+ Shorts
grow steadily, so volume matters ([vidIQ](https://vidiq.com/blog/post/youtube-shorts-algorithm/)).
**Small adjustments applied:**
1. Topic order: the four new ready-made videos lead with three absurd ones (Molasses Flood, Acoustic Kitty, Mad Jack)
   before the darker Dyatlov Pass; six new queued topics are all absurd-first (Emperor Norton, the 1904 marathon,
   Mike the Headless Chicken, Timothy Dexter, Operation Mincemeat, the London Beer Flood).
2. Word budget corrected with real numbers: the Mary Celeste script had 97 words and ran 33 s, so ~80-88 words land
   near 30 s; the new scripts have 80-88.
3. Endings: instead of an open question alone, two videos end on a concrete either-or the viewer can answer in one
   word (Kitty: "taxi or happy life?"; Molasses: "could you have outrun it?").
| Video | Improvement | Measure at 48 h |
| --- | --- | --- |
| Molasses Flood ("A Wave of Syrup Flooded Boston") | E10: absurd object as the villain + "could you outrun it?" over the loop seam | % viewed > 60%, comments > 0 |
| Acoustic Kitty ("The CIA Turned a Cat Into a Spy") | E11: animal hero, two-versions ending (taxi or happy life) | comments > 0, likes per 1,000 views |
| Mad Jack Churchill ("The Officer Who Fought WWII With a Sword") | E12: one larger-than-life character, props that move with him | views > 1,100 floor, % viewed > 60% |
| Dyatlov Pass ("9 Hikers Cut Their Tent Open From Inside") | E13: the owner's own example cover line "9 HIKERS FLED THEIR TENT. WHY?" and a hook that moves in frame one | views vs Mary Celeste at 48 h |
**Test next:** on 22 Dec read retention for Mary Celeste and Tunguska (loop) and for Roanoke and Shackleton; if
absurd beats mystery again, make 2 of every 3 new videos absurd-first.
**TikTok pt-BR (owner screenshot, 20 Dec 13:21 UTC; same account, 1 follower, 62 likes):** Roanoke 285, Shackleton 191,
Tunguska 182, Mary Celeste 182, Voynich 65, Onoda 61; 0 comments everywhere. The pt-BR versions run 40-51 s, longer
than the English ones; the shortest (Tunguska, 40 s) got the most likes (6).

## 2026-12-21 (daily run: videos for 22 Dec)
**Health:** every run since 20 Dec is green (posting run 20:19 UTC, Telegram inbox, weekly report 21 Dec). No new owner notes in `data/feedback.json`.
**Tomorrow (22 Dec):** YT1 "The Officer Who Fought WWII With a Sword" (Mad Jack), YT2 "9 Hikers Cut Their Tent Open From Inside"
(Dyatlov Pass), TT1 "Histórias Absurdas #3" (Mad Jack, 10 scenes) and TT2 "Histórias Absurdas #4" (Dyatlov, 10 scenes).
**Fixes:** the queue still began with the two topics already made for 21 Dec (Molasses, Acoustic Kitty) and the two made for
22 Dec; removed, and five new absurd-first topics added (Frank Hayes, Kentucky Meat Shower, Pig War, War of the Bucket, Wojtek).
The two English captions still ended in #lostledger; now #wonkyyore. In pt-BR episodes the top label moved from y 170 to 215
so long Portuguese labels no longer touch the series badge.
| Video | Improvement | Measure at 48 h |
| --- | --- | --- |
| TT1 Mad Jack (#3) | E14: two scenes made only for the long version (his three weapons popping one by one; close-up on the march he played) instead of padding narration | TikTok views above the 150-280 band, first comment |
| TT2 Dyatlov (#4) | E15: first dark mystery in the pt-BR series, told as a timeline (who, the night, the search, May) | views vs TT1 the same day; comments with theories |

## 2026-12-22 (daily run: videos for 23 Dec)
**Health:** every run since 21 Dec is green (posting runs 16:55 and 20:20 UTC). No new owner notes in `data/feedback.json`.
**Tomorrow (23 Dec):** YT1 "This Olympic Champion Ran on Rat Poison" (1904 marathon), YT2 "This Chicken Lived 18 Months Without a Head"
(Mike), TT1 "Histórias Absurdas #5" (marathon, 10 scenes) and TT2 "Histórias Absurdas #6" (Mike, 10 scenes).
**Sources:** marathon: Smithsonian and Wikipedia (32 starters, 14 finishers, about 90°F, Lorz 3:13 disqualified, Hicks 3:28:53, Carvajal
4th). Mike: Guinness World Records and Wikipedia (10 Sep 1945 to 17 Mar 1947, 25 cents, $4,500 a month, valued at $10,000).
**Engine:** new pieces in `lib.js`: rooster (with or without head, no blood), dog, runners with bibs, 1904 car, scrolling road, cheering
crowd, farmyard, sideshow tent, bottles, medal. All four videos use the camera reframes and expressive faces.
**Queue:** two topics used, three added (Pizza Funeral, Stork Derby, Straw Hat Riot): 13 lines. The search showed articles about them,
not a wall of Shorts; check YouTube itself again before making them.
| Video | Improvement | Measure at 48 h |
| --- | --- | --- |
| YT1 Marathon | E16: a new absurd event every 4-5 s instead of one story line | % viewed > 60% |
| YT2 Mike | E17: the impossible fact is visible in the first frame, yes/no ending | viewed vs swiped, comments > 0 |
| TT1 Marathon (#5) | E18: a list of disasters, each its own mini-story | watch time, views above 150-280 |
| TT2 Mike (#6) | E19: second animal hero of the series | views vs TT1 the same day |
**Covers:** the first covers hid the runner's head and the chicken's missing head behind the text. Rule for `thumb.html`: the page is
lifted 240 px and the text ends near y 840 of the cover, so the character's top must sit at y 1120 or lower in the art (feet up to 1890).

## 2026-12-23 (daily run: videos for 24 Dec)
**Health:** every run since 22 Dec is green (posting runs 16:57 and 20:27 UTC). No new owner notes in `data/feedback.json`.
**Tomorrow (24 Dec):** YT1 "Eggnog Started a Riot at West Point" (Christmas Eve 1826, exactly 200 years earlier), YT2 "A Dead Jockey Won This
Horse Race" (Frank Hayes, 1923), TT1 "Histórias Absurdas #7" (eggnog, 10 scenes) and TT2 "Histórias Absurdas #8" (Hayes, 10 scenes).
**Sources:** eggnog: History.com and Wikipedia (260 cadets, 13 found in room 5, 19 cadets found guilty, Davis detained but not tried).
Hayes: Guinness World Records, Wikipedia and Snopes (first deceased jockey to win; 20-1 and 5-1 odds are both reported, so no odds in the
video; the "Sweet Kiss of Death" nickname is poorly sourced, so the episode says "dizem que").
**Engine:** new pieces in `lib.js`: galloping and jumping horse with a jockey who can collapse, race course, brush fence, winning post, barracks
room, snowy academy, punch bowl, cadets and officers, night boat, "forbidden" signs.
**Queue:** one topic used (12 lines left); the eggnog story was added for the date.
| Video | Improvement | Measure at 48 h |
| --- | --- | --- |
| YT1 Eggnog | E20: published on the story's exact 200th anniversary | views above the 1,100 floor, comments > 0 |
| YT2 Hayes | E21: the impossible claim is the first frame, yes/no verdict at the end | viewed vs swiped, comments > 0 |
| TT1 Eggnog (#7) | E22: first seasonal episode of the series | views above 150-280, shares |
| TT2 Hayes (#8) | E23: one impossible fact stretched into a race | watch time vs TT1 the same day |

## 2026-12-24 (TikTok opening test)
**TikTok (owner screenshots, 24 Dec):** the six episodes of 21-23 Dec got 49-73 views (mean 62), against 182-285 for the four short pt-BR
videos of 18-19 Dec. Retention of the CIA cat (66 views): TikTok says most viewers stopped at 0:02; about 10% are left after ~6 s and
that share stays almost flat to the end, so on this video the loss is in the opening, not in the length. One video, few views.
**Roanoke (19 Dec, 51 s, 272 viewers):** 98.7% of the traffic is For You, so TikTok does show it to strangers; most viewers stopped at 0:01;
viewers are 81.9% in Portugal and 4.7% in Brazil, although the voice is pt-BR. Whether the accent makes them leave is not proven: the owner
decides about a pt-PT voice, and it must be tested apart from the opening.
**Reading:** in all six episodes the first line is the title read aloud (the same words are in the title band, the caption and the label),
and the second line, which starts at about 2-3 s, is background: a date, a place or a name.
**Opening rule under test (TikTok episodes, first 6 s only):**
1. First frame is the most dramatic moment of the story, already moving. No character standing still.
2. First line does not repeat the title band: it adds what is at stake or what went wrong, in 10 words or fewer.
3. Second line raises a doubt that only the end answers. No date, place or surname before about 6 s; put them in the third line.
4. No label in the first 2 s that repeats the title. Facts stay exact: say who claims what when versions differ.
Example (cat). Now: "A CIA transformou um gato em espião. Era a Guerra Fria..." New: "Este gato era um espião da CIA. E a primeira missão pode ter
acabado debaixo de um táxi." over the taxi braking in front of the cat.
| Video | Improvement | Measure at 48 h |
| --- | --- | --- |
| 25 Dec TT1 only (TT2 keeps the old opening as the control; same music, length and series badge) | E24: opening rule above | retention at 0:03 and views, TT1 vs TT2 |

## 2026-12-24 (daily run: videos for 25 Dec)
**Health:** every run since 23 Dec is green (posting runs 16:57 and 20:20 UTC). No new owner notes in `data/feedback.json`.
**Tomorrow (25 Dec):** YT1 "Meat Rained From a Clear Sky" (Kentucky Meat Shower, 1876), YT2 "This Bear Was a Soldier in World War II" (Wojtek),
TT1 "Histórias Absurdas #9" (meat, 10 scenes) and TT2 "Histórias Absurdas #10" (Wojtek, 10 scenes). First day with the VoxCPM2 voices and the
rotating TikTok music.
**Sources:** meat: Wikipedia, Mental Floss, Scientific American (3 March 1876, 100 by 50 yards, two tasters: mutton or venison; muscle, cartilage
and lung; vultures are the most accepted explanation, not proven). Wojtek: Wikipedia and Snopes (cub taken in April 1942, enlisted as a private to
board the ship, paybook, number 253, shell emblem, corporal, Edinburgh Zoo 1947-1963). The crates at Monte Cassino are disputed in part, so both
videos say "soldiers said". Smoking is doubtful, so it is left out.
**Engine:** new pieces in `lib.js`: standing bear who marches, salutes, wrestles and carries things (`bearSvg`, `poseBear`), meat rain, vultures,
soap kettle, microscope, museum jar, Polish soldiers, troop ship, Monte Cassino.
**Lesson:** never give a character the id `a` or `b`: labels use those ids and hide it.
**Queue:** two topics used, two added (Jackson's cheese, the Moon Hoax): 12 lines. Both topics of the day are well known, so the angle carries them.
| Video | Improvement | Measure at 48 h |
| --- | --- | --- |
| YT1 Meat | E25: the impossible event is under way in frame one, the gross answer comes last | % viewed > 60% |
| YT2 Wojtek | E26: third animal hero, new bear rig | views vs Mike and Kitty, likes per 1,000 views |
| TT1 Meat (#9) | E24: opening rule under test (see above) | retention at 0:03 and views, TT1 vs TT2 |
| TT2 Wojtek (#10) | Control for E24 (old opening); E27: bear rig | same numbers as TT1 |
**Fixes after the render:** the covers hid the characters' heads behind the text, so the characters are smaller (scale 4.1 for a person, 1.75 for
the bear). `tidy_caption` treated the episode number (#9) as a hashtag and moved it to the end of the TikTok caption in every episode so far; it now
stays in the first line, and all four hashtag places go to real hashtags.

## 2026-12-24 (evening: why views dropped, and two new rules)
**Numbers.** Shorts of 17-19 Dec averaged about 1,030 views, those of 20-23 Dec about 540. On 21 Dec, 98% of views came from the Shorts feed. YouTube
confirmed a Shorts bug on 21 Dec and later marked it fixed; other creators report less feed traffic since early December. Cause not proven.
**Topics.** The number of rival videos says nothing (nearly every topic fills the 50 results). Their total views do, in our 16 Shorts of 16-23 Dec:
under 1M rival views we averaged 1,169 (4 videos), 1-10M 758 (5), over 10M 614 (7); Spearman -0.5. Mike the Headless Chicken had the most (67M) and
got 4 views. Small sample; the 12-15 Dec videos (new channel) do not follow it.
**Slots.** The afternoon video beat the evening one on 7 of the 8 days from 16 to 23 Dec.
**Changed (CLAUDE.md rule 15, from the videos of 26 Dec):** only `OPEN` topics, stronger story in YT1. Queue: Timothy Dexter (2.0M), Operation Mincemeat
(5.3M) and London Beer Flood (8.4M) removed; Leicester balloon riot (2k), Berners Street hoax (35k), Cardiff Giant (57k) and Tanganyika laughter
(876k) added. Facts still need the usual check when each script is written.
| Rule | Experiment | Measure |
| --- | --- | --- |
| OPEN topics only | E28 | average views at 48 h back above 1,000 (review 2 Jan) |
| Stronger story in YT1 | E29 | YT1 + YT2 total per day vs 20-23 Dec (about 1,090) |

## 2026-12-24 (night: the toon look starts on 26 Dec)
**Owner's choice:** sample 3, a full-screen cartoon with the lantern explorer, for all four daily videos from 26 Dec. **Start date: 2026-12-26.**
It starts the same day as rule 15 (OPEN topics, stronger story in YT1), so the first week cannot separate the two effects. TT1 keeps the
opening rule and TT2 the old opening (E24); both have the new look, so that test stays valid.
**Tomorrow+1 (26 Dec):** YT1 and TT1 (#11) the bee and pigeon race of 1888; YT2 and TT2 (#12) the Leicester balloon riot of 1864.
**Rivals (yt-stats.yml, 24 Dec):** bee race 0 videos; balloon riot 5 videos, 1,679 views in total. Two rival titles say "50,000 people destroyed this
balloon", so ours is about the pieces that were sold.
**Sources:** race: Popular Science Monthly, Dec 1888, p. 287 (scan shown); Ashburton Guardian, 23 Feb 1889, p. 3 (wager by a pigeon fancier, a drone
first, working bees late). The two disagree on the order after the first bee, so the video says who says what. Riot: Henry Coxwell, My Life and Balloon
Experiences (1889), pp. 230-236 (his letter of 12 July 1864, scan of p. 233 shown; a visitor's letter counts five policemen, Coxwell eight; 500
pounds from Leicester) and p. 247 (the new balloon was paid for by subscriptions). "Newest" in the rumor bubble follows p. 230-231.
| Video | Improvement | Measure at 48 h |
| --- | --- | --- |
| YT1 Bees | E30: toon look, explorer host, a story nobody else tells, real page as proof | viewed vs swiped, views, subscribers |
| YT2 Balloon | E31: first-hand letter, comic crowd scenes, question about buying a piece | views, comments |
| TT1 Bees (#11), TT2 Balloon (#12) | E24 continues inside the new look | retention at 0:03 and views, TT1 vs TT2 |

## 2026-12-26 (daily run: videos for 27 Dec)
**Health:** both posting runs of 25 Dec are green, no new owner notes. The long video of 27 Dec was already made and sent.
**Tomorrow (27 Dec):** YT1 and TT1 (#13) the goose tub race of Omaha, 1869; YT2 and TT2 (#14) the peanut and toothpick bets of 1900, the Short that goes with the long video.
**Rivals (yt-stats.yml, 26 Dec):** both `UNIQUE`, 0 videos. Web search on tiktok.com in English and Portuguese: found none.
**Sources:** goose race: Pittsburgh Gazette, 27 July 1869, and Flag of Our Union, 28 Aug 1869, read in full; both copy one Omaha report. Peanut: Strand Magazine, Feb 1901,
pp. 186-187 (photo shown); Frederick News, 18 Nov 1892, p. 3, through barrypopik.com (two hours on Chestnut Street, Philadelphia).
**Scans:** page images of archive.org live on servers named `ia*.us.archive.org`, which the cloud environment blocks one by one. The owner allowed `ia600905.us.archive.org` (Gazette);
the metadata of an item (`server` and `dir`) names the one it needs, and `update_environment` asks him for it. Do this first, not at the end.
**Length:** the Pokka voices speak about 2.9 words per second, so 150 words gave only 52 s. A TikTok episode needs at least 175 words to pass one minute; both were made again longer.
**Drawings to reuse:** goose, washtub, team of twelve, pond, reeds, mud (goose race `art.js`); portrait slope, town street, kneeling man (peanut `art.js`).
| Video | Improvement | Measure at 48 h |
| --- | --- | --- |
| YT1 Goose race | E36: slapstick race with a running joke and a "Bob or Sully?" question | average % viewed, comments |
| YT2 Peanut | E37: real photograph as scene two; E34: the owner links it to the long video | views of the long video that come from Shorts |
| TT1 (#13), TT2 (#14) | E24 continues: opening rule in TT1, old opening in TT2 | retention at 0:03 and views |

## 2026-12-25 (daily run: 26 Dec was ready, two new stories)
**Health:** both videos of 24 Dec were posted, no failed daily run, no new owner messages. The four videos of 26 Dec were made, sent and copied to the PC
on 24 Dec, so nothing was made or sent again.
**Queue checks** (`yt-stats.yml` plus a web search on tiktok.com in English and Portuguese): the cat race, the goose race and both cow races are `UNIQUE`
on YouTube with 0 rival videos, and no TikTok was found that tells them. The cow of 1894 was left out: one report only, and two cow races would look alike.
| Story | Page (archive.org id) | Other prints | Take care |
| --- | --- | --- | --- |
| Goose tub race, Omaha 1869 | Pittsburgh Gazette, 27 July 1869 (`per_pittsburgh-weekly-gazette-895_pittsburgh-weekly-gazette_1869-07-27`), quoting the Omaha Republican | Flag of Our Union, 28 Aug 1869 (`sim_flag-of-our-union_1869-08-28_24_35`); Columbia Spy, 7 Aug 1869 | All are copies of one report, so say "one Omaha paper". Six PAIRS of geese per tub. Hart won although his tub tipped over; the Columbia Spy misprints "both took the prize". The page does not say who the men were or the exact day |
| Cow beats mare, New Richmond 1913 | Gettysburg Times, 5 May 1913 (`gettysburg-times-1913-05-05`) | New Oxford Item, 8 May (`new-oxford-item-1913-05-08`); Bedford Gazette, 16 May (`bedford-gazette-1913-05-16`) | Same news-agency text in all three; look for a Wisconsin paper. The mare had to trot or pace, the cow could go as she pleased: that is the twist. Winnings: 24 dollars |

## 2026-12-24 (late: only unique stories, favourite music, two fixes)
**Owner's rule:** only stories with no similar videos on YouTube or TikTok. `topic_check.py` now says `UNIQUE` only for at most 5 rival videos with
under 10,000 views together (before: under 1 million views). For the videos of 26 Dec: web search on tiktok.com, in English and in Portuguese,
found no TikTok about the bee race or the Leicester balloon riot.
**Music:** the owner's two favourites (electro-swing, referencia-simao) now play 3 times in 9 each, the other three once each, from 27 Dec.
**Fixed:** the two TikTok episodes of 26 Dec weigh 56 and 61 MB and Telegram refuses files over 50 MB, so the bot now sends a copy that fits and the
release keeps the full-quality file. The covers hid the pigeon and the balloon behind the title; the drawings moved down.
`daily-video.yml` with `revise_run=resend` and `topic="<day> TT1 TT2 --covers"` sends videos again without rendering them.
| Rule | Experiment | Measure |
| --- | --- | --- |
| Unique stories only | E32 | views at 48 h and viewed vs swiped, 26 Dec to 1 Jan vs 20-23 Dec (mixed with the toon look, E30) |

**Queue emptied and refilled with stories found in old pages.** All 12 queued topics were told already (20 to 99 rival videos each: Baychimo, Norton, Pig
War, the bucket, pizza funeral, stork derby, straw hats, Jackson's cheese, Moon Hoax, Berners Street, Cardiff Giant, Tanganyika). New ones, each
searched on YouTube and on tiktok.com, the latter in English and Portuguese: no video found that tells it. The free YouTube searches of the day ran
out, so the cat race was checked with a web search on youtube.com only: run `yt-stats.yml` for it once more before writing it. "Parrot as witness" has
many videos about a murder case of today, so the Dublin title and hook must lead with the kiss and the bite, not with "witness".
| Story | Page (archive.org id) | Second source | Take care |
| --- | --- | --- | --- |
| Parrot witness, Dublin | Illustrated London News, 11 Jan 1845 (`sim_illustrated-london-news_1845-01-11_6_141`), full court dialogue | The Nonconformist, 15 Jan 1845 (`per_noncomformist_the-noncomformist_1845-01-15_5_204`) | The boy was not the thief: Mr Davis said he did not think Mr Moore stole it. American papers of 1864 retold it as "the thief was bitten" |
| Losers' Carnival, 1900 | Strand Magazine, Feb 1901, from p. 185, with photos (`sim_strand-magazine_1901-02_21_122`) | Small-town papers of Nov and Dec 1900 (`per_sharp-county-record_1900-11`, `per_lamar-register_1900-12`) | "Half a million bets" is the magazine's own estimate. Crop the racist wording out of the scan |
| Cow beats horse, 1894 | Daily Texarkanian, 23 Oct 1894 (`per_daily-texarkanian_1894-10`) | Look for a Michigan paper before writing; if none, say it is one report | Edward White was a Black farmer: draw him with dignity, crop the wording of the time |
| Cat race of Bisbee, 1923 | Coconino Sun, 20 July 1923, quoting the Bisbee Review (`per_coconino-sun-1898_1923-07`) | Los Angeles Times, 12 July 1923 (`sim_los-angeles-times_the-los-angeles-times_1923-07-12_42`) | One cat was called "Volstead, Jr.", a Prohibition joke that needs half a sentence |

## 2026-12-25 (ideas for the weekly long video; the owner chooses)
YouTube checked with `yt-stats.yml` and `topics="--long ..."` (Shorts, any length, and 4-20 min), plus a web search on youtube.com and tiktok.com.
The first long video (Dijon 1951, style B, 24 Dec 18:00) had 5 views after 16 hours; the channel has 7 subscribers.
| Idea | Same story on YouTube | Sources read so far | Take care |
| --- | --- | --- | --- |
| Election bets of 1900, up to a loser put in a coffin and buried | none found | Strand Magazine, Feb 1901, pp. 185-191 (photos); Daily Colonist, 18 Nov 1900, "Election Bets" (Sweeney, Rummey, Hansel) | Burial: also in the St. Louis Post-Dispatch, 11 Nov 1900, "Buried Alive With Bryan" (`per_st-louis-post-dispatch_1900-11-11_53_82`). Neither says earth was thrown on the coffin. The Strand calls the peanut bet "brand-new", but barrypopik.com cites one from Philadelphia in Nov 1892 |
| Hermann Zeitung, the tailor who posted himself in a box, 1890-1893 | none found; other people who posted themselves (Reg Spiers) do have Shorts | worldsfairchicago1893.com, 3 Oct 2023, which lists the newspapers of the time | Reports disagree on dates and height; read the newspapers first |
| Wheelbarrow men Potter and Federmeyer, 1878-1879 | 2 Shorts (4,771 views) and one podcast episode | ultrarunninghistory.com; Fort Wayne Sentinel, 21 June and 2 Aug 1879; National Police Gazette, 23 Aug 1879 | Federmeyer was accused of skipping part of the route |
| Quail bet: one (or two) a day for 30 days, Walcott 1883 | none found (all matches are about farming or food) | Leslie's Weekly, 27 Jan 1883; Atlanta Constitution, Jan-Feb 1883 | The Atlanta text of 20 Feb is partly an advert for a stomach remedy |
Already told, so dropped: Dornon on stilts (12), Lebaudy (19), Harden-Hickey (7), Chadron cowboy race (23), Dr Tanner's fast (9). Louis de Rougemont: 91 matches, many of them false.

**He chose the election bets.** First weekly long video in the toon look: `assets/long/he-lost-an-election-bet-so-they-buried-him-alive`, for Sunday 27 Dec at
15:00 once he says yes. For the Short of the same day (the Losers' Carnival is in the queue): tell the peanut, the organ or the eggs, not the end of the coffin
story; say that the peanut bet was not new (Philadelphia, reported by the Frederick News, Maryland, 18 Nov 1892); reuse the 16:9 drawings.
| Video | Improvement | Measure at 7 days |
| --- | --- | --- |
| LONG Election bets | E33: toon look in 16:9, 57 scenes, real photographs, coffin story opened in second one and closed at the end | average % viewed and views, against Dijon (5 views at 16 h) |
| LONG + Short of the day | E34: related-video link from the Short | views of the long video that come from Shorts |

## 2026-12-26 (titles, owner's request)
He wants more click-worthy titles, above all for the long videos; he likes the cover that says only "HE LOST THE BET". Rule 18 in CLAUDE.md. The election bets video changes
from "He Lost an Election Bet. So They Buried Him Alive." to "He Bet His Own Funeral": the bet was that the loser is buried alive and pays for the funeral (Strand).
"The Loser Gets Buried Alive" was dropped: a fishing video already has almost that title.
| Video | Experiment | Measure |
| --- | --- | --- |
| Long videos from 27 Dec | E35: title of at most 45 characters that does not repeat the cover | click-through rate in YouTube Studio at 7 days |

## 2026-12-27 (daily run: videos for 28 Dec)
**Health:** both posting runs of 26 Dec and the long video of 27 Dec are green; no new owner notes.
**Tomorrow (28 Dec):** YT1 and TT1 (#15) the parrot witness of Dublin, 1845; YT2 and TT2 (#16) the cat race of Bisbee, 1923.
**Rivals (yt-stats.yml, 27 Dec):** both `UNIQUE`, 0 videos. Web search on tiktok.com in English and Portuguese: found none (only the modern murder case for "parrot witness").
**Sources:** parrot: Illustrated London News, 11 Jan 1845, p. 23 (page shown); The Mirror, 4 Jan 1845 (Moore bought it in July); The Spectator, 11 Jan 1845 (he lost his money).
Cats: Coconino Sun, 20 July 1923, p. 6 (page shown), quoting the Bisbee Review; Los Angeles Times, 12 July 1923. 60 miles an hour = 97 km/h; 75 yards = 69 m; 10 feet = 3 m.
**Scans:** the owner allowed `ia601909.us.archive.org` and `ia600509.us.archive.org`.
**New in `lib.js`:** `parrot` (stretches its neck, talks, bites), `cat` (sit, run, flat; wire harness, bow), `tune` (music notes). In the parrot `art.js`: court room, bird cage with cloth, Dublin street.
**Queue:** one story left (the cow of New Richmond), so the next run has to look for new ones in old pages.
| Video | Improvement | Measure at 48 h |
| --- | --- | --- |
| YT1 Parrot | E38: dialogue comedy with animal sounds instead of a race, opening on the bite | average % viewed, shares |
| YT2 Cats | E39: a race where nobody runs, and "the runner or the one who swears?" | comments, viewed vs swiped |
| TT1 (#15), TT2 (#16) | E24 continues: opening rule in TT1, old opening in TT2 | retention at 0:03 and views |

## 2026-12-28 (daily run: videos for 29 Dec)
**Health:** both posting runs of 27 Dec and the weekly report of 28 Dec are green; no new owner notes.
**Tomorrow (29 Dec):** YT1 and TT1 (#17) the potato duel of Kentucky, 1840s; YT2 and TT2 (#18) the Custard Pie Association of Hartford, Maine, 1900.
The cow of New Richmond stays in the queue: after bees, geese and cats, one more animal race would look alike.
**Rivals (yt-stats.yml, 28 Dec):** both `UNIQUE`, 0 videos. Web search on tiktok.com in English and Portuguese: found none.
**Sources:** duel: The Youth's Companion, 10 Apr 1890, p. 204 (column shown); Sacramento Daily Record-Union, 14 Oct 1889; Decatur Daily Republican, 3 Oct 1889. All go back to one teller,
Dr. Morrison, about 40 years later; year (1843 or 1848) and town (Millersburg or Millerstown) differ, so the video says "the story" and "they say", and the description explains it.
Pie: Age-Herald, 2 Sept 1900, p. 12 (lines shown, the dots mark a cut), from the New York Tribune; Army and Navy Journal, 28 Aug 1897, and New York Times, 2 Oct 1897 (20 inches, life membership).
**Scans:** the owner allowed `ia600605.us.archive.org`, `dn711406.ca.archive.org` and `ia601400.us.archive.org`. archive.org may redirect to another server each time: use the `server` of the metadata in the address.
**Drawings to reuse:** potato, measure of potatoes, splat, church, pulpit, bed, fist, pistol (duel `art.js`); pie, puddle, baker's hat and apron, stove, blindfold, warship, lake camp (pie `art.js`).
**Lesson:** a drawing kept in a top-level `const` loses its colours, because gradients are registered on each frame: make it a function.
| Video | Improvement | Measure at 48 h |
| --- | --- | --- |
| YT1 Potato duel | E40: two-man slapstick instead of animals or a race; the odd weapon is on screen in frame one | viewed vs swiped, comments |
| YT2 Pie | E41: silly penalty first, famous loser, and "who in your family?" | shares, comments |
| TT1 (#17), TT2 (#18) | E24 continues: opening rule in TT1, old opening in TT2 | retention at 0:03 and views |

## 2026-12-29 (five days made ahead: videos for 30 Dec to 3 Jan)
The owner is away from the afternoon of 30 Dec and asked for the videos up to 3 January, to schedule the TikToks himself. Series #19 to #28.
**Rivals (yt-stats.yml, 29 Dec; the cow on 25 Dec):** all ten `UNIQUE`. Web search on tiktok.com in English and Portuguese: found none.
| Day | Slot | Story | Page shown | Second source, and care taken |
| --- | --- | --- | --- | --- |
| 30 Dec | YT1, TT1 #19 | A whole jail stolen, with prisoners inside | St. Louis Post-Dispatch, 11 Sept 1895, p. 1 | One report only, no follow-up found; the video says so |
| 30 Dec | YT2, TT2 #20 | Nose contest | Daily Morning Journal and Courier, 14 Apr 1898, p. 4 (from The Lancet) | A second report of July 1898 (Society of Jolly Boys) |
| 31 Dec | YT1, TT1 #21 | Snoring contest won asleep | Portsmouth Daily Times, 12 Feb 1917, p. 4 | Same paper, 1 Feb 1917: the plan needs the two men not to know |
| 31 Dec | YT2, TT2 #22 | The man who ate the evidence | Oakland Tribune, 5 Dec 1908, p. 12 | Bryan Morning Eagle, 6 Dec 1908, p. 1 |
| 1 Jan | YT1, TT1 #23 | The bald men's club | Star-Independent, 30 Oct 1914, p. 2 | Fort Wayne Sentinel, 4 Nov 1914; Weekly Soliphone, 22 Oct 1915 |
| 1 Jan | YT2, TT2 #24 | The jury that drank the evidence | Bisbee Daily Review, 12 Oct 1911, p. 8 | New York Times, 8 Oct 1911 |
| 2 Jan | YT1, TT1 #25 | Wooden-leg race, Nogent-sur-Marne, 1895 | Once a Week, 11 Apr 1895, p. 9 | New Oxford Item, 17 May 1895. The counts of runners with and without a knee disagree, so they are left out |
| 2 Jan | YT2, TT2 #26 | Dummy on the bakery roof, Decatur, 1890 | Decatur Daily Republican, 10 Jan 1890, p. 3 | One joking report. It does not say who yelled, and neither do we |
| 3 Jan | YT1, TT1 #27 | Cow beats racing mare, New Richmond, 1913 | New Oxford Item, May 1913, p. 3 | Pittsburgh Gazette-Times, 4 May 1913. No times are given |
| 3 Jan | YT2, TT2 #28 | Sneezing contest, Lancashire, 1905 | Rawlins Republican, 21 June 1905, p. 2 | North Hastings Review, May 1905. Neither names the town |

**Improvements E42 to E51:** one per video, written in `experiment` of each `script.json`. E24 continues: opening rule in TT1, old opening in TT2.
**Telegram:** the messages now name the day ("Amanhã, 30/12" or "Sábado, 02/01"), and "parar YT1 2/1" holds back a video of a later day.
**Drawings to reuse:** cow and horse in profile with trot and run (`beast`), race track that scrolls, stand, wooden leg (`peg`), river road, granny that sneezes (`gran`), dummy,
bakery, night roof, ladder, bakers' hats. Each is in the `art.js` of its story.
**Lessons:** a `room` wall must be about 2,600 px high or the cover shows a dark band; a slanted scan has to be rotated before it is cut; run `node --check` on every `art.js`.
**Sound (E52):** videos with the Kokoro voices came out 5 to 6 dB quieter than the others (-24.5 against -19 LUFS; both YouTube videos of 27 Dec were like that). `even_loudness` in
`shorts/media.py` now raises them, voice and music together, when a day is stored or sent again. Watch the average % viewed of Kokoro videos before and after.

## 2026-12-31 (weekly long video for Sunday 3 January: `assets/long/why-a-stranger-gave-lincoln-this-knife`)
**Numbers of the earlier long videos (30 Dec):** "He Bet His Own Funeral" 1 view, watched 13 s of 6:16 (3.7 %); Dijon 8 views. Too few views to read anything but the early exit.
**Story:** the jackknife that ugly men passed to uglier men: Harvard 1794, a sailor in Halifax, Kentucky, Indiana, a California fair of 1865, and Lincoln on a train.
**Topics dropped first:** the original pick on newspapers and the quail bet are already told by other videos; the wheelbarrow election bet has a similar Short.
**Rivals (yt-stats.yml, 31 Dec, `--long`):** "ugliest man jackknife" 3 counted videos, all about something else (Minecraft, WrestleMania); "ugliest man contests" 1 video, 624 views
(Zimbabwe today); no video on the knife, the Harvard custom or the Liverpool club in web searches of YouTube and TikTok, English and Portuguese. One title seen once, "Have you got what it
takes to join the Ugly Club?" (149 views), may touch the club chapter: check it again before Sunday.
| Video | Improvement | Measure |
| --- | --- | --- |
| LONG | E53: one object followed through the whole video, with a card "WHO HAS THE KNIFE?" that changes owner; a question asked at 0:35 and answered only at the end; a famous name in the title | average % viewed (was 3.7 %) and views at 7 days |

**Care taken:** Carpenter (1866) says the train story happened, but the same knife and the same jokes were told about others, and the video says so. The Kentucky judge is fiction ("a story
printed in 1840"). The Halifax story was written a century later. The landlord's wife who died of fright has no proof, and the video says so. Lincoln has no beard on the train: the story is set
in his lawyer years.
**Drawings to reuse:** `U` (person with odd nose, chin, ears, wig, wart), jackknife that opens and closes, train carriage with moving windows, `campus`, `study`, `club`, `fair`, `ball`, `wharf`
with ship, running horses, rifle, `holder` (corner card that follows an object).
**Lessons:** hold a knife with the blade up, or it seems to stab the person in front; hand it over closed. `scripts/topic_check.py` now prints the channel and link of each rival.

## 2027-01-01 (checks for the long videos of 3 and 10 January)
**Ugly Knife, second check:** still told by nobody on YouTube. One chapter (the Ugly Face Club, 1 of 6.8 minutes) has a short Polish video about the same club: 1:36, 1,043 views, `3ERrxUpEsEA`.
**Ideas for 10 January** (YouTube with `--long`, plus web search of YouTube and TikTok in English and Portuguese). The verdict counts words, so read the closest titles:
| Idea | Same story on YouTube | Old pages read so far | Take care |
| --- | --- | --- | --- |
| Henpecked Husbands: secret hilltop meetings with sentries, 1906-1927 | none; the matches are jokes, dramas and a Disney episode. Not opened: "Hen-Pecked Husbands" (`HbgQ8ORmlaQ`), maybe an old newsreel | Portsmouth Herald, 14 July 1924; Journal of Education, 3 Dec 1925 (the wives' society); Brainerd Daily Dispatch, 6 Feb 1911; New Castle News, 28 Jan 1927 | Three different clubs (Lancashire, Yorkshire, Oldham). Press jokes ("1,387 years before Christ") are not facts |
| Talking marathon, New York, 1928 | none (0 to 2 videos, all about something else) | Atlanta Constitution, 26 Dec 1928; Washington Post, 10 and 29 Dec 1928; Brainerd Daily Dispatch, 27 Dec 1928; Time, "Gab Fest" | 31 or 36 contestants; ended in a tie, the tie-break is not found yet |
| Shaving matches between barbers, 1858-1901 | none (2 videos, both about something else) | Ballou's, 11 Dec 1858 (70 men in an hour); Atlanta Constitution, 17 Jan 1883 ($1,000); Freeland Tribune, 12 June 1890 (girl of four); Police Gazette, 30 Mar 1895 | Many small cases, no single hero; the times are the barbers' own claims |
Dropped: rocking chair marathons of 1929 (a British Movietone newsreel of one is on YouTube), theatre hats, champion liars, laziest man (too few pages).
