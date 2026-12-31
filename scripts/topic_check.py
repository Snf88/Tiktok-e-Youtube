"""Is this story ours alone? Counts other channels' YouTube videos about it and adds up their views.

Owner, 24 Dec 2026: from now on every video must be unique, with no similar videos on YouTube or TikTok. Only UNIQUE stories
are made: at most 5 rival videos with under 10,000 views together. (Earlier limit: 1M views. Our 16 Shorts of 16-23 Dec
averaged 1,169 views under 1M rival views, 758 at 1-10M and 614 above; Spearman -0.5, a small sample.)

Write the topic as people would search for it, "<subject>: <what happened>": both halves are searched. The verdict depends on
word matching, so it can miss a rival that uses other words: always read the "closest" titles too. If one tells the same
story, the topic is not unique. TikTok has no free search API: docs/format.md says how that half of the check is done.

    python scripts/topic_check.py queue                # every topic in data/ideas_queue.txt
    python scripts/topic_check.py "Topic: angle" ...   # these topics (several can also be separated by |)
    python scripts/topic_check.py "--long T: a | U: b"  # also videos of 4 to 20 minutes (303 units a topic)
    python scripts/topic_check.py --history            # our past topics next to the views they got

Read-only and free: each topic costs 202 units of the YouTube API's 10,000 a day. A cloud session has no keys, so run
the workflow yt-stats.yml with the input topics=queue (or --history, or "topic | topic") and read its log.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

STOP = {"the", "and", "of", "in", "from", "was", "for", "with", "his", "her", "that", "a", "an", "at", "on", "to",
        "great", "incident", "event", "ss", "december", "january", "february", "march", "april", "may", "june",
        "july", "august", "september", "october", "november"}
MAX_VIDEOS, MAX_VIEWS, USED = 5, 10_000, 1_000_000      # rivals' videos and total views


def subject(topic: str) -> str:
    """'The Pig War of 1859: Britain and ...' -> 'The Pig War of 1859'"""
    return topic.split(":")[0].strip()


def angle(topic: str) -> str:
    """The half after the colon, cut to 12 words (long searches find nothing)."""
    return " ".join(topic.partition(":")[2].split()[:12])


def keywords(text: str) -> list[str]:
    words = re.findall(r"[^\W\d_]+", re.sub(r"['’]s\b", "", text.lower()))
    return [w for w in words if w not in STOP and len(w) > 1]


def matches(topic: str, text: str) -> bool:
    """The subject's last keyword (usually the noun) plus at least half of all its keywords, or half of the whole story's words."""
    keys, text = keywords(subject(topic)), text.lower()
    story = {w for w in keywords(topic) if len(w) > 3}
    if len(story) >= 6 and sum(w in text for w in story) >= len(story) / 2:
        return True
    if not keys:
        return False
    return keys[-1] in text and sum(k in text for k in keys) >= max(min(2, len(keys)), (len(keys) + 1) // 2)


def verdict(count: int, views: int) -> str:
    return "UNIQUE" if count <= MAX_VIDEOS and views < MAX_VIEWS else "TOLD" if views < USED else "USED UP"


def length(iso: str) -> str:
    """'PT9M14S' -> '9:14'"""
    h, m, s = (int(x or 0) for x in re.fullmatch(r"P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "PT0S").groups())
    return f"{h * 60 + m}:{s:02d}"


def check(yt, topic: str, own: str, long: bool = False) -> dict:
    vids, closest = {}, []
    searches = [(subject(topic), {"videoDuration": "short"}), (angle(topic), {})]  # Shorts, then any length
    if long:  # weekly long video: also the videos of 4 to 20 minutes
        searches.append((subject(topic), {"videoDuration": "medium"}))
    for q, only in searches:
        if not q:
            continue
        found = yt.search().list(part="id", q=q, type="video", maxResults=50, **only).execute()["items"]
        ids = [i["id"]["videoId"] for i in found if "videoId" in i["id"]]  # some answers come without an id
        items = yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids)).execute()["items"] if ids else []
        items = [v for v in items if v["snippet"]["channelId"] != own]
        vids.update({v["id"]: v for v in items})
        closest += items[:4]
    row = lambda v: (int(v["statistics"].get("viewCount", 0)), f'[{length(v.get("contentDetails", {}).get("duration"))}] {v["snippet"]["title"][:90]}'
                     f' ({v["snippet"].get("channelTitle", "?")}, youtu.be/{v["id"]})')  # noqa: E731
    hits = {i: row(v) for i, v in vids.items()
            if matches(topic, v["snippet"]["title"] + " " + v["snippet"].get("description", ""))}
    near = {v["id"]: row(v) for v in closest if v["id"] not in hits}
    return {"topic": topic, "count": len(hits), "views": sum(h[0] for h in hits.values()),
            "top": sorted(hits.values(), reverse=True)[:8], "closest": list(near.values())}


def main(args: list[str]) -> int:
    from shorts.youtube import _service
    past, long = {}, any("--long" in a for a in args)
    args = [a.replace("--long", "").strip() for a in args]
    if "--history" in args:
        rows = json.loads((ROOT / "data/history.json").read_text(encoding="utf-8"))
        past = {r["topic"]: r.get("views") for r in rows if r.get("youtube_id") and r.get("topic")}
        topics = list(past)
    else:
        topics = [t.strip() for a in args if a != "queue" for t in a.split("|") if t.strip()] or [
            x.strip() for x in (ROOT / "data/ideas_queue.txt").read_text(encoding="utf-8").splitlines()
            if x.strip() and not x.startswith("#")]
    yt = _service()
    own = yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    for t in topics:
        try:
            r = check(yt, t, own, long)
        except Exception as e:
            print(f"ERROR | {subject(t)} | {str(e)[:160]}")
            continue
        ours = f" | ours: {past[t]} views" if t in past else ""
        print(f"{verdict(r['count'], r['views'])} | {r['count']} videos, {r['views']:,} views{ours} | {subject(t)}")
        for n, title in r["top"]:
            print(f"      {n:,} | {title[:160]}")
        for n, title in r["closest"]:
            print(f"      closest, not counted: {n:,} | {title[:160]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
