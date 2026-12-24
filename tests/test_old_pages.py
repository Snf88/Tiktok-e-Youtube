import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import old_pages as op  # noqa: E402


def test_tidy_joins_cut_words_and_drops_marks():
    assert op.tidy("the {{{cat race}}} was a fail-\n ure &amp; a joke") == "the cat race was a failure & a joke"


def test_search_tries_again_when_the_server_fails(monkeypatch):
    answers = [None, [{"fields": {"identifier": "x"}}]]

    class R:
        def json(self):
            return {"response": {"body": {"hits": {"hits": answers.pop(0)}}}}
    monkeypatch.setattr(op.requests, "get", lambda *a, **k: R())
    assert op.search("x", wait=0)[0]["fields"]["identifier"] == "x"
