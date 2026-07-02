"""
NL2SQL Embedding Service — OpenAI-compatible embedding client.

Provides async embedding generation with LRU in-memory cache.
Falls back gracefully when embedding config is missing.
"""

import logging
from collections import OrderedDict
from typing import Any

import httpx

from deerflow.config import get_app_config

logger = logging.getLogger(__name__)

# Simple LRU cache for embeddings (text -> vector)
_MAX_CACHE_SIZE = 256
_cache: OrderedDict[str, list[float]] = OrderedDict()


def clear_cache() -> None:
    """Clear the embedding cache. Useful for testing."""
    _cache.clear()


def _get_embedding_config() -> dict[str, Any] | None:
    """Return the embedding sub-config from nl2sql tool config, or None."""
    config = get_app_config().get_tool_config("nl2sql")
    if config is None:
        return None
    emb = config.model_extra.get("embedding")
    if not isinstance(emb, dict) or not emb.get("model"):
        return None
    return emb


def _resolve_base_url(emb_config: dict[str, Any]) -> str:
    """Resolve the embedding API base URL.

    Priority: embedding.base_url > model config's base_url.
    """
    explicit = emb_config.get("base_url", "")
    if explicit:
        return explicit.rstrip("/")

    # Fall back to the configured nl2sql model's base_url
    config = get_app_config()
    model_name = config.get_tool_config("nl2sql").model_extra.get("model")
    if model_name:
        model_cfg = config.get_model_config(model_name)
        if model_cfg and getattr(model_cfg, "base_url", None):
            return model_cfg.base_url.rstrip("/")

    # Final fallback to OpenAI default
    return "https://api.openai.com/v1"


def _resolve_api_key(emb_config: dict[str, Any]) -> str:
    """Resolve the embedding API key.

    Priority: embedding.api_key > model config's api_key.
    """
    explicit = emb_config.get("api_key", "")
    if explicit:
        return explicit

    config = get_app_config()
    model_name = config.get_tool_config("nl2sql").model_extra.get("model")
    if model_name:
        model_cfg = config.get_model_config(model_name)
        if model_cfg and getattr(model_cfg, "api_key", None):
            return model_cfg.api_key

    return ""


async def _call_embedding_api(texts: list[str]) -> list[list[float]]:
    """Call the OpenAI-compatible embeddings API."""
    emb_config = _get_embedding_config()
    if emb_config is None:
        return []

    base_url = _resolve_base_url(emb_config)
    api_key = _resolve_api_key(emb_config)
    model = emb_config["model"]
    dimensions = emb_config.get("dimensions", 1536)

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    url = f"{base_url}/embeddings"
    payload = {
        "model": model,
        "input": texts,
        "dimensions": dimensions,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

    # Sort by index to ensure order matches input
    sorted_data = sorted(data["data"], key=lambda d: d["index"])
    return [item["embedding"] for item in sorted_data]


async def embed_text(text: str) -> list[float]:
    """Generate embedding for a single text string.

    Returns an empty list if embedding is not configured or fails.
    """
    if text in _cache:
        _cache.move_to_end(text)
        return _cache[text]

    try:
        results = await _call_embedding_api([text])
        if not results:
            return []
        embedding = results[0]
        _cache[text] = embedding
        if len(_cache) > _MAX_CACHE_SIZE:
            _cache.popitem(last=False)
        return embedding
    except Exception as e:
        logger.warning("Embedding generation failed for text '%s...': %s", text[:50], e)
        return []


async def embed_texts(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for multiple text strings.

    Returns empty lists for texts that fail to embed.
    """
    if not texts:
        return []

    # Separate cached and uncached
    results: list[list[float]] = [[] for _ in texts]
    uncached_indices: list[int] = []
    uncached_texts: list[str] = []

    for i, text in enumerate(texts):
        if text in _cache:
            results[i] = _cache[text]
            _cache.move_to_end(text)
        else:
            uncached_indices.append(i)
            uncached_texts.append(text)

    if uncached_texts:
        try:
            embeddings = await _call_embedding_api(uncached_texts)
            for idx, emb in zip(uncached_indices, embeddings):
                results[idx] = emb
                # Cache each text
                _cache[uncached_texts[uncached_indices.index(idx)]] = emb
                if len(_cache) > _MAX_CACHE_SIZE:
                    _cache.popitem(last=False)
        except Exception as e:
            logger.warning("Batch embedding generation failed: %s", e)

    return results
