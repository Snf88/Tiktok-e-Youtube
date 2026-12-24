from pathlib import Path

import pytest

from shorts import pipeline, vox
from shorts.config import load_config

ROOT = Path(__file__).resolve().parents[1]


def _voice(slot, day):
    return pipeline.tiktok_voice(load_config(), {"slot": slot, "day": day})


def test_tiktok_takes_turns_daily_and_both_episodes_share_the_voice():
    days = [f"2026-12-{d}" for d in range(25, 30)]
    picks = [_voice("TT1", d) for d in days]
    assert [p["name"] for p in picks[:2]] == ["documentario", "contador"] and len({p["name"] for p in picks}) == 5
    assert picks == [_voice("TT2", d) for d in days]
    assert all(p.get("pokka") or (ROOT / p["ref"]).is_file() for p in picks)


def test_youtube_and_earlier_days_keep_their_voice():
    assert not any(_voice(s, d) for s, d in (("YT1", "2026-12-25"), ("TT1", "2026-12-24"), (None, None)))


@pytest.mark.parametrize("text,said", [
    ("4 de junho de 1923.", "quatro de junho de mil novecentos e vinte e três."),
    ("Em 1900, 21 pessoas", "Em mil e novecentos, vinte e uma pessoas"),
    ("200 libras 115 pessoas", "200 libras cento e quinze pessoas".replace("200", "duzentas")),
    ("1.500 dias, 2,3 milhões", "mil e quinhentos dias, dois vírgula três milhões"),
    ("260 cadetes 98% de 20.000", "duzentos e sessenta cadetes noventa e oito por cento de vinte mil"),
])
def test_numbers_are_written_out_for_the_voice(text, said):
    assert " ".join(vox.spoken(text)) == said


def test_captions_keep_the_script_words_and_grow_in_time():
    text = "Em 1923, Frank Hayes venceu!"
    share, words = vox.align(text, [(" Em", .1, .3), (" 1923,", .3, 2.0), (" Frank", 2.0, 2.3), (" Reis", 2.3, 2.8), (" venceu!", 2.8, 3.4)], 3.5)
    assert [w[2] for w in words] == text.split()
    assert words[1][:2] == pytest.approx((.3, 2.0)) and words[3][:2] == pytest.approx((2.3, 2.8)) and .8 < share < 1
    assert all(x[0] <= x[1] <= y[0] + 1e-6 for x, y in zip(words, words[1:]))


def test_a_failed_tiktok_voice_uses_the_usual_voice_for_every_scene(monkeypatch, tmp_path):
    monkeypatch.delenv("VOX_PYTHON", raising=False)
    monkeypatch.setattr(pipeline.tts, "synthesize", lambda t, cfg, a: (1.0, []))
    sc = {"title": "x", "slot": "TT1", "day": "2026-12-25", "scenes": [{"narration": "a"}, {"narration": "b"}]}
    assert pipeline.record_voices(load_config(), sc, [tmp_path / "0", tmp_path / "1"]) == [(1.0, []), (1.0, [])]


def test_the_tiktok_voice_is_used_when_it_works(monkeypatch, tmp_path):
    monkeypatch.setattr(vox, "speak", lambda texts, voice, outs: [[(0.0, .5, t)] for t in texts])
    monkeypatch.setattr(pipeline, "duration", lambda a: 1.0)
    sc = {"title": "x", "slot": "TT2", "day": "2026-12-25", "scenes": [{"narration": "a"}]}
    assert pipeline.record_voices(load_config(), sc, [tmp_path / "0"]) == [(1.0, [pipeline.Word(0.0, .5, "a")])]


def test_every_voice_names_exactly_one_engine():
    assert all(bool(v.get("pokka")) != bool(v.get("ref")) for v in load_config()["voice"]["tiktok_rotation"])
