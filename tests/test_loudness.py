import subprocess

from shorts.media import even_loudness, loudness


def clip(path, volume):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=64x64:d=4:r=10", "-f", "lavfi", "-i",
                    f"sine=440:d=4,volume={volume}dB", "-pix_fmt", "yuv420p", str(path)], check=True)
    return path


def test_a_quiet_video_is_raised_to_the_level_of_the_others(tmp_path):
    v = clip(tmp_path / "q.mp4", -5)
    assert loudness(v) < -20
    assert even_loudness(v)
    assert abs(loudness(v) + 18.5) < 1
    assert not even_loudness(v)  # already there: left alone


def test_a_normal_video_is_not_touched(tmp_path):
    v = clip(tmp_path / "n.mp4", 4)
    before = v.read_bytes()
    assert not even_loudness(v) and v.read_bytes() == before
