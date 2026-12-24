"""CLI.  python -m shorts make [--offline] [--no-publish|--review] [--topic "..."]
         python -m shorts check"""
from __future__ import annotations

import argparse
import os
import shutil
import sys

from . import notify, tiktok, youtube
from .config import load_config
from .pipeline import daily, make_video


def check(cfg: dict) -> int:
    ok = True
    for tool in ("ffmpeg", "ffprobe"):
        found = shutil.which(tool) is not None
        ok &= found
        print(f"{'OK ' if found else 'NO '} {tool}")
    has_llm = bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GROQ_API_KEY"))
    ok &= has_llm
    print(f"{'OK ' if has_llm else 'NO '} AI for scripts (GROQ_API_KEY or GEMINI_API_KEY)")
    rows = [("GEMINI_API_KEY", bool(os.environ.get("GEMINI_API_KEY")), False),
            ("GROQ_API_KEY", bool(os.environ.get("GROQ_API_KEY")), False),
            ("YouTube upload", youtube.configured(), False),
            ("Telegram", notify.configured(), False),
            ("TikTok API", tiktok.configured(), False),
            ("PEXELS_API_KEY", bool(os.environ.get("PEXELS_API_KEY")), False)]
    for name, present, required in rows:
        ok &= present or not required
        print(f"{'OK ' if present else ('NO ' if required else '-- ')} {name}{'' if present else ' (missing)'}")
    print(f"niche: {cfg['channel']['niche']} | language: {cfg['channel']['language']} | voice: {cfg['voice']['name']}")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="shorts")
    sub = ap.add_subparsers(dest="cmd", required=True)
    mk = sub.add_parser("make", help="make (and publish) one video")
    mk.add_argument("--topic")
    mk.add_argument("--offline", action="store_true", help="no network: sample script, silent voice, placeholder images")
    mk.add_argument("--no-publish", action="store_true")
    mk.add_argument("--revise", help="folder of an earlier video to fix and re-render (same story)")
    mk.add_argument("--review", action="store_true", help="send only to Telegram for the owner to approve")
    mk.add_argument("--config")
    ck = sub.add_parser("check", help="show which tools and secrets are configured")
    ck.add_argument("--config")
    ib = sub.add_parser("inbox", help="read the owner's Telegram messages, store them and confirm receipt")
    ib.add_argument("--config")
    rp = sub.add_parser("report", help="weekly report to Telegram + reports/<date>.md")
    rp.add_argument("--config")
    rp.add_argument("--no-send", action="store_true")
    po = sub.add_parser("post", help="publish today's YT<slot> from the dia-<date> release (day-before plan)")
    po.add_argument("--slot", type=int, required=True)
    po.add_argument("--config")
    rs = sub.add_parser("resend", help="send videos of the dia-<day> release to Telegram again (no rendering)")
    rs.add_argument("day")
    rs.add_argument("slots", nargs="*")
    rs.add_argument("--covers", action="store_true", help="draw that day's covers again first")
    rs.add_argument("--config")
    st = sub.add_parser("stash", help="upload finished day/slot videos to their dia-<date> release")
    st.add_argument("--config")
    sm = sub.add_parser("smoke", help="test every free service without publishing anything")
    sm.add_argument("--config")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    if a.cmd == "check":
        return check(cfg)
    if a.cmd == "inbox":
        from .feedback import collect
        print(f"new messages: {collect(ack=True)}")
        return 0
    if a.cmd == "report":
        from .report import run as report
        report(cfg, send=not a.no_send)
        return 0
    if a.cmd == "post":
        from .dayplan import post
        post(cfg, a.slot)
        return 0
    if a.cmd == "resend":
        from .dayplan import resend
        resend(cfg, a.day, a.slots, covers=a.covers)
        return 0
    if a.cmd == "stash":
        from .dayplan import stash
        print(f"stashed: {stash()}")
        return 0
    if a.cmd == "smoke":
        from .smoke import run
        return run(cfg)
    if a.offline:
        from pathlib import Path
        make_video(cfg, offline=True, revise=Path(a.revise) if a.revise else None)
    else:
        if a.review:  # owner review: Telegram only, YouTube/TikTok untouched
            pub = cfg["publish"]
            cfg = {**cfg, "publish": {**pub, "youtube": {**pub["youtube"], "enabled": False},
                                      "tiktok": {**pub["tiktok"], "enabled": False}}}
        from pathlib import Path
        rev = None
        if a.revise:  # artifact folder may hold the video's files directly or one sub-folder per video
            root = Path(a.revise)
            rev = next((p.parent for p in sorted(root.rglob("script.json"))), None)
            if rev is None:
                raise SystemExit(f"no script.json under {root}")
        daily(cfg, topic=a.topic, do_publish=not a.no_publish, revise=rev)
    return 0


if __name__ == "__main__":
    sys.exit(main())
