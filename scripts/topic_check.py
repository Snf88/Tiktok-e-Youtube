"""How used up is a topic on YouTube? Adds up the views of the short videos (under 4 min) other channels have about it.

The number of videos says nothing: almost every topic fills the 50 results. The rivals' total views do (24 Dec 2026, our
16 Shorts of 16-23 Dec: under 1M rival views we averaged 1,169, 1-10M 758, over 10M 614; Spearman -0.5, a small sample).

    python scripts/topic_check.py queue                # every topic in data/ideas_queue.txt
    python scripts/topic_check.py "Topic: angle" ...   # these topics (several can also be separated by |)
    python scripts/topic_check.py --history            # our past topics next to the views they got

Read-only and free: each topic costs 101 units of the YouTube API's 10,000 a day. A cloud session has no keys, so run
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
OPEN, MAX = 1_000_000, 10_000_000      # rivals' total views


def subject(topic: str) -> str:
    """'The Pig War of 1859: Britain and ...' -> 'The Pig War of 1859'"""
    return topic.split(":")[0].strip()


def keywords(topic: str) -> list[str]:
    words = re.findall(r"[^\W\d_]+", re.sub(r"['’]s\b", "", subject(topic).lower()))
    return [w for w in words if w not in STOP and len(w) > 1]


def matches(topic: str, text: str) -> bool:
    """The subject's last keyword (usually the noun) plus at least half of all its keywords."""
    keys, text = keywords(topic), text.lower()
    if not keys:
        return False
    return keys[-1] in text and sum(k in text for k in keys) >= max(min(2, len(keys)), (len(keys) + 1) // 2)


def verdict(views: int) -> str:
    return "OPEN" if views < OPEN else "CROWDED" if views < MAX else "USED UP"


def check(yt, topic: str, own: str) -> dict:
    found = yt.search().list(part="id", q=subject(topic), type="video", videoDuration="short",
                             maxResults=50).execute()["items"]
    ids = [i["id"]["videoId"] for i in found]
    vids = yt.videos().list(part="snippet,statistics", id=",".join(ids)).execute()["items"] if ids else []
    hits = [(int(v["statistics"].get("viewCount", 0)), v["snippet"]["title"]) for v in vids
            if v["snippet"]["channelId"] != own
            and matches(topic, v["snippet"]["title"] + " " + v["snippet"].get("description", ""))]
    hits.sort(reverse=True)
    return {"topic": topic, "count": len(hits), "views": sum(h[0] for h in hits), "top": hits[:3]}


def main(args: list[str]) -> int:
    from shorts.youtube import _service
    past = {}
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
            r = check(yt, t, own)
        except Exception as e:
            print(f"ERROR | {subject(t)} | {str(e)[:160]}")
            continue
        ours = f" | ours: {past[t]} views" if t in past else ""
        print(f"{verdict(r['views'])} | {r['count']} videos, {r['views']:,} views{ours} | {subject(t)}")
        for n, title in r["top"]:
            print(f"      {n:,} | {title[:90]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
