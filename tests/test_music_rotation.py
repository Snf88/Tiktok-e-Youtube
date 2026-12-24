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


def test_youtube_rotates_too_with_a_different_track_in_each_video():
    days = [f"2026-12-{d}" for d in range(26, 31)]
    one, two = ([_file(s, d)["video"]["music_file"] for d in days] for s in ("YT1", "YT2"))
    assert len(set(one)) == len(set(two)) == 5 and all(a != b for a, b in zip(one, two))
    assert all(b != a for a, b in zip(two, one[1:]))   # no repeat from YT2 to the next day's YT1


def test_earlier_days_and_other_videos_keep_their_music():
    for slot, day in (("YT1", "2026-12-25"), ("YT2", "2026-12-25"), ("TT1", "2026-12-24"), (None, None)):
        assert _file(slot, day)["video"]["music_file"] == "referencia-simao.mp3"


def test_cc_by_track_is_credited():
    assert "Kevin MacLeod" in music_credit(_file("TT1", "2026-12-25"))
    assert music_credit(_file("TT1", "2026-12-26")) == ""
    assert "Kevin MacLeod" in music_credit(_file("YT1", "2026-12-27"))


def test_music_keeps_its_distance_to_the_voice():
    from shorts.render import music_bus
    cfg = _file("TT1", "2026-12-25")
    assert cfg["video"]["music_volume"] == load_config()["video"]["music_rotation_volume"]
    assert cfg["video"]["music_duck"]   # at this volume the music must always dip under the voice
    loud, label = music_bus("[2:a]", "[sc]", -16.5, cfg)
    assert label == "[m]" and "volume=3.50dB" in loud and "[sc]volume=-3.50dB[key]" in loud
    assert "volume=0.00dB" in music_bus("[2:a]", "[sc]", -70.0, cfg)[0]   # silent test voice
