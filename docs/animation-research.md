# Animation research log

Goal (owner, 12 Dec 2026): move from still images to real animation, at zero cost. A scheduled task adds an
entry every day; the weekly report lists the resulting `animation:` commits.

## 2026-12-12
- AI image-to-video is not free for us: Cloudflare's video model (Grok Imagine Video) bills per second
  ($0.08/s at 480p), other Wan 2.2 APIs are paid. Verdict: reject for now.
- Adopted: 2.5D parallax on CPU (`shorts/animate.py`). The subject is cut out with rembg's small U2-Net
  (free, downloaded from GitHub releases), the background is filled by OpenCV inpainting, both layers move at
  different speeds with sub-pixel warps, plus a subtle "breathing" of the subject, dust motes, light flicker and a
  vignette. About 2 s of CPU per second of video. Falls back to the plain zoom on any error.
- Known artefact: thin details (ropes, masts) can leave a faint ghost in the background. Test later: a better
  matting model (isnet-general-use) or depth-based layers.
- Next to test: eye blinks / small character motion on the subject layer; weather overlays (rain, fog) chosen by
  scene keywords.

## 2026-12-13
- Shipped: scene transitions for style B. `lib.js` now has `frame(t, T)`, which runs the scene's `draw` and adds a
  0.35 s punch-in (scale 1.08 to 1 with a short brightness flash) at the start of every scene, the cut style most
  used in Shorts. `flat.py` calls `frame` when it exists, so old scenes still work; a scene can opt out with
  `const NO_INTRO = true`. Cost: none (same Chromium frames).
- New shared pieces in `lib.js`: `cometSvg`/`comet` (flickering tail), `shipSvg`/`ship` (bobbing Norman longship
  with striped sail), `linen` (tapestry strip with stitched borders, for "inside the artefact" pans).
- New test file `tests/test_flat.py` guards every ready folder: title slug equals the folder name, every scene has
  `draw`, no scene reuses the root svg id, topics are unique.
- Next: cross-fade or wipe between scenes needs both clips at once (ffmpeg `xfade`), which would shift the voice
  timing; test it on one video before adopting. Also a seated pose and a "fall" helper for people.

## 2026-12-14
- Shipped: bending knees. `person()` legs are now two-segment paths and `pose(..., {crouch: 0..1})` bends the knees
  forward while the feet stay on the same ground line (y + 50*scale). Used for hiding soldiers in the Onoda video.
  Old scenes are unchanged (crouch defaults to 0; checked on the Emu War contact sheet).
- New shared pieces in `lib.js`: `palmSvg`/`sway` (palm with moving fronds), `jungle()`/`jungleSway()` (layered
  jungle backdrop, day or night), `leafSvg` (foreground leaves), `paperSvg`/`papers` (leaflets that tumble down and
  settle on the ground), `postSvg`/`carve` (a word carved letter by letter on a post), `rifleSvg`, `cottageSvg`.
- New tool `scripts/preview_flat.py <folder>`: contact sheet of every scene at 4 moments plus the thumbnail, in
  about 4 s without a voice. Found two bugs before any render: a label id that clashed with a ship id, and an
  invalid SVG `scaleY()` transform.
- Next: a "sit" pose and head-turn toward another character; then test an ffmpeg `xfade` between scenes on one
  video.
