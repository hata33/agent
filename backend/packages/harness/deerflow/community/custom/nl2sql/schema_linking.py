"""
NL2SQL Schema Linking — pgvector-based schema element retrieval.

Retrieves the most relevant tables/columns from the schema_elements table
using vector similarity search, then fetches full column details for
the matched tables. Optionally expands to related tables via relationships.
"""

import logging

import asyncpg

from deerflow.config import get_app_config

logger = logging.getLogger(__name__)


def _get_dsn(db_config: dict) -> str:
    """Build asyncpg-compatible DSN from db config dict."""
    url = db_config.get("url", "")
    if url:
        return url.replace("postgresql+asyncpg://", "postgresql://")
    host = db_config.get("host", "localhost")
    port = db_config.get("port", 5432)
    database = db_config.get("database", "")
    user = db_config.get("user", "")
    password = db_config.get("password", "")
    return f"postgresql://{user}:{password}@{host}:{port}/{database}"


def _get_schema_linking_config() -> dict:
    """Get schema_linking sub-config from nl2sql tool config."""
    config = get_app_config().get_tool_config("nl2sql")
    if config is None:
        return {}
    return config.model_extra.get("schema_linking", {})


def _expand_with_relationships(tables: set[str]) -> set[str]:
    """Expand table set with related tables from relationships.yaml.

    This loads relationships independently of the table_relationships.enabled
    switch — schema_linking uses relationships for its own expansion purpose.
    """
    try:
        from deerflow.community.nl2sql.relationships import load_relationships

        all_rels = load_relationships()
        expanded = set(tables)
        for rel in all_rels:
            from_tbl = rel.get("from", "")
            to_tbl = rel.get("to", "")
            if from_tbl in tables:
                expanded.add(to_tbl)
            if to_tbl in tables:
                expanded.add(from_tbl)
        return expanded
    except Exception as e:
        logger.warning("Failed to expand tables with relationships: %s", e)
        return tables


def _format_schema_rows(rows: list) -> str:
    """Format information_schema rows into readable text, matching tools.py format."""
    tables: dict[str, list[str]] = {}
    for r in rows:
        tbl = r["table_name"]
        col = r["column_name"]
        dtype = r["data_type"]
        nullable = "NULL" if r["is_nullable"] == "YES" else "NOT NULL"
        tables.setdefault(tbl, []).append(f"  {col} {dtype} {nullable}")

    lines = []
    for tbl, cols in sorted(tables.items()):
        lines.append(f"TABLE {tbl}:")
        lines.extend(cols)
    return "\n".join(lines)


async def get_linked_schema(question: str, db_config: dict, schema_name: str) -> str | None:
    """Retrieve a focused schema based on the user's question.

    Args:
        question: The user's natural language question.
        db_config: Database configuration dict.
        schema_name: The PostgreSQL schema name (e.g. 'public').

    Returns:
        Formatted schema text for matched tables, or None on failure
        (caller should fall back to full schema).
    """
    from deerflow.community.nl2sql.embedding import embed_text

    sl_config = _get_schema_linking_config()
    if not sl_config.get("enabled", False):
        return None

    top_k = sl_config.get("top_k", 5)
    similarity_threshold = sl_config.get("similarity_threshold", 0.5)
    expand_related = sl_config.get("expand_related", True)

    embedding = await embed_text(question)
    if not embedding:
        logger.debug("No embedding generated, skipping schema linking")
        return None

    # Step 1: Query schema_elements for relevant tables
    try:
        dsn = _get_dsn(db_config)
        conn = await asyncpg.connect(dsn, timeout=5)
        try:
            rows = await conn.fetch(
                """
                SELECT table_name, column_name, description,
                       1 - (embedding <=> $1::vector) AS similarity
                FROM schema_elements
                WHERE 1 - (embedding <=> $1::vector) > $2
                ORDER BY embedding <=> $1::vector
                LIMIT $3
                """,
                str(embedding),
                similarity_threshold,
                top_k,
            )
        finally:
            await conn.close()
    except Exception as e:
        logger.warning("Schema linking query failed: %s", e)
        return None

    if not rows:
        logger.debug("No schema elements matched the question")
        return None

    # Extract unique table names
    matched_tables = {r["table_name"] for r in rows}

    # Step 2: Expand with related tables if configured
    if expand_related:
        matched_tables = _expand_with_relationships(matched_tables)

    logger.debug("Schema linking matched tables: %s", matched_tables)

    # Step 3: Fetch full column details for matched tables only
    try:
        dsn = _get_dsn(db_config)
        conn = await asyncpg.connect(dsn, timeout=5)
        try:
            schema_rows = await conn.fetch(
                """
                SELECT table_name, column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_schema = $1 AND table_name = ANY($2)
                ORDER BY table_name, ordinal_position
                """,
                schema_name,
                list(matched_tables),
            )
        finally:
            await conn.close()
    except Exception as e:
        logger.warning("Schema detail fetch failed for linked tables: %s", e)
        return None

    if not schema_rows:
        return None

    return _format_schema_rows(schema_rows)
