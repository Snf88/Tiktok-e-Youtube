"""The weekly report leads with solutions to approve, not only numbers (owner, 20 Dec 2026)."""
from shorts import report


def _facts(**kw):
    f = {"videos": [{"title": "Glass king", "views": 1800, "likes": 12, "comments": 0, "pct_viewed": 68.0},
                    {"title": "Emus", "views": 390, "likes": 3, "comments": 0, "pct_viewed": 45.0}],
         "views_week": 8500, "subs_week": 4, "subs_total": 5, "tiktok": [{"views": 285}], "failed_runs": 0,
         "music_tracks": 0, "ready_style_b": 0, "per_day": 2, "video_seconds": []}
    f.update(kw)
    return f


def test_rules_turn_numbers_into_actions():
    sols = report._rules(_facts())
    text = " ".join(s["solution"] for s in sols)
    assert "música" in text and "vídeo longo" in text and "estilo B" in text
    assert all(s["why"] and s["measure"] for s in sols)
    assert len(sols) <= 5


def test_no_solution_when_the_numbers_are_fine():
    sols = report._rules(_facts(music_tracks=3, ready_style_b=9, views_week=500, tiktok=[{"views": 5000}],
                                videos=[{"title": "x", "views": 1, "pct_viewed": 70.0}]))
    assert sols == []


def test_solutions_fall_back_to_rules_offline(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert report._solutions({}, _facts()) == report._rules(_facts())
