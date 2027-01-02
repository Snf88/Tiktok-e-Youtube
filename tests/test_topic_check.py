import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import topic_check as tc  # noqa: E402


def test_matches_the_story_and_not_a_namesake():
    cheese = "Andrew Jackson's cheese, 1837: a giant wheel"
    assert tc.matches(cheese, "Why Andrew Jackson Had a 1,400-Pound Cheese")
    assert not tc.matches(cheese, "Andrew Jackson's wildest duel")
    assert tc.matches("Mike the Headless Chicken: a rooster", "This headless chicken lived 18 months")
    assert not tc.matches("The Pig War of 1859: one shot pig", "The Emu War explained")


def test_only_a_story_nobody_tells_is_unique():
    assert tc.verdict(0, 0) == tc.verdict(5, 9_999) == "UNIQUE"
    assert tc.verdict(6, 100) == tc.verdict(1, 10_000) == "TOLD"
    assert tc.verdict(3, 1_000_000) == "USED UP"


class FakeYouTube:
    """search().list(...) and videos().list(...) over a few canned videos."""
    rows = {"a": ("Bees beat pigeons in an 1888 race, rolled in flour", 700), "b": ("Pigeon races a car", 90_000),
            "c": ("Our own video about bees that raced pigeons", 50)}

    def search(self):
        return self

    videos = search

    def list(self, **kw):
        self.kw = kw
        return self

    def execute(self):
        if "q" in self.kw:
            self.queries = [*getattr(self, "queries", []), self.kw["q"]]
            return {"items": [{"id": {"videoId": i}} for i in self.rows]}
        return {"items": [{"id": i, "statistics": {"viewCount": n},
                           "snippet": {"title": t, "channelId": "me" if i == "c" else "x"}} for i, (t, n) in self.rows.items()]}


def test_check_searches_both_halves_and_shows_near_misses():
    yt = FakeYouTube()
    r = tc.check(yt, "The bees that raced pigeons: twelve bees rolled in flour beat twelve pigeons home in 1888", "me")
    assert len(yt.queries) == 2
    assert (r["count"], r["views"]) == (1, 700)          # our own video never counts
    assert r["closest"] == [(90_000, "[0:00] Pigeon races a car (?, youtu.be/b)")]  # shown, so a person can judge it


def test_long_check_adds_a_search_and_lengths_are_readable():
    yt = FakeYouTube()
    tc.check(yt, "The bees that raced pigeons: twelve bees rolled in flour", "me", long=True)
    assert len(yt.queries) == 3
    assert [tc.length(x) for x in ("PT9M14S", "PT45S", "PT1H2M3S", None)] == ["9:14", "0:45", "62:03", "0:00"]
