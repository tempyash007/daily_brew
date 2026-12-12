"""Small OpenAI-compatible client wrapper used by Daily Brew."""

import hashlib
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

_CACHE_PATH = Path(".cache") / "llm_cache.json"
MODEL_BIG = os.getenv("LLM_MODEL_BIG")
MODEL_SMALL = os.getenv("LLM_MODEL_SMALL")


def _env_bool(name, default=True):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off"}


def _cache_key(model, system, user):
    payload = json.dumps([model, system, user], ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _read_cache():
    if not _CACHE_PATH.exists():
        return {}
    try:
        return json.loads(_CACHE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def call_llm(system, user, model=None):
    """Return answer text and token counts from an OpenAI-compatible API."""
    if model == "big":
        selected_model = MODEL_BIG
    elif model == "small":
        selected_model = MODEL_SMALL
    else:
        selected_model = model or MODEL_SMALL
    if not selected_model:
        raise RuntimeError("LLM_MODEL_SMALL is missing from .env")

    key = _cache_key(selected_model, system, user)
    if _env_bool("LLM_CACHE_ENABLED"):
        cached = _read_cache().get(key)
        if cached is not None:
            return cached["answer_text"], cached["input_tokens"], cached["output_tokens"]

    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        raise RuntimeError("LLM_API_KEY is missing from .env")
    client_args = {"api_key": api_key}
    base_url = os.getenv("LLM_BASE_URL")
    if base_url:
        client_args["base_url"] = base_url

    client = OpenAI(**client_args)
    response = client.chat.completions.create(
        model=selected_model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
    )
    usage = response.usage
    if usage is None or usage.prompt_tokens is None or usage.completion_tokens is None:
        raise RuntimeError("The LLM response did not include token usage")
    result = {
        "answer_text": response.choices[0].message.content or "",
        "input_tokens": usage.prompt_tokens,
        "output_tokens": usage.completion_tokens,
    }

    if _env_bool("LLM_CACHE_ENABLED"):
        cache = _read_cache()
        cache[key] = result
        _CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        _CACHE_PATH.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")
    return result["answer_text"], result["input_tokens"], result["output_tokens"]


def cost_inr(tokens_in, tokens_out):
    """Calculate cost from per-million-token USD prices in the environment."""
    price_in = float(os.environ["PRICE_IN_PER_M_USD"])
    price_out = float(os.environ["PRICE_OUT_PER_M_USD"])
    usd_to_inr = float(os.environ["USD_TO_INR"])
    return ((tokens_in / 1_000_000) * price_in + (tokens_out / 1_000_000) * price_out) * usd_to_inr
