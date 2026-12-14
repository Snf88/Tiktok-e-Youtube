from shorts.pipeline import per_day


def test_per_day_override():
    cfg = {"publish": {"per_day": 2, "per_day_on": {"2026-12-15": 1}}}
    assert per_day(cfg, "2026-12-15") == 1
    assert per_day(cfg, "2026-12-16") == 2
    assert per_day({"publish": {}}, "2026-12-16") == 1
