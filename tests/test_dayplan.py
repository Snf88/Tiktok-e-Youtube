"""Videos made several days ahead: how the day is named in Telegram, and which one 'parar YT1' stops."""
from shorts import dayplan


def _notes(monkeypatch, *notes):
    monkeypatch.setattr(dayplan.feedback, "load", lambda: {"notes": [{"date": d, "text": t} for d, t in notes]})


def test_stop_without_date_means_the_next_one(monkeypatch):
    _notes(monkeypatch, ("2026-12-30", "Parar YT1"))
    assert dayplan.stopped("YT1", "2026-12-31") and dayplan.stopped("YT1", "2026-12-30")
    assert not dayplan.stopped("YT1", "2027-01-02") and not dayplan.stopped("YT2", "2026-12-31")


def test_stop_with_date_means_that_day_only(monkeypatch):
    _notes(monkeypatch, ("2026-12-29", "parar yt2 2/1"), ("2026-12-30", "parar YT1 do dia 03/01"))
    assert dayplan.stopped("YT2", "2027-01-02") and dayplan.stopped("YT1", "2027-01-03")
    assert not dayplan.stopped("YT2", "2026-12-30") and not dayplan.stopped("YT1", "2026-12-31")


def test_header_names_the_day(monkeypatch):
    sent = []
    monkeypatch.setattr(dayplan.notify, "send_text", sent.append)
    monkeypatch.setattr(dayplan.notify, "send_photo", lambda *a, **k: None)
    monkeypatch.setattr(dayplan.notify, "send_video", lambda *a, **k: None)
    cfg = {"publish": {"youtube": {"slots": ["16:17", "19:47"]}}}
    dayplan.announce({"day": "2030-01-02", "slot_label": "YT1", "title": "X", "thumbnail": "t", "video": "v"}, cfg)
    assert sent[0].startswith("📅 Quarta, 02/01") and sent[0].endswith("parar YT1 2/1")


def test_a_portuguese_caption_gets_no_english_question(monkeypatch):
    from shorts.script import COMMENT_PROMPT, tidy_caption
    sent = []
    for f in ("send_text", "send_photo", "send_video"):
        monkeypatch.setattr(dayplan.notify, f, lambda *a, **k: sent.append(a[0]))
    assert COMMENT_PROMPT not in tidy_caption("Marca quem ronca! \U0001f447 #ronco")
    dayplan.announce({"day": "2026-12-31", "slot_label": "TT1", "title": "T", "language": "pt-BR", "video": "v", "thumbnail": "t",
                      "tiktok_caption": f"Marca quem ronca!\n{COMMENT_PROMPT}\n\n#ronco"}, {})
    assert sent[-1] == "Marca quem ronca!\n\n#ronco"
