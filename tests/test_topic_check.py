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


def test_verdict_levels():
    assert [tc.verdict(n) for n in (0, tc.OPEN, tc.MAX)] == ["OPEN", "CROWDED", "USED UP"]
