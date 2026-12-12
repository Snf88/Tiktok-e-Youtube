"""Remembers published topics (to avoid repeats) and serves the manual ideas queue."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .config import ROOT


def _path(cfg: dict, key: str) -> Path:
    return ROOT / cfg["history"][key]


def load(cfg: dict) -> list[dict]:
    p = _path(cfg, "file")
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def recent_titles(cfg: dict) -> list[str]:
    n = cfg["history"].get("avoid_last", 150)
    return [h["topic"] for h in load(cfg)[-n:]]


def add(cfg: dict, entry: dict) -> None:
    items = load(cfg)
    entry = {"date": datetime.now(timezone.utc).strftime("%Y-%m-%d"), **entry}
    items.append(entry)
    _path(cfg, "file").write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def pop_queued_idea(cfg: dict, consume: bool = True) -> str | None:
    p = _path(cfg, "ideas_queue")
    if not p.exists():
        return None
    lines = p.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if line.strip() and not line.lstrip().startswith("#"):
            if consume:
                p.write_text("\n".join(lines[:i] + lines[i + 1:]) + "\n", encoding="utf-8")
            return line.strip()
    return None
