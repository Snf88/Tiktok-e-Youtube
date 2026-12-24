import shutil
import subprocess

import pytest

from shorts import notify
from shorts.media import duration


def test_small_video_is_sent_as_it_is(tmp_path):
    f = tmp_path / "a.mp4"
    f.write_bytes(b"x" * 1000)
    assert notify.fit(str(f)) == str(f)


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_video_over_the_limit_gets_a_smaller_copy(tmp_path):
    f = tmp_path / "a.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=180x320:d=12,noise=alls=20:allf=t", "-f",
                    "lavfi", "-i", "sine=d=12", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-c:a", "aac",
                    str(f)], check=True)
    limit = f.stat().st_size / 1e6 * 0.6
    out = notify.fit(str(f), limit)
    import os
    assert out != str(f) and os.path.getsize(out) <= limit * 1e6 and abs(duration(out) - duration(f)) < 0.2
