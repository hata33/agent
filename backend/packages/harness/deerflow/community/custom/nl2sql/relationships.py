"""
NL2SQL Table Relationships — Load and format table JOIN definitions.

Reads relationships from a YAML file and formats them for injection
into the NL2SQL prompt. Falls back silently on failure.
"""

import logging
from pathlib import Path

import yaml

from deerflow.config import get_app_config

logger = logging.getLogger(__name__)

# Module-level cache
_cached_relationships: list[dict] | None = None


def _reset_cache() -> None:
    """Clear the cached relationships. For testing only."""
    global _cached_relationships
    _cached_relationships = None


def _get_default_yaml_path() -> Path:
    """Return the default relationships.yaml path (same directory as this file)."""
    return Path(__file__).parent / "relationships.yaml"


def load_relationships() -> list[dict]:
    """Load relationship definitions from YAML.

    Returns cached result if available. Returns empty list on failure.
    """
    global _cached_relationships
    if _cached_relationships is not None:
        return _cached_relationships

    config = get_app_config().get_tool_config("nl2sql")
    if config is None:
        _cached_relationships = []
        return _cached_relationships

    rel_config = config.model_extra.get("table_relationships", {})
    if not rel_config.get("enabled", False):
        _cached_relationships = []
        return _cached_relationships

    file_path = rel_config.get("file", "")
    if file_path:
        yaml_path = Path(file_path)
        if not yaml_path.is_absolute():
            yaml_path = Path(__file__).parent / file_path
    else:
        yaml_path = _get_default_yaml_path()

    if not yaml_path.exists():
        logger.warning("Relationships file not found: %s", yaml_path)
        _cached_relationships = []
        return _cached_relationships

    try:
        with open(yaml_path, encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        _cached_relationships = data.get("relationships", [])
        logger.debug("Loaded %d table relationships from %s", len(_cached_relationships), yaml_path)
        return _cached_relationships
    except Exception as e:
        logger.warning("Failed to load relationships from %s: %s", yaml_path, e)
        _cached_relationships = []
        return _cached_relationships


def format_relationships_for_prompt(
    relationships: list[dict] | None = None,
    tables: list[str] | None = None,
) -> str:
    """Format relationships as prompt text.

    Args:
        relationships: List of relationship dicts. If None, loads from config.
        tables: If provided, only include relationships involving these tables.
                None means include all.

    Returns:
        Formatted string ready for prompt injection, or empty string if none.
    """
    if relationships is None:
        relationships = load_relationships()

    if not relationships:
        return ""

    # Filter by tables if specified
    if tables is not None:
        table_set = set(tables)
        relationships = [
            r for r in relationships
            if r.get("from", "") in table_set and r.get("to", "") in table_set
        ]

    if not relationships:
        return ""

    lines = ["## 表间关系"]
    for r in relationships:
        from_tbl = r.get("from", "")
        to_tbl = r.get("to", "")
        join_type = r.get("join_type", "LEFT JOIN")
        condition = r.get("condition", "")
        description = r.get("description", "")

        line = f"- {from_tbl} {join_type} {to_tbl} ON {condition}"
        if description:
            line += f"（{description}）"
        lines.append(line)

    return "\n".join(lines)
