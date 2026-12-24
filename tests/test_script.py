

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


def test_tidy_caption_keeps_text_and_few_specific_hashtags():
    from shorts.script import tidy_caption
    cap = "The Emu War of 1932: soldiers lost to birds 🐦\nWho won? 👇 #history #fyp #emuwar #Viral #australia #ww1 #lostledger"
    out = tidy_caption(cap)
    assert out.startswith("The Emu War of 1932")
    assert out.splitlines()[-1] == "#history #emuwar #australia #ww1"
    assert "#fyp" not in out and "#viral" not in out.lower()


def test_youtube_hashtags_specific_first_max_three():
    from shorts.script import youtube_hashtags
    assert youtube_hashtags(["#EmuWar", "#australia", "#1932"], ["#history", "#shorts"]) == ["#emuwar", "#australia", "#history"]


def test_tidy_caption_adds_comment_question_only_when_missing():
    from shorts.script import COMMENT_PROMPT, tidy_caption
    out = tidy_caption("In 1932 Australia fought emus and lost 🐦 #history #emuwar")
    assert COMMENT_PROMPT in out and out.splitlines()[-1] == "#history #emuwar"
    assert COMMENT_PROMPT not in tidy_caption("Would you have kept him? 👇 #history")


def test_tidy_caption_keeps_the_episode_number_in_the_text():
    from shorts.script import tidy_caption
    out = tidy_caption("Histórias Absurdas #9: choveu carne. Você provaria?\n\n#historia #1923corrida")
    assert out.splitlines()[0].startswith("Histórias Absurdas #9: choveu")
    assert out.splitlines()[-1] == "#historia #1923corrida"
