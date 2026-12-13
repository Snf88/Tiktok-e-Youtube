import subprocess
from playwright.sync_api import sync_playwright
fps, secs = 30, 12
ff = subprocess.Popen(["ffmpeg","-y","-v","error","-f","image2pipe","-framerate",str(fps),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","19","/tmp/vec/b.mp4"], stdin=subprocess.PIPE)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium-1243/chrome-linux64/chrome")
    pg = b.new_page(viewport={"width":1080,"height":1350})
    pg.goto("file:///tmp/vec/scene.html")
    for f in range(fps*secs):
        pg.evaluate(f"draw({f/fps})")
        ff.stdin.write(pg.screenshot(type="png"))
    b.close()
ff.stdin.close(); ff.wait()
