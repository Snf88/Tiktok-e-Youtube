"""The cover upload retries and reports whether it worked (a Short went out with no cover on 15 Dec 2026)."""
import sys
import types

from shorts import youtube

# googleapiclient is only installed on the runner; a stand-in MediaFileUpload is enough here.
_http = types.ModuleType("googleapiclient.http")
_http.MediaFileUpload = lambda *a, **k: None
sys.modules.setdefault("googleapiclient", types.ModuleType("googleapiclient"))
sys.modules.setdefault("googleapiclient.http", _http)


class _Svc:
    def __init__(self, fails):
        self.fails, self.calls = fails, 0

    def thumbnails(self):
        return self

    def set(self, **kw):
        return self

    def execute(self):
        self.calls += 1
        if self.calls <= self.fails:
            raise RuntimeError("video still processing")
        return {"items": [{"default": {"url": "u"}, "high": {"url": "u2"}}]}


def test_thumbnail_retries_then_succeeds(monkeypatch, tmp_path):
    img = tmp_path / "t.jpg"; img.write_bytes(b"\xff\xd8\xff")
    svc = _Svc(fails=1)
    monkeypatch.setattr(youtube, "_service", lambda: svc)
    assert youtube.set_thumbnail("v", str(img), tries=3, wait=0) is True
    assert svc.calls == 2


def test_thumbnail_reports_failure(monkeypatch, tmp_path):
    img = tmp_path / "t.jpg"; img.write_bytes(b"\xff\xd8\xff")
    monkeypatch.setattr(youtube, "_service", lambda: _Svc(fails=9))
    assert youtube.set_thumbnail("v", str(img), tries=2, wait=0) is False


def test_cover_note_always_asks_for_the_manual_step():
    from shorts.pipeline import shorts_cover_steps
    ok = shorts_cover_steps("abc", True)
    assert "Falta 1 passo" in ok and "abc" in ok  # the API never reaches the Shorts grid (16 Dec 2026)
    assert "recusou" in shorts_cover_steps("abc", False)
