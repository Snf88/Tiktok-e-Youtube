"""Checks for the hand-made style-B folders in assets/flat (offline, no browser)."""
import json

from shorts.config import ROOT
from shorts.pipeline import slug

FLAT = ROOT / "assets" / "flat"
FOLDERS = sorted(p.parent for p in FLAT.glob("*/script.json"))


def test_every_folder_matches_its_title_and_has_all_scenes():
    assert FOLDERS
    for d in FOLDERS:
        sc = json.loads((d / "script.json").read_text(encoding="utf-8"))
        assert slug(sc["title"]) == d.name, d.name  # the pipeline finds the folder by the title's slug
        assert sc.get("topic", "").strip(), d.name
        if sc.get("look") == "toon":
            continue  # drawings are in art.js: tests/test_toon.py
        for i in range(len(sc["scenes"])):
            html = (d / f"scene_{i:02d}.html").read_text(encoding="utf-8")
            assert "function draw(" in html, f"{d.name} scene {i}"
            assert 'id="svgroot"' not in html, f"{d.name} scene {i} reuses the root svg id"


def test_topics_are_unique():
    topics = [json.loads((d / "script.json").read_text(encoding="utf-8"))["topic"] for d in FOLDERS]
    assert len(topics) == len(set(topics))


def test_lib_has_scene_transition():
    lib = (FLAT / "lib.js").read_text(encoding="utf-8")
    assert "function frame(t, T)" in lib
    assert "typeof frame" in (ROOT / "shorts" / "flat.py").read_text(encoding="utf-8")


def test_loop_seam_only_in_last_scene():
    # LOOP_OUT punches out at the end of a scene; anywhere but the last scene it would flash mid-video.
    assert "LOOP_OUT" in (FLAT / "lib.js").read_text(encoding="utf-8")
    for d in FOLDERS:
        sc = json.loads((d / "script.json").read_text(encoding="utf-8"))
        if sc.get("look") == "toon":
            continue
        n = len(sc["scenes"])
        for i in range(n - 1):
            assert "LOOP_OUT" not in (d / f"scene_{i:02d}.html").read_text(encoding="utf-8"), f"{d.name} scene {i}"

