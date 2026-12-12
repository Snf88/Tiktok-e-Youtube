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


GROQ = "https://api.groq.com/openai/v1"


def _groq_models(key: str, preferred: list[str]) -> list[str]:
    """Preferred models that Groq currently serves, then any other big chat model as a last resort."""
    import requests

    try:
        r = requests.get(f"{GROQ}/models", headers={"Authorization": f"Bearer {key}"}, timeout=30)
        r.raise_for_status()
        live = [m["id"] for m in r.json().get("data", []) if m.get("active", True)]
    except Exception as e:
        print(f"  groq model list unavailable: {e}")
        return preferred
    chosen = [m for m in preferred if m in live]
    extra = [m for m in live if m not in chosen and any(k in m for k in ("gpt-oss", "llama", "qwen", "kimi"))
             and not any(k in m for k in ("guard", "whisper", "tts", "prompt"))]
    if set(preferred) - set(chosen):
        print(f"  groq: not available now: {sorted(set(preferred) - set(chosen))}")
    return chosen + extra


def _groq(prompt: str, cfg: dict) -> dict:
    import requests

    key = os.environ.get("GROQ_API_KEY", "").strip()
    if not key:
        raise LLMError("GROQ_API_KEY not set")
    errors = []
    for model in _groq_models(key, cfg["llm"].get("fallback_models", [])):
        for json_mode in (True, False):
            body = {"model": model, "temperature": cfg["llm"].get("temperature", 0.9), "max_tokens": 4000,
                    "messages": [{"role": "system", "content": "You reply with one valid JSON object only."},
                                 {"role": "user", "content": prompt}]}
            if json_mode:
                body["response_format"] = {"type": "json_object"}
            try:
                r = requests.post(f"{GROQ}/chat/completions", timeout=120,
                                  headers={"Authorization": f"Bearer {key}"}, json=body)
                if not r.ok:
                    raise LLMError(f"{r.status_code} {r.text[:200]}")
                out = _extract_json(r.json()["choices"][0]["message"]["content"] or "")
                print(f"  script written by groq:{model}")
                return out
            except Exception as e:
                errors.append(f"{model}{'/json' if json_mode else ''}: {e}")
                print(f"  groq {model} failed: {str(e)[:200]}")
    raise LLMError("Groq failed: " + " | ".join(errors)[:800])


def generate_json(prompt: str, cfg: dict) -> dict:
    """Gemini first (if GEMINI_API_KEY), else/then Groq (if GROQ_API_KEY). Either one is enough."""
    if not os.environ.get("GEMINI_API_KEY"):
        if not os.environ.get("GROQ_API_KEY"):
            raise LLMError("set GROQ_API_KEY or GEMINI_API_KEY")
        return _groq(prompt, cfg)
    try:
        return _gemini(prompt, cfg)
    except LLMError as e:
        if not os.environ.get("GROQ_API_KEY"):
            raise
        print(f"  {e}; trying Groq")
        return _groq(prompt, cfg)


def _gemini(prompt: str, cfg: dict) -> dict:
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
