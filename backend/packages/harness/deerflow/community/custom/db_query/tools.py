"""
DB Query Tool — Execute SQL queries against an external PostgreSQL database.

Read-only execution with configurable row limits and timeout.
"""

import asyncio
import json
import logging

from langchain.tools import tool

from deerflow.config import get_app_config

logger = logging.getLogger(__name__)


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
        # asyncpg expects postgresql:// (not postgresql+asyncpg://)
        return url.replace("postgresql+asyncpg://", "postgresql://")
    # Fallback: build from parts
    host = db_config.get("host", "localhost")
    port = db_config.get("port", 5432)
    database = db_config.get("database", "")
    user = db_config.get("user", "")
    password = db_config.get("password", "")
    return f"postgresql://{user}:{password}@{host}:{port}/{database}"


def _validate_sql(sql: str) -> str | None:
    """Validate that SQL is a read-only SELECT statement.

    Returns an error message if validation fails, None if OK.
    """
    stripped = sql.strip().upper()
    dangerous = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE", "GRANT", "REVOKE"]
    for kw in dangerous:
        if stripped.startswith(kw):
            return f"安全限制：不允许执行 {kw} 语句，只允许 SELECT 查询"
    if not stripped.startswith("SELECT") and not stripped.startswith("WITH"):
        return "仅支持 SELECT 查询或 WITH ... SELECT 语句"
    return None


async def _execute_query(dsn: str, sql: str, max_rows: int, timeout: int, schema: str) -> dict:
    """Execute SQL query against PostgreSQL via asyncpg."""
    import asyncpg

    conn = await asyncpg.connect(dsn, timeout=timeout, server_settings={"search_path": schema})
    try:
        rows = await conn.fetch(sql)
        if not rows:
            return {"columns": [], "rows": [], "row_count": 0, "truncated": False}

        columns = list(rows[0].keys())
        result_rows = []
        for r in rows[:max_rows]:
            row_dict = {}
            for col in columns:
                val = r[col]
                # Convert non-serializable types
                if hasattr(val, "isoformat"):
                    val = val.isoformat()
                elif isinstance(val, (bytes, bytearray)):
                    val = f"<binary data, {len(val)} bytes>"
                elif not isinstance(val, (str, int, float, bool, type(None))):
                    val = str(val)
                row_dict[col] = val
            result_rows.append(row_dict)

        truncated = len(rows) > max_rows
        return {
            "columns": columns,
            "rows": result_rows,
            "row_count": len(rows),
            "returned_rows": len(result_rows),
            "truncated": truncated,
        }
    finally:
        await conn.close()


@tool("db_query", parse_docstring=True)
async def db_query_tool(sql: str) -> str:
    """执行 SQL SELECT 查询并返回结果。连接到配置的外部 PostgreSQL 数据库，仅支持只读查询。

    Args:
        sql: SQL SELECT 语句。支持 WITH ... SELECT 形式。不支持 INSERT/UPDATE/DELETE 等修改语句。
    """
    # Validate SQL safety
    error = _validate_sql(sql)
    if error:
        return json.dumps({"error": error, "sql": sql}, ensure_ascii=False)

    # Get config
    config = get_app_config().get_tool_config("db_query")
    database_name = "enterprise_db"
    max_rows = 500
    timeout = 30

    if config is not None:
        database_name = config.model_extra.get("database", database_name)
        max_rows = config.model_extra.get("max_rows", max_rows)
        timeout = config.model_extra.get("timeout", timeout)

    db_config = _get_db_config(database_name)
    if db_config is None:
        return json.dumps({
            "error": f"未找到数据库配置 '{database_name}'，请在 config.yaml 的 external_databases 中配置",
        }, ensure_ascii=False)

    dsn = _get_dsn(db_config)
    schema = db_config.get("schema", "public")

    # Also respect per-database max_rows override
    if "max_rows" in db_config:
        max_rows = min(max_rows, db_config["max_rows"])

    try:
        result = await _execute_query(dsn, sql, max_rows, timeout, schema)
        result["sql"] = sql
        return json.dumps(result, indent=2, ensure_ascii=False)

    except asyncio.TimeoutError:
        return json.dumps({"error": f"查询超时（{timeout}s），请优化 SQL 或缩小查询范围", "sql": sql}, ensure_ascii=False)
    except Exception as e:
        logger.error("Database query failed: %s", e)
        return json.dumps({"error": f"查询执行失败: {e!s}", "sql": sql}, ensure_ascii=False)
