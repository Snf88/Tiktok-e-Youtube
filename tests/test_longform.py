import json

from shorts import longform
from shorts.config import ROOT
from shorts.tts import Word, _attach_punctuation


def test_joined_words_are_split_again():
    words = [Word(0, .2, "It"), Word(.2, 1.2, "in 1892"), Word(1.2, 2, "ended")]
    out = _attach_punctuation(words, "It, in 1892, ended.")
    assert [w.text for w in out] == ["It,", "in", "1892,", "ended."]
    assert out[1].start == .2 and abs(out[2].end - 1.2) < 1e-9


def test_words_that_do_not_match_stay_as_they_are():
    words = [Word(0, 1, "two"), Word(1, 2, "miles")]
    assert _attach_punctuation(words, "2 long miles") == words


def test_chapters_start_at_zero_and_need_three():
    scenes = [{"chapter": "A"}, {}, {"chapter": "B"}, {"chapter": "C"}]
    assert longform.chapters(scenes, [30, 31.5, 20, 9]) == "0:00 A\n1:01 B\n1:21 C"
    assert longform.chapters(scenes[:2], [30, 31.5]) == ""


def test_every_long_folder_is_complete():
    for f in (ROOT / "assets" / "long").glob("*/script.json"):
        sc, cfg = longform.load(f.parent)
        art = (f.parent / "art.js").read_text(encoding="utf-8")
        assert (cfg["video"]["width"], cfg["video"]["height"]) == (1920, 1080)
        assert len(sc["title"]) <= 100 and json.dumps(sc)
        for s in [*sc["scenes"], {"art": "thumb", "img": sc.get("thumb_img")}]:
            assert f"SC.{s['art']}=" in art, s["art"]
            assert all((f.parent / "img" / n).exists() for n in s.get("img") or [])


def test_due_respects_the_hold(tmp_path):
    f = tmp_path / "a" / "script.json"
    f.parent.mkdir()
    f.write_text(json.dumps({"day": "2027-01-03", "hold": True}))
    assert longform.due("2027-01-03", tmp_path) is None
    f.write_text(json.dumps({"day": "2027-01-03"}))
    assert longform.due("2027-01-03", tmp_path) == f.parent
    assert longform.due("2027-01-10", tmp_path) is None


def test_owner_can_hold_the_long_video(monkeypatch):
    from shorts import feedback
    notes = [{"date": "2027-01-01", "text": "Parar longo, falta uma coisa"}]
    monkeypatch.setattr(feedback, "load", lambda *a: {"notes": notes})
    assert longform.held("2027-01-03")
    assert not longform.held("2027-01-10")
    notes[0]["text"] = "o longo está bom"
    assert not longform.held("2027-01-03")
