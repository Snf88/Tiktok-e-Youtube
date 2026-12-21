"""Builds assets/long/<slug>/scenes.json from script.md (one paragraph = one scene) plus a prompt list.

Usage: python scripts/long_scenes.py assets/long/santa-burned-dijon-1951"""
import json
import sys
from pathlib import Path

folder = Path(sys.argv[1])
text = (folder / "script.md").read_text().split("## Sources")[0]
blocks = [b.strip() for b in text.split("\n\n") if b.strip()]
scenes, started = [], False
for b in blocks:
    if b.startswith("## 1."):
        started = True
    if not started or b.startswith(("#", "---")):
        continue
    if b.startswith("["):
        if scenes:
            scenes[-1]["note"] = b.strip("[] ")
        continue
    scenes.append({"narration": " ".join(b.split())})
spec = json.loads((folder / "prompts.json").read_text())
cast = spec["cast"]
prompts, graphics = spec["prompts"], spec.get("graphics", {})
if len(prompts) != len(scenes):
    sys.exit(f"{len(scenes)} scenes but {len(prompts)} prompts")
for i, (s, p) in enumerate(zip(scenes, prompts)):
    for k, v in cast.items():
        p = p.replace(k, v)
    s["image_prompt"] = p
    if str(i) in graphics:
        s["graphic"] = graphics[str(i)]
(folder / "scenes.json").write_text(json.dumps({"title": spec["title"], "scenes": scenes}, indent=1, ensure_ascii=False))
print(len(scenes), "scenes,", sum(len(s["narration"].split()) for s in scenes), "words")
