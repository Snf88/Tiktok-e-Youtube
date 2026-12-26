"""The toon look: every scene has its drawing, both languages share it, and the look's settings reach the video."""
import json
import re

import pytest

from shorts import flat, subtitles
from shorts.config import ROOT, load_config
from shorts.pipeline import merge
from shorts.tts import Word

FOLDERS = [p.parent for d in ("flat", "flat-ptbr") for p in sorted((ROOT / "assets" / d).glob("*/script.json"))
           if json.loads(p.read_text(encoding="utf-8")).get("look") == "toon"]


def load(folder):
    return json.loads((folder / "script.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("folder", FOLDERS, ids=lambda d: d.name)
def test_every_scene_has_its_drawing(folder):
    sc = load(folder)
    scenes, cover = flat.toon_scenes(sc, folder, merge(load_config(), sc.get("config_overrides") or {}))
    drawn = set(re.findall(r"^SC\.(\w+)=", (scenes[0].folder / "art.js").read_text(encoding="utf-8"), re.M))
    assert {s.art for s in scenes} | {cover.art} <= drawn
    # the real page, or a real photograph from it, is shown as proof (docs/format.md)
    assert (scenes[0].folder / "clip.png").exists() or any((s.folder / "img" / n).exists() for s in scenes for n in s.images)
    assert cover.series == ""
    if sc["slot"].startswith("TT"):
        assert scenes[0].series == f"HISTÓRIAS ABSURDAS #{sc['order']}" and scenes[0].locale == "pt-BR"
        assert f"#{sc['order']}:" in sc["tiktok_caption"]
    page = flat._page(scenes[0], 1080, 1920, [["Hi", 0, 1]])
    assert f'const ART="{scenes[0].art}"' in page and 'const WORDS=[["Hi", 0, 1]]' in page


def test_missing_drawings_stop_the_video(tmp_path):
    # An empty background must never be published.
    with pytest.raises(FileNotFoundError):
        flat.toon_scenes({"look": "toon", "scenes": []}, tmp_path, load_config())
    assert flat.toon_scenes({"scenes": []}, tmp_path, load_config()) is None


def test_look_changes_the_layout_and_captions():
    cfg = load_config()
    toon = merge(cfg, cfg["looks"]["toon"])
    assert toon["video"]["image_height"] == toon["video"]["height"] and toon["video"]["top_band"] == 0
    words = [Word(i, i + .5, w) for i, w in enumerate("New Zealand newspaper says".split())]
    ass = subtitles.build_ass(words, toon, "A TITLE")
    assert "A TITLE" not in ass and "Abril Fatface" in ass and "NEW" not in ass
    assert all(len(" ".join(w.text for w in c)) <= 19 for c in subtitles.chunk_words(words, 3, 19))
    assert "A TITLE" in subtitles.build_ass(words, cfg, "A TITLE")  # the usual look is unchanged
