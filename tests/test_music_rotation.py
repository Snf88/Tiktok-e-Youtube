from pathlib import Path

from shorts.config import load_config
from shorts.pipeline import music_credit, rotate_music

LIB = Path(__file__).resolve().parents[1] / "assets" / "music-lib"


def _file(slot, day):
    cfg = load_config()
    cfg = {**cfg, "video": {**cfg["video"], "music_dir": "assets/music-lib", "music_file": "referencia-simao.mp3"}}
    return rotate_music(cfg, {"slot": slot, "day": day})


def test_favourites_come_up_more_often_and_the_others_still_appear():
    picks = [_file("TT1", f"2027-01-{d:02d}")["video"]["music_file"] for d in range(1, 10)]
    count = {p: picks.count(p) for p in picks}
    assert count == {"electro-swing.mp3": 3, "referencia-simao.mp3": 3, "kick-shock.mp3": 1, "nonstop.mp3": 1,
                     "shine-blitz.mp3": 1}
    assert all((LIB / p).is_file() for p in picks)
    assert picks == [_file("TT2", f"2027-01-{d:02d}")["video"]["music_file"] for d in range(1, 10)]


def test_youtube_never_repeats_a_track_in_two_videos_in_a_row():
    days = [f"2027-01-{d:02d}" for d in range(1, 21)]
    one, two = ([_file(s, d)["video"]["music_file"] for d in days] for s in ("YT1", "YT2"))
    assert all(a != b for a, b in zip(one, two))
    assert all(b != a for a, b in zip(two, one[1:]))   # from YT2 to the next day's YT1


def test_days_already_rendered_keep_their_track():
    assert [_file(s, d)["video"]["music_file"] for s, d in (
        ("TT1", "2026-12-25"), ("YT1", "2026-12-26"), ("YT2", "2026-12-26"))] == [
        "kick-shock.mp3", "electro-swing.mp3", "shine-blitz.mp3"]


def test_earlier_days_and_other_videos_keep_their_music():
    for slot, day in (("YT1", "2026-12-25"), ("YT2", "2026-12-25"), ("TT1", "2026-12-24"), (None, None)):
        assert _file(slot, day)["video"]["music_file"] == "referencia-simao.mp3"


def test_cc_by_track_is_credited():
    assert "Kevin MacLeod" in music_credit(_file("TT1", "2026-12-25"))
    assert music_credit(_file("TT1", "2026-12-26")) == ""
    assert "Kevin MacLeod" in music_credit(_file("YT2", "2026-12-29"))


def test_music_keeps_its_distance_to_the_voice():
    from shorts.render import music_bus
    cfg = _file("TT1", "2026-12-25")
    assert cfg["video"]["music_volume"] == load_config()["video"]["music_rotation_volume"]
    assert cfg["video"]["music_duck"]   # at this volume the music must always dip under the voice
    loud, label = music_bus("[2:a]", "[sc]", -16.5, cfg)
    assert label == "[m]" and "volume=3.50dB" in loud and "[sc]volume=-3.50dB[key]" in loud
    assert "volume=0.00dB" in music_bus("[2:a]", "[sc]", -70.0, cfg)[0]   # silent test voice
