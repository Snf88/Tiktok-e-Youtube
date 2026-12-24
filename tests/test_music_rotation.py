from pathlib import Path

from shorts.config import load_config
from shorts.pipeline import music_credit, rotate_music

LIB = Path(__file__).resolve().parents[1] / "assets" / "music-lib"


def _file(slot, day):
    cfg = load_config()
    cfg = {**cfg, "video": {**cfg["video"], "music_dir": "assets/music-lib", "music_file": "referencia-simao.mp3"}}
    return rotate_music(cfg, {"slot": slot, "day": day})


def test_tiktok_rotates_daily_and_both_episodes_share_the_track():
    days = [f"2026-12-{d}" for d in range(25, 30)]
    picks = [_file("TT1", d)["video"]["music_file"] for d in days]
    assert len(set(picks)) == 5 and all((LIB / p).is_file() for p in picks)
    assert picks == [_file("TT2", d)["video"]["music_file"] for d in days]


def test_youtube_and_earlier_days_keep_their_music():
    for slot, day in (("YT1", "2026-12-25"), ("TT1", "2026-12-24"), (None, None)):
        assert _file(slot, day)["video"]["music_file"] == "referencia-simao.mp3"


def test_cc_by_track_is_credited():
    assert "Kevin MacLeod" in music_credit(_file("TT1", "2026-12-25"))
    assert music_credit(_file("TT1", "2026-12-26")) == ""
