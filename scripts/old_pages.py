"""Find true stories nobody tells any more: full-text search of digitised pages on archive.org (free, no key).

python scripts/old_pages.py '"a novel race"' '"cat race" village'      search headlines, 1840-1929
python scripts/old_pages.py --read <item id> "<words on the page>"     print the article around those words

Put phrases in double quotes. The search server often fails for a moment, so each search is tried a few times.
"""
from __future__ import annotations

import html
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

SEARCH = "https://archive.org/services/search/beta/page_production/"
YEARS = '{"year":{"1840":"gte","1929":"lte"}}'


def tidy(text: str) -> str:
    """Join words cut at the end of a line, drop search marks and spare spaces."""
    text = re.sub(r"-\s*\n\s*", "", html.unescape(text).replace("{{{", "").replace("}}}", ""))
    return re.sub(r"\s+", " ", text).strip()


def search(query: str, tries: int = 6, wait: float = 4.0) -> list[dict] | None:
    for i in range(tries):   # a changed hits_per_page skips the cached error
        try:
            r = requests.get(SEARCH, timeout=60, params={"service_backend": "fts", "user_query": query,
                                                         "hits_per_page": 12 + i, "filter_map": YEARS})
            hits = r.json()["response"]["body"]["hits"]["hits"]
            if hits is not None:
                return hits
        except (requests.RequestException, ValueError, KeyError, TypeError):
            pass
        time.sleep(wait)
    return None


def read(item: str, words: str, before: int = 300, after: int = 2500) -> str | None:
    files = requests.get(f"https://archive.org/metadata/{item}/files", timeout=60).json()["result"]
    pattern = r"\s+".join(re.escape(w) for w in words.split())
    for name in (f["name"] for f in files if f["name"].endswith("_djvu.txt")):
        text = tidy(requests.get(f"https://archive.org/stream/{item}/{name}", timeout=120).text)
        m = re.search(pattern, text, re.I)
        if m:
            return f"[{name}] {text[max(0, m.start() - before):m.start() + after]}"
    return None


def main(args: list[str]) -> int:
    if args[:1] == ["--read"] and len(args) == 3:
        print(read(args[1], args[2]) or "not found")
        return 0
    with ThreadPoolExecutor(4) as pool:   # several searches at once: each one can take up to a minute
        results = list(pool.map(search, args))
    for q, hits in zip(args, results):
        print(f"== {q}" + (" (search failed, try again)" if hits is None else ""))
        for h in hits or []:
            found = " || ".join(tidy(t)[:260] for t in (h.get("highlight", {}).get("text") or [])[:2])
            print(f"- {h['fields'].get('identifier')} | {found}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
