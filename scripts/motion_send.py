"""Sends the owner two short samples for the long video's motion (21 Dec 2026):
A) real AI motion: Wan 2.2 image-to-video clips from a free Hugging Face ZeroGPU Space;
B) fast-cut edit of the same pictures (a cut every ~2 s, punch-ins, shake, flash), free on CPU."""
import subprocess
from pathlib import Path

from shorts import notify


def sh(*a):
    subprocess.run(a, check=True)


Path("lv").mkdir(exist_ok=True)
sh("gh", "release", "download", "long-santa-burned-dijon-1951", "--pattern", "img_0*.jpg", "--dir", "lv", "--clobber")
sh("gh", "release", "download", "long-santa-burned-dijon-1951", "--pattern", "preview-9.mp4", "--dir", "lv", "--clobber")
sh("gh", "release", "download", "motion-samples", "--pattern", "wan*.mp4", "--dir", "ms", "--clobber")
subprocess.run(["python", "../scripts/fastcut_sample.py"], cwd="lv", check=True)

clips = sorted(Path("ms").glob("wan*.mp4"))
ins, f = [], []
for i, c in enumerate(clips):
    ins += ["-i", str(c)]
    f.append(f"[{i}:v]scale=1920:1080:flags=lanczos,fps=24,setsar=1[v{i}]")
f.append("".join(f"[v{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=0[v]")
sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(f), "-map", "[v]", "-c:v", "libx264", "-crf", "20",
   "-pix_fmt", "yuv420p", "wan.mp4")

notify.send_video("wan.mp4", "OPÇÃO A: movimento real com IA (Wan 2.2), grátis no Hugging Face. 3 clipes de 3,5 s feitos a "
                  "partir das nossas imagens: a menina a avançar e a gritar, o Pai Natal a arder. Sem som. Limite grátis: "
                  "cerca de 7 clipes por dia com uma conta grátis.", name="opcao-A-movimento-real.mp4")
notify.send_video("/tmp/fastcut.mp4", "OPÇÃO B: montagem rápida com as mesmas imagens (um corte a cada 2 s, zooms, "
                  "tremor de câmara, flash). Grátis e sem limite, mas as personagens não se mexem.",
                  name="opcao-B-montagem-rapida.mp4")
