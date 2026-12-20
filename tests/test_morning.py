"""Owner, 20 Dec 2026: the day's videos reach Telegram by 08:00 Lisbon, YouTube scheduled for the afternoon slots."""
from datetime import datetime, timezone

from shorts.pipeline import lisbon, slot_time

CFG = {"publish": {"morning": True, "youtube": {"slots": ["16:17", "19:47"]}}}
MORNING = datetime(2026, 12, 21, 6, 10, tzinfo=timezone.utc)


def test_each_video_gets_its_slot():
    assert slot_time(CFG, 0, MORNING) == "2026-12-21T16:17:00Z"
    assert slot_time(CFG, 1, MORNING) == "2026-12-21T19:47:00Z"
    assert slot_time(CFG, 2, MORNING) is None  # no third slot: publish at once


def test_past_slot_or_feature_off_publishes_now():
    late = datetime(2026, 12, 21, 17, 0, tzinfo=timezone.utc)
    assert slot_time(CFG, 0, late) is None
    assert slot_time({"publish": {"youtube": {"slots": ["16:17"]}}}, 0, MORNING) is None


def test_lisbon_time_follows_summer_time():
    assert lisbon("2026-12-21T16:17:00Z") == "16:17"
    assert lisbon("2027-07-01T16:17:00Z") == "17:17"
