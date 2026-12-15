import shutil

import pytest

from shorts.config import load_config
from shorts.media import duration
from shorts.pipeline import make_video


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
def test_offline_video(tmp_path):
    meta = make_video(load_config(), offline=True, out_root=tmp_path)
    assert abs(duration(meta["video"]) - meta["seconds"]) < 1.0


def test_thumbnail_keeps_text_inside_tiktok_3x4_window(tmp_path):
    """TikTok shows only the centre 3:4 of a 9:16 cover: nothing bright may sit in the cut-off bands."""
    from PIL import Image
    from shorts.thumbnail import make_thumbnail
    art = tmp_path / "art.jpg"
    Image.new("RGB", (1080, 1920), (0, 0, 0)).save(art)
    cfg = {"video": {"width": 1080, "height": 1920}, "channel": {"name": "Lost Ledger"}}
    im = Image.open(make_thumbnail(art, "A DEAD POPE WENT ON TRIAL", cfg, tmp_path / "t.jpg")).convert("L")
    assert max(im.crop((0, 0, 1080, 235)).getdata()) < 40
    assert max(im.crop((0, 1685, 1080, 1920)).getdata()) < 40
