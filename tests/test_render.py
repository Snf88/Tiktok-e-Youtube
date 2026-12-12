import shutil

import pytest

from shorts.config import load_config
from shorts.media import duration
from shorts.pipeline import make_video


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
def test_offline_video(tmp_path):
    meta = make_video(load_config(), offline=True, out_root=tmp_path)
    assert abs(duration(meta["video"]) - meta["seconds"]) < 1.0
