"""Makes a few image-to-video samples with free ZeroGPU Spaces from the long video's images, and keeps them in
the motion-samples release. Anonymous ZeroGPU quota is small, so each space gets a few short clips."""
import os
import shutil
import subprocess
from pathlib import Path

from gradio_client import Client, handle_file

TAG = "long-santa-burned-dijon-1951"
SHOTS = [
    (0, "the children shuffle and look around, breath steam in the cold air, slow camera push in"),
    (2, "the girl gasps, firelight flickers on her face, sparks float upward"),
    (33, "the straw figure burns, flames flicker and smoke rises, children watch"),
    (54, "Father Christmas waves to the crowd from the rooftop, snow falls, lights twinkle"),
]
out = Path("samples")
out.mkdir(exist_ok=True)
subprocess.run(["gh", "release", "download", TAG, "--pattern", "img_*.jpg", "--dir", "imgs", "--clobber"], check=True)


def keep(src, name):
    p = src if isinstance(src, str) else (src.get("video") if isinstance(src, dict) else src[0])
    if isinstance(p, dict):
        p = p.get("video") or p.get("path")
    shutil.copy(p, out / name)
    print("  saved", name, os.path.getsize(out / name))


for space, call in [
    ("zerogpu-aoti/wan2-2-fp8da-aoti-faster",
     lambda c, img, pr: c.predict(input_image=handle_file(img), prompt=pr, steps=6, duration_seconds=3.5,
                                  randomize_seed=True, api_name="/generate_video")),
    ("Lightricks/ltx-video-distilled",
     lambda c, img, pr: c.predict(prompt=pr, input_image_filepath=handle_file(img), height_ui=512, width_ui=896,
                                  mode="image-to-video", duration_ui=3, api_name="/image_to_video")),
]:
    tag = space.split("/")[1][:10]
    try:
        c = Client(space, verbose=False)
    except Exception as e:
        print(space, "ERR", str(e)[:200])
        continue
    for i, pr in SHOTS:
        try:
            r = c.predict  # noqa
            res = call(c, f"imgs/img_{i:02d}.jpg", "3D animated film, " + pr)
            print(space, i, str(res)[:200])
            keep(res[0] if isinstance(res, (list, tuple)) else res, f"{tag}-{i:02d}.mp4")
        except Exception as e:
            print(space, i, "ERR", str(e)[:300])

files = [str(p) for p in out.glob("*.mp4")]
if files:
    if subprocess.run(["gh", "release", "view", "motion-samples"]).returncode != 0:
        subprocess.run(["gh", "release", "create", "motion-samples", "--prerelease", "--title", "Motion samples",
                        "--notes", "Temporary image-to-video tests."])
    subprocess.run(["gh", "release", "upload", "motion-samples", "--clobber", *files])
