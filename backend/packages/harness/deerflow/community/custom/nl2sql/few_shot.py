"""
NL2SQL Few-shot Retrieval — YAML-based example retrieval.

Loads example question->SQL pairs from few_shot.yaml, matches them
against the user's question using keyword overlap, and formats the
top-k matches for prompt injection.

This replaces the previous pgvector-based approach — no database
or embedding dependency required.
"""

import logging
from pathlib import Path

import yaml

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# YAML loading with mtime-based cache
# ---------------------------------------------------------------------------

_EXAMPLES_CACHE: list[dict] | None = None
_EXAMPLES_MTIME: float = 0.0


def _few_shot_yaml_path() -> Path:
    """Resolve few_shot.yaml path (same directory as this file)."""
    return Path(__file__).parent / "few_shot.yaml"


def _load_examples() -> list[dict]:
    """Load and cache examples from YAML (auto-reload on file change)."""
    global _EXAMPLES_CACHE, _EXAMPLES_MTIME  # noqa: PLW0603

    yaml_path = _few_shot_yaml_path()
    if not yaml_path.exists():
        return []

    mtime = yaml_path.stat().st_mtime
    if _EXAMPLES_CACHE is not None and mtime == _EXAMPLES_MTIME:
        return _EXAMPLES_CACHE

    with yaml_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    _EXAMPLES_CACHE = data.get("examples", [])
    _EXAMPLES_MTIME = mtime
    return _EXAMPLES_CACHE


# ---------------------------------------------------------------------------
# Keyword matching
# ---------------------------------------------------------------------------


def _score_example(question: str, example: dict) -> float:
    """Score an example by counting keyword hits in the question.

    Returns a float score (higher = more relevant).
    """
    keywords = example.get("keywords", [])
    if not keywords:
        return 0.0

    q_lower = question.lower()
    hits = sum(1 for kw in keywords if kw.lower() in q_lower)
    return hits / len(keywords) if keywords else 0.0


def _select_examples(question: str, examples: list[dict], top_k: int = 3, min_score: float = 0.0) -> list[dict]:
    """Select top-k examples by keyword relevance score."""
    scored = [(ex, _score_example(question, ex)) for ex in examples]
    scored.sort(key=lambda x: x[1], reverse=True)

    selected = []
    for ex, score in scored:
        if score < min_score:
            break
        selected.append(ex)
        if len(selected) >= top_k:
            break

    return selected


# ---------------------------------------------------------------------------
# Public API (same signature as before, db_config ignored)
# ---------------------------------------------------------------------------


async def get_few_shot_examples(question: str, db_config: dict | None = None) -> str:  # type: ignore[override]
    """Retrieve and format few-shot examples for prompt injection.

    Args:
        question: The user's natural language question.
        db_config: **Ignored** (kept for backward compatibility with tools.py).

    Returns:
        Formatted few-shot text for prompt injection, or empty string.
    """
    examples = _load_examples()
    if not examples:
        return ""

    selected = _select_examples(question, examples, top_k=3, min_score=0.01)
    if not selected:
        return ""

    lines = ["## 参考示例"]
    for ex in selected:
        lines.append(f"Q: {ex['question']}")
        lines.append(f"SQL: {ex['sql']}")
        lines.append("")

    return "\n".join(lines)
