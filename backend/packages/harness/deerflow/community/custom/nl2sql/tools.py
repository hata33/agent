"""
NL2SQL Tool — Convert natural language questions to SQL queries.

Uses the configured LLM (via DeepSeek) to translate natural language
into precise SQL, with optional schema context injection from PostgreSQL.

Enhanced with:
- Schema Linking (pgvector-based schema pruning)
- Few-shot retrieval (pgvector-based example search)
- Schema Wiki (keyword-based domain routing)
- Table Relationships (YAML-driven JOIN definitions)
"""

import json
import logging
import re

from langchain.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage

from deerflow.config import get_app_config

logger = logging.getLogger(__name__)

# System prompt template for NL2SQL conversion
NL2SQL_SYSTEM_PROMPT = """\
你是一个 SQL 专家。根据用户的自然语言问题和数据库 schema 信息，生成一条精确的 SQL 查询语句。

## 规则
1. 只生成 SELECT 语句，绝不生成 INSERT/UPDATE/DELETE/DROP/ALTER 等修改语句。
2. 使用标准 SQL 语法，兼容 PostgreSQL。
3. 根据需要使用 JOIN、GROUP BY、ORDER BY、聚合函数等。
4. 如果涉及时间对比（同比/环比），使用适当的日期函数和 CASE WHEN。
5. 给字段起有意义的中文别名。
6. 只查询以 `sii_` 开头的表，忽略 `_sii_` 或其他非 `sii_` 前缀的表。
7. 只返回一条 SQL 语句，不要解释。
{relationships_section}\
{few_shot_section}\
## 数据库 Schema
{schema}

## 输出格式
严格返回 JSON：
{{"sql": "SELECT ...", "explanation": "简要说明查询逻辑"}}
"""


def _get_nl2sql_extra(key: str, default=None):
    """Get a nested sub-config from the nl2sql tool config."""
    config = get_app_config().get_tool_config("nl2sql")
    if config is None:
        return default
    return config.model_extra.get(key, default)


async def _fetch_schema_async(db_config: dict, table_filter: str | None = None) -> str:
    """Fetch schema info from the external database for context.

    Args:
        db_config: Database configuration dict.
        table_filter: Optional SQL LIKE pattern to filter table names
                      (e.g. "sii_%" to only include tables starting with "sii_").
    """
    import asyncpg

    dsn = _get_dsn(db_config)
    conn = await asyncpg.connect(dsn, timeout=5)
    try:
        if table_filter:
            rows = await conn.fetch(
                """
                SELECT table_name, column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_schema = $1 AND table_name LIKE $2
                ORDER BY table_name, ordinal_position
                """,
                db_config.get("schema", "public"),
                table_filter,
            )
        else:
            rows = await conn.fetch(
                """
                SELECT table_name, column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_schema = $1
                ORDER BY table_name, ordinal_position
                """,
                db_config.get("schema", "public"),
            )
    finally:
        await conn.close()

    if not rows:
        return "（schema 查询无结果）"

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


async def _fetch_schema_for_tables(db_config: dict, schema_name: str, table_names: list[str], table_filter: str | None = None) -> str:
    """Fetch schema info for only the specified tables.

    Args:
        table_filter: Optional SQL LIKE pattern to further filter table names
                      (e.g. "sii_%" to exclude tables starting with "_sii_").
    """
    import asyncpg

    # Apply table_filter to exclude unwanted tables
    if table_filter and table_names:
        import fnmatch
        table_names = [t for t in table_names if t == table_filter.replace(
            "%", "") or t.startswith(table_filter.rstrip("%").replace("%", ""))]
        # More robust: use prefix matching for "sii_%" style patterns
        prefix = table_filter.rstrip("%")
        table_names = [t for t in table_names if t.startswith(prefix)]

    if not table_names:
        return "（过滤后无匹配表）"

    dsn = _get_dsn(db_config)
    conn = await asyncpg.connect(dsn, timeout=5)
    try:
        rows = await conn.fetch(
            """
            SELECT table_name, column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_schema = $1 AND table_name = ANY($2)
            ORDER BY table_name, ordinal_position
            """,
            schema_name,
            table_names,
        )
    finally:
        await conn.close()

    if not rows:
        return "（指定表的 schema 查询无结果）"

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


async def _get_schema_context(database_name: str, table_filter: str | None = None) -> str:
    """Try to fetch schema info from the external database for context.

    Falls back to a generic hint if the database is not reachable.
    """
    app_config = get_app_config()
    ext_dbs = getattr(app_config, "external_databases", None)
    if not ext_dbs:
        return "（未配置数据库 schema，请根据 table_hint 推断表结构）"

    db_config = None
    for db in ext_dbs:
        if db.get("name") == database_name:
            db_config = db
            break
    if not db_config:
        return f"（未找到数据库配置: {database_name}）"

    try:
        return await _fetch_schema_async(db_config, table_filter=table_filter)
    except Exception as e:
        logger.warning("Failed to fetch schema from %s: %s", database_name, e)
        return "（无法连接数据库获取 schema，请根据 table_hint 推断）"


def _get_db_config(database_name: str) -> dict | None:
    """Look up external database config by name."""
    app_config = get_app_config()
    ext_dbs = getattr(app_config, "external_databases", None)
    if not ext_dbs:
        return None
    for db in ext_dbs:
        if db.get("name") == database_name:
            return db
    return None


def _get_dsn(db_config: dict) -> str:
    """Get PostgreSQL DSN from config dict.

    Supports two formats:
    - url: full connection string (e.g. postgresql://user:pass@host:port/db)
    - individual fields: host, port, database, user, password
    """
    url = db_config.get("url")
    if url:
        return url.replace("postgresql+asyncpg://", "postgresql://")
    host = db_config.get("host", "localhost")
    port = db_config.get("port", 5432)
    database = db_config.get("database", "")
    user = db_config.get("user", "")
    password = db_config.get("password", "")
    return f"postgresql://{user}:{password}@{host}:{port}/{database}"


def _filter_schema_by_table_prefix(schema_ctx: str, prefix: str = "sii_") -> str:
    """Strip tables that don't start with *prefix* from a formatted schema string.

    The schema context produced by ``_fetch_schema_async`` and
    ``_fetch_schema_for_tables`` is a plain-text block where each table starts
    with ``TABLE <table_name>:`` on its own line.  We filter at this boundary
    so downstream prompting never sees disallowed tables, regardless of which
    discovery path (schema linking / wiki / raw fetch) produced them.
    """
    if not schema_ctx or not schema_ctx.strip():
        return schema_ctx

    filtered_tables: dict[str, list[str]] = {}
    current_table: str | None = None
    current_cols: list[str] = []

    for raw_line in schema_ctx.splitlines():
        line = raw_line.rstrip("\n")
        if line.startswith("TABLE "):
            if current_table is not None and current_table.startswith(prefix):
                filtered_tables[current_table] = current_cols
            current_table = line[len("TABLE "):].rstrip(":").strip()
            current_cols = []
            continue
        if current_table is not None:
            current_cols.append(line)

    if current_table is not None and current_table.startswith(prefix):
        filtered_tables[current_table] = current_cols

    if not filtered_tables:
        return "（无匹配表）"

    lines: list[str] = []
    for tbl in sorted(filtered_tables):
        lines.append(f"TABLE {tbl}:")
        lines.extend(filtered_tables[tbl])
    return "\n".join(lines)


def _extract_sql_from_response(text: str) -> dict:
    """Parse the LLM response to extract SQL and explanation."""
    try:
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)
        result = json.loads(cleaned)
        if "sql" in result:
            return result
    except (json.JSONDecodeError, TypeError):
        pass

    sql_match = re.search(r"(SELECT\s+.+?;?)", text, re.IGNORECASE | re.DOTALL)
    sql = sql_match.group(1).strip() if sql_match else text.strip()
    return {"sql": sql, "explanation": "LLM 未返回标准 JSON，已提取 SQL"}


@tool("nl2sql", parse_docstring=True)
async def nl2sql_tool(question: str, table_hint: str = "") -> str:
    """将自然语言问题转换为 SQL 查询语句。使用 LLM 根据数据库 schema 生成精确的 PostgreSQL SELECT 语句。

    Args:
        question: 自然语言问题，如"2025年5月营业收入是多少"、"各业务线利润对比"。
        table_hint: 可选的表名提示，帮助定位正确的表。多个表用逗号分隔，如"financial_report,investment"。
    """
    try:
        from deerflow.models import create_chat_model
    except ImportError:
        return json.dumps({"error": "无法加载模型模块"}, ensure_ascii=False)

    config = get_app_config().get_tool_config("nl2sql")

    model_name = None
    database_name = "enterprise_db"
    table_filter = None
    if config is not None:
        model_name = config.model_extra.get("model", None)
        database_name = config.model_extra.get("database", database_name)
        table_filter = config.model_extra.get("table_filter", None)

    db_config = _get_db_config(database_name)
    schema_name = db_config.get("schema", "public") if db_config else "public"

    # =========================================================================
    # Step 1: Determine target table scope
    # =========================================================================
    target_tables = None  # None = full schema

    wiki_config = _get_nl2sql_extra("schema_wiki", {})
    if wiki_config.get("enabled", False):
        try:
            from deerflow.community.nl2sql.schema_wiki import route_to_domain

            target_tables = route_to_domain(question)
        except Exception as e:
            logger.warning("Schema wiki routing failed: %s", e)

    # =========================================================================
    # Step 2: Get schema context (full, wiki-filtered, or linked)
    # =========================================================================
    schema_ctx = None

    linking_config = _get_nl2sql_extra("schema_linking", {})
    if linking_config.get("enabled", False) and db_config is not None:
        try:
            from deerflow.community.nl2sql.schema_linking import get_linked_schema

            schema_ctx = await get_linked_schema(question, db_config, schema_name)
        except Exception as e:
            logger.warning("Schema linking failed: %s", e)

    if schema_ctx is None:
        if target_tables is not None and db_config is not None:
            try:
                schema_ctx = await _fetch_schema_for_tables(db_config, schema_name, target_tables, table_filter=table_filter)
            except Exception as e:
                logger.warning("Filtered schema fetch failed: %s", e)
                schema_ctx = None

        if schema_ctx is None:
            schema_ctx = await _get_schema_context(database_name, table_filter=table_filter)

    # Enforce table prefix: keep only sii_ prefixed tables regardless of source
    schema_ctx = _filter_schema_by_table_prefix(schema_ctx, prefix="sii_")

    if table_hint:
        schema_ctx += f"\n\n用户提示的表名: {table_hint}"

    # =========================================================================
    # Step 3: Build prompt sections
    # =========================================================================
    relationships_section = ""
    rel_config = _get_nl2sql_extra("table_relationships", {})
    if rel_config.get("enabled", False):
        try:
            from deerflow.community.nl2sql.relationships import format_relationships_for_prompt

            rel_text = format_relationships_for_prompt(tables=target_tables)
            if rel_text:
                relationships_section = rel_text + "\n\n"
        except Exception as e:
            logger.warning("Relationships formatting failed: %s", e)

    few_shot_section = ""
    fs_config = _get_nl2sql_extra("few_shot", {})
    if fs_config.get("enabled", False) and db_config is not None:
        try:
            from deerflow.community.nl2sql.few_shot import get_few_shot_examples

            fs_text = await get_few_shot_examples(question, db_config)
            if fs_text:
                few_shot_section = fs_text + "\n\n"
        except Exception as e:
            logger.warning("Few-shot retrieval failed: %s", e)

    # =========================================================================
    # Step 4: Assemble prompt and call LLM
    # =========================================================================
    system_prompt = NL2SQL_SYSTEM_PROMPT.format(
        schema=schema_ctx,
        relationships_section=relationships_section,
        few_shot_section=few_shot_section,
    )

    try:
        llm = create_chat_model(
            name=model_name, thinking_enabled=False, attach_tracing=False)
        response = await llm.ainvoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=question),
        ])
        result = _extract_sql_from_response(response.content)

        sql_upper = result.get("sql", "").strip().upper()
        dangerous_keywords = ["INSERT", "UPDATE",
                              "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE"]
        for kw in dangerous_keywords:
            if sql_upper.startswith(kw):
                return json.dumps({
                    "error": f"安全限制：不允许执行 {kw} 语句，只允许 SELECT 查询",
                    "generated_sql": result.get("sql", ""),
                }, ensure_ascii=False)

        return json.dumps(result, indent=2, ensure_ascii=False)

    except Exception as e:
        logger.error("NL2SQL conversion failed: %s", e)
        return json.dumps({"error": f"SQL 生成失败: {e!s}"}, ensure_ascii=False)
