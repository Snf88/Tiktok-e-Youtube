

def test_hook_never_cut_mid_phrase():
    from shorts import script
    assert not script.hook_ok("WHAT HAPPENED TO THE CREW OF")
    assert script.hook_ok("9 HIKERS FLED THEIR TENT. WHY?")
    sc = script.fix_hook({"hook_text": "WHAT HAPPENED TO THE CREW OF", "title": "What happened to the crew of the Ourang Medan"}, {}, offline=True)
    assert sc["hook_text"].endswith("OURANG MEDAN")
