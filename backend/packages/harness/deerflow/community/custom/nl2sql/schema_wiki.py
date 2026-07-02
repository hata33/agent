"""
NL2SQL Schema Wiki — Business domain routing via keyword matching.

Loads a YAML file mapping business domains to tables and keywords.
At runtime, routes user questions to the best-matching domain
using simple keyword inclusion scoring.
"""

import logging
from pathlib import Path

import yaml

from deerflow.config import get_app_config

logger = logging.getLogger(__name__)

# Module-level cache
_cached_wiki: dict | None = None


def _reset_cache() -> None:
    """Clear cached wiki data. For testing only."""
    global _cached_wiki
    _cached_wiki = None


def _load_wiki() -> dict | None:
    """Load and cache the schema wiki YAML."""
    global _cached_wiki
    if _cached_wiki is not None:
        return _cached_wiki

    config = get_app_config().get_tool_config("nl2sql")
    if config is None:
        _cached_wiki = None
        return None

    wiki_config = config.model_extra.get("schema_wiki", {})
    if not wiki_config.get("enabled", False):
        _cached_wiki = None
        return None

    file_path = wiki_config.get("file", "")
    if file_path:
        yaml_path = Path(file_path)
        if not yaml_path.is_absolute():
            yaml_path = Path(__file__).parent / file_path
    else:
        yaml_path = Path(__file__).parent / "schema_wiki.yaml"

    if not yaml_path.exists():
        logger.warning("Schema wiki file not found: %s", yaml_path)
        _cached_wiki = None
        return None

    try:
        with open(yaml_path, encoding="utf-8") as f:
            _cached_wiki = yaml.safe_load(f) or {}
        logger.debug("Loaded schema wiki from %s", yaml_path)
        return _cached_wiki
    except Exception as e:
        logger.warning("Failed to load schema wiki from %s: %s", yaml_path, e)
        _cached_wiki = None
        return None


def _score_domain(question: str, domain: dict) -> int:
    """Score a domain by counting keyword hits in the question.

    Simple case-insensitive substring check — no NLP tokenization.
    """
    question_lower = question.lower()
    score = 0
    for keyword in domain.get("keywords", []):
        if keyword.lower() in question_lower:
            score += 1
    return score


def route_to_domain(question: str) -> list[str] | None:
    """Route a question to the best-matching business domain.

    Returns:
        List of table names for the matching domain, or None if no match.
        None signals the caller to use full schema.
    """
    wiki = _load_wiki()
    if wiki is None:
        return None

    domains = wiki.get("domains", [])
    if not domains:
        return None

    best_domain = None
    best_score = 0

    for domain in domains:
        score = _score_domain(question, domain)
        if score > best_score:
            best_score = score
            best_domain = domain

    if best_domain is None or best_score == 0:
        return None

    tables = best_domain.get("tables", [])
    logger.debug(
        "Routed question to domain '%s' (score=%d, tables=%s)",
        best_domain.get("name", "?"), best_score, tables,
    )
    return tables if tables else None
