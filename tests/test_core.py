import copy

import pytest

from shorts import history, script, subtitles
from shorts.config import load_config
from shorts.tts import Word, estimate_words


@pytest.fixture
def cfg():
    return load_config()


def test_config_has_sections(cfg):
    for k in ("channel", "video", "voice", "subtitles", "llm", "images", "publish", "history"):
        assert k in cfg


def test_validate_cleans_script(cfg):
    sc = copy.deepcopy(script.SAMPLE_SCRIPT)
    sc["tags"] = ["#History", " mystery "]
    sc["scenes"].append({"narration": "   "})
    out = script.validate(sc, cfg)
    assert out["tags"] == ["History", "mystery"]
    assert all(s["narration"] for s in out["scenes"])


def test_validate_rejects_short(cfg):
    with pytest.raises(ValueError):
        script.validate({"topic": "x", "title": "x", "description": "x", "tags": [], "scenes": [{"narration": "a"}]}, cfg)


def test_prompt_mentions_language_and_avoid(cfg):
    p = script.build_prompt(cfg, None, ["Old topic"])
    assert cfg["channel"]["language"] in p and "Old topic" in p


def test_estimate_words_covers_duration():
    ws = estimate_words("one two three four", 4.0)
    assert len(ws) == 4 and ws[0].start == 0 and abs(ws[-1].end - 4.0) < 1e-6


def test_ass_has_event_per_word(cfg):
    words = [Word(0, 0.4, "Hello"), Word(0.4, 0.8, "{world}."), Word(0.9, 1.2, "Again")]
    ass = subtitles.build_ass(words, cfg)
    assert ass.count(",Cap,,") == 3
    assert "{world}" not in ass  # braces escaped
    assert subtitles.ts(3661.5) == "1:01:01.50"


def test_ideas_queue(cfg, tmp_path, monkeypatch):
    q = tmp_path / "q.txt"
    q.write_text("# comment\n\nFirst idea\nSecond idea\n")
    monkeypatch.setattr(history, "_path", lambda c, k: q)
    assert history.pop_queued_idea(cfg, consume=False) == "First idea"
    assert history.pop_queued_idea(cfg) == "First idea"
    assert history.pop_queued_idea(cfg) == "Second idea"
    assert history.pop_queued_idea(cfg) is None


def test_llm_uses_groq_without_gemini(cfg, monkeypatch):
    from shorts import llm
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("GROQ_API_KEY", "x")
    monkeypatch.setattr(llm, "_groq", lambda p, c: {"ok": True})
    monkeypatch.setattr(llm, "_gemini", lambda p, c: (_ for _ in ()).throw(AssertionError("gemini called")))
    assert llm.generate_json("hi", cfg) == {"ok": True}


def test_prompt_includes_owner_feedback(cfg):
    p = script.build_prompt(cfg, None, [], notes=["2026-12-12: voice too fast"])
    assert "voice too fast" in p and "feedback" in p.lower()


def test_telegram_video_retries_a_dropped_connection(monkeypatch, tmp_path):
    import requests
    from shorts import notify
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "x"); monkeypatch.setenv("TELEGRAM_CHAT_ID", "1")
    monkeypatch.setattr(notify.time, "sleep", lambda s: None)
    calls = []

    class Ok:
        def raise_for_status(self): pass

    def post(*a, **k):
        calls.append(1)
        if len(calls) == 1:
            raise requests.ConnectionError("Connection reset by peer")
        return Ok()
    monkeypatch.setattr(notify.requests, "post", post)
    v = tmp_path / "v.mp4"; v.write_bytes(b"0")
    notify.send_video(str(v), "caption")
    assert len(calls) == 2
