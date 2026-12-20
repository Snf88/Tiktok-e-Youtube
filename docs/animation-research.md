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

## 2026-12-15
- Shipped: a loop seam. A last scene with `const LOOP_OUT = true` scales up and brightens over its final 0.35 s,
  the mirror of the opening punch-in, and the scene's camera returns to the hook's framing, so the replay looks like
  one continuous move (YouTube counts each replay as a view). Old scenes are unchanged.
- `barqueSvg(id, sail, masts)`: `masts = 2` draws a brigantine (Mary Celeste); default 3 keeps the Franklin ships.
- New shared pieces: `barrelSvg`, `rowboatSvg`, `slateSvg` + `writeLines` (chalk or ink lines that write themselves,
  also used for the manuscript), `codexSvg` (open manuscript: strange plant + rows of unknown letters),
  `conifer`/`taiga` + `blast` (a forest that falls flat away from a centre point, trees under the blast stay up),
  `flashSvg`/`flash` (full-picture flash).
- Three new videos use them: Mary Celeste, Voynich, Tunguska (contact sheets checked: feet on the ground or deck,
  labels clear of the art, camera never shows the page edge).
- Next: `xfade` test between two scenes on one video; a seated pose; a "throw" helper (the Tunguska porch flight is
  hand-written and could be shared).

## 2026-12-20
- Shipped: props that move with the body. `person(id, {hold, back, front})`: `hold` is drawn in the front hand and
  turns with the arm (a sword raised with `shock`, a bow held level with `point: .75`), `back` sits behind the body
  (a longbow across the back), `front` sits over the body under the arm (bagpipes). New hats `helmet` and `beret`.
  Old scenes are unchanged (all three default to empty).
- First animal with a full rig after the pig and emu: `cat()`/`poseCat()` (walk cycle, tail up/down and sway, head
  turn, blink, optional spy wire and ear microphone).
- New shared pieces: `swordSvg`, `bowBackSvg`, `bowHoldSvg`, `pipesSvg`, `arrowSvg`/`arrow` (arrow on an arc that
  turns with its flight, optional scale), `targetSvg`, `landingSvg`/`ramp` (landing craft with a dropping ramp),
  `bricks` (1919 brick block), `tankSvg` (riveted tank with cracks drawn by `writeLines(.., '.ck')`),
  `syrupSvg`/`syrup` (a curling wave with a hollow, highlight and drips), `carSvg`, `benchSvg`, `roundTree`,
  `stamp` (rubber-stamp text), `ridge` (snowy peaks), `tentSvg` (knife cuts drawn in with `'.cut'`),
  `fireSvg`/`fire`, `prints`/`stepPrints` (footprints that appear in order).
- Four new videos use them (Molasses Flood, Acoustic Kitty, Mad Jack Churchill, Dyatlov Pass); contact sheets
  checked. Bug caught on the sheet: `Array.from({length: n}, i => ...)` passes the value, not the index, as the
  first argument, so every hiker got the id "hundefined"; use `(_, i) =>`.
- Next: a seated pose (the two men on the park bench use `crouch`), and the `xfade` test between scenes.
