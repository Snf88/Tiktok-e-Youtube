

def test_hook_never_cut_mid_phrase():
    from shorts import script
    assert not script.hook_ok("WHAT HAPPENED TO THE CREW OF")
    assert script.hook_ok("9 HIKERS FLED THEIR TENT. WHY?")
    sc = script.fix_hook({"hook_text": "WHAT HAPPENED TO THE CREW OF", "title": "What happened to the crew of the Ourang Medan"}, {}, offline=True)
    assert sc["hook_text"].endswith("OURANG MEDAN")


def test_fact_check_applies_corrections(monkeypatch):
    from shorts import script
    sc = {"title": "Ghost ship", "hook_text": "OURANG MEDAN CREW VANISHED. WHY?", "description": "d",
          "thumbnail_prompt": "t", "scenes": [{"narration": "The whole crew was found dead."}]}
    monkeypatch.setattr(script.llm, "generate_json", lambda p, c: {
        "ok": False, "problems": ["crew was found dead, not vanished"], "hook_text": "WHO KILLED THE OURANG MEDAN CREW?"})
    out = script.fact_check(sc, {})
    assert out["hook_text"] == "WHO KILLED THE OURANG MEDAN CREW?" and out["title"] == "Ghost ship"


def test_pick_voice_is_stable_per_title():
    from shorts.pipeline import pick_voice
    rot = [{"name": "a"}, {"name": "b"}, {"name": "c"}]
    cfg = {"voice": {"engine": "edge", "name": "x", "rotation": rot}}
    sc = {"title": "Some story"}
    first = pick_voice(cfg, sc)["voice"]["name"]
    assert first in "abc" and pick_voice(cfg, sc)["voice"]["name"] == first
    assert pick_voice({"voice": {"engine": "edge", "name": "x"}}, sc)["voice"]["name"] == "x"
