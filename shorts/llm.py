"""Thin wrapper over the Gemini API free tier that always returns parsed JSON."""
from __future__ import annotations

import json
import os
import re
import time


class LLMError(RuntimeError):
    pass


def _extract_json(text: str) -> dict:
    text = text.strip()
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise LLMError(f"No JSON in model reply: {text[:200]}")
    return json.loads(m.group(0))


def generate_json(prompt: str, cfg: dict) -> dict:
    from google import genai
    from google.genai import types

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise LLMError("GEMINI_API_KEY is not set")
    client = genai.Client(api_key=key)
    conf = types.GenerateContentConfig(
        temperature=cfg["llm"].get("temperature", 0.9),
        response_mime_type="application/json",
    )
    last: Exception | None = None
    for model in cfg["llm"]["models"]:
        for attempt in range(3):
            try:
                resp = client.models.generate_content(model=model, contents=prompt, config=conf)
                return _extract_json(resp.text or "")
            except Exception as e:  # rate limits, overload, bad JSON
                last = e
                msg = str(e)
                if "404" in msg or "not found" in msg.lower():
                    break  # model id not available; try next model
                time.sleep(5 * (attempt + 1))
    raise LLMError(f"All Gemini models failed: {last}")
