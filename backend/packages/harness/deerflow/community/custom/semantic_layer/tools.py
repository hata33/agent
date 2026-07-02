"""
Semantic Layer Tool — Query pre-defined business metrics.

Provides a governed semantic layer where each metric has a single correct
definition. Agents call this tool first; raw SQL via nl2sql is the fallback
only when no metric covers the question.

Inspired by Anthropic's agentic analytics stack:
"The governed semantic layer is the mandatory default path for every data
question — same numbers as the BI tool, joins/grain/filters baked in."
"""

import asyncio
import json
import logging
from pathlib import Path

import yaml
from langchain.tools import tool

from deerflow.config import get_app_config

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Metrics definition loading
# ---------------------------------------------------------------------------

_METRICS_CACHE: dict | None = None
_METRICS_MTIME: float = 0.0


def _metrics_yaml_path() -> Path:
    """Resolve metrics.yaml path.

    Priority:
    1. ``semantic_layer.metrics_path`` in config.yaml
    2. ``metrics.yaml`` next to this file
    """
    cfg = get_app_config().get_tool_config("semantic_layer")
    if cfg is not None and cfg.model_extra.get("metrics_path"):
        return Path(cfg.model_extra["metrics_path"])
    return Path(__file__).parent / "metrics.yaml"


def _load_metrics() -> dict:
    """Load and cache metrics from YAML (auto-reload on file change)."""
    global _METRICS_CACHE, _METRICS_MTIME  # noqa: PLW0603

    yaml_path = _metrics_yaml_path()
    if not yaml_path.exists():
        return {"metrics": {}}

    mtime = yaml_path.stat().st_mtime
    if _METRICS_CACHE is not None and mtime == _METRICS_MTIME:
        return _METRICS_CACHE

    with yaml_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    _METRICS_CACHE = data
    _METRICS_MTIME = mtime
    return data


def _resolve_database_name() -> str:
    """Figure out which database to query."""
    cfg = get_app_config().get_tool_config("semantic_layer")
    if cfg is not None and cfg.model_extra.get("database"):
        return cfg.model_extra["database"]
    # Fall back to db_query's database setting
    cfg2 = get_app_config().get_tool_config("db_query")
    if cfg2 is not None and cfg2.model_extra.get("database"):
        return cfg2.model_extra["database"]
    return "enterprise_db"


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
    """Build PostgreSQL DSN from config dict."""
    url = db_config.get("url")
    if url:
        return url.replace("postgresql+asyncpg://", "postgresql://")
    host = db_config.get("host", "localhost")
    port = db_config.get("port", 5432)
    database = db_config.get("database", "")
    user = db_config.get("user", "")
    password = db_config.get("password", "")
    return f"postgresql://{user}:{password}@{host}:{port}/{database}"


# ---------------------------------------------------------------------------
# SQL generation from metric definition
# ---------------------------------------------------------------------------


def _build_metric_sql(
    metric_def: dict,
    start_date: str | None,
    end_date: str | None,
    group_by: str | None,
    extra_filters: list[str] | None,
) -> tuple[str, str]:
    """Build SQL from a metric definition.

    Returns (sql, human_readable_description).
    """
    table = metric_def["table"]
    value_expr = metric_def["value_sql"]
    required_where = metric_def.get("required_where", [])
    time_column = metric_def.get("time_column", "report_date")
    dimensions = metric_def.get("dimensions", [])

    where_parts = list(required_where)

    if start_date:
        where_parts.append(f"{time_column} >= '{start_date}'")
    if end_date:
        where_parts.append(f"{time_column} <= '{end_date}'")

    if extra_filters:
        where_parts.extend(extra_filters)

    where_clause = " AND ".join(where_parts) if where_parts else "1=1"

    # GROUP BY
    group_cols = []
    if group_by:
        # Find matching dimension — supports both dict and string formats
        for dim in dimensions:
            if isinstance(dim, str):
                if dim == group_by:
                    group_cols.append(dim)
                    break
            elif isinstance(dim, dict):
                if dim.get("name") == group_by or dim.get("label") == group_by:
                    group_cols.append(dim["column"])
                    break
        if not group_cols:
            # Assume it's a raw column name
            group_cols.append(group_by)

    group_clause = ""
    select_extra = ""
    if group_cols:
        group_clause = f"GROUP BY {', '.join(group_cols)}"
        select_extra = ", ".join(group_cols) + ", "

    sql = f"SELECT {select_extra}{value_expr} AS metric_value FROM {table} WHERE {where_clause}"
    if group_clause:
        sql += f" {group_clause}"

    desc = metric_def.get("description", "")
    unit = metric_def.get("unit", "")
    return sql, f"{desc} ({unit})"


# ---------------------------------------------------------------------------
# Query execution
# ---------------------------------------------------------------------------


async def _execute_metric_sql(sql: str, max_rows: int = 500, timeout: int = 30) -> dict:
    """Execute generated SQL against the configured database."""
    import asyncpg

    database_name = _resolve_database_name()
    db_config = _get_db_config(database_name)
    if db_config is None:
        return {"error": f"未找到数据库配置 '{database_name}'，请在 config.yaml 的 external_databases 中配置"}

    dsn = _get_dsn(db_config)
    schema = db_config.get("schema", "public")

    conn = await asyncpg.connect(dsn, timeout=timeout, server_settings={"search_path": schema})
    try:
        rows = await conn.fetch(sql)
        if not rows:
            return {"columns": [], "rows": [], "row_count": 0}

        columns = list(rows[0].keys())
        result_rows = []
        for r in rows[:max_rows]:
            row_dict = {}
            for col in columns:
                val = r[col]
                if hasattr(val, "isoformat"):
                    val = val.isoformat()
                elif isinstance(val, (bytes, bytearray)):
                    val = f"<binary data, {len(val)} bytes>"
                elif not isinstance(val, (str, int, float, bool, type(None))):
                    val = str(val)
                row_dict[col] = val
            result_rows.append(row_dict)

        return {
            "columns": columns,
            "rows": result_rows,
            "row_count": len(rows),
            "returned_rows": len(result_rows),
        }
    finally:
        await conn.close()


# ---------------------------------------------------------------------------
# Display formatting
# ---------------------------------------------------------------------------


def _format_display_value(raw_value: float, display: dict) -> str:
    """Format a raw value according to display rules."""
    divisor = display.get("divisor", 1)
    suffix = display.get("suffix", "")
    formatted = raw_value / divisor if divisor != 1 else raw_value
    return f"{formatted:,.2f} {suffix}".strip()


# ---------------------------------------------------------------------------
# Validity / anomaly checking
# ---------------------------------------------------------------------------


def annotate_anomalies(result: dict, valid_range: list | None) -> dict:
    """Flag query rows whose ``metric_value`` falls outside ``valid_range``.

    Local/smaller models and unpurged draft rows can surface physically
    impossible values (e.g. an asset-liability ratio of 5822%). Rather than
    letting those reach a report, this annotates each result row with an
    ``_anomaly`` boolean so callers (e.g. the enterprise-briefing skill) can
    drop or quarantine them. Mutates *result* in place and returns it.

    Args:
        result: The dict returned by ``_execute_metric_sql`` (has ``rows``,
            each a ``{column: value}`` dict including ``metric_value``).
        valid_range: ``[min, max]`` from the metric definition, or ``None`` to
            skip checking.

    Returns:
        The same *result* dict with ``valid_range`` and per-row ``_anomaly``
        populated.
    """
    result["valid_range"] = valid_range
    if not valid_range or len(valid_range) != 2:
        for row in result.get("rows", []):
            row["_anomaly"] = False
        return result

    low, high = valid_range[0], valid_range[1]
    for row in result.get("rows", []):
        value = row.get("metric_value")
        try:
            numeric = float(value) if value is not None else None
        except (TypeError, ValueError):
            numeric = None
        row["_anomaly"] = numeric is None or numeric < low or numeric > high
    return result


# ---------------------------------------------------------------------------
# Tool
# ---------------------------------------------------------------------------


@tool("metric_query", parse_docstring=True)
async def metric_query_tool(
    metric: str,
    start_date: str = "",
    end_date: str = "",
    group_by: str = "",
) -> str:
    """查询预定义的业务指标。语义层工具，返回经过治理的正确指标数值。
    优先使用此工具查询已知指标（如营业收入、净利润等），如果此工具不覆盖则回退到 nl2sql。

    Args:
        metric: 指标名称（英文标识符）。可用指标通过 metric_list 工具查看。如 "revenue", "net_profit", "total_assets" 等。
        start_date: 开始日期（含），格式 YYYY-MM-DD。如 "2025-01-01"。默认不限。
        end_date: 结束日期（含），格式 YYYY-MM-DD。如 "2025-05-31"。默认不限。
        group_by: 分组维度，如 "company_id", "month"。可选。
    """
    metrics_data = _load_metrics()
    metrics = metrics_data.get("metrics", {})

    if not metrics:
        return json.dumps({
            "error": "语义层未配置指标。请在 metrics.yaml 中定义指标，或使用 nl2sql 直接查询。",
            "fallback": "nl2sql",
        }, ensure_ascii=False)

    # Normalize metric name
    metric_key = metric.lower().strip()

    # Find metric (support both english name and chinese alias)
    metric_def = None
    for key, mdef in metrics.items():
        if key.lower() == metric_key:
            metric_def = mdef
            break
        aliases = mdef.get("aliases", [])
        if metric_key in [a.lower() for a in aliases]:
            metric_def = mdef
            break

    if metric_def is None:
        available = list(metrics.keys())
        return json.dumps({
            "error": f"指标 '{metric}' 未在语义层中定义。",
            "available_metrics": available,
            "fallback": "nl2sql",
            "hint": "请使用 nl2sql 直接查询，或联系管理员在 metrics.yaml 中添加此指标。",
        }, ensure_ascii=False)

    # Build SQL
    try:
        sql, description = _build_metric_sql(
            metric_def,
            start_date=start_date or None,
            end_date=end_date or None,
            group_by=group_by or None,
            extra_filters=None,
        )
    except Exception as e:
        return json.dumps({"error": f"SQL 构建失败: {e!s}"}, ensure_ascii=False)

    # Execute
    try:
        result = await _execute_metric_sql(sql)
        result["sql"] = sql
        result["metric"] = metric_key
        result["description"] = description
        result["source"] = "semantic_layer"

        # Add display hints
        display = metric_def.get("display", {})
        if display and result.get("rows"):
            result["display_hint"] = {
                "divisor": display.get("divisor", 1),
                "suffix": display.get("suffix", ""),
            }

        # Flag out-of-range values so callers can quarantine garbage data
        # (e.g. an asset-liability ratio of 5822% from unpurged draft rows).
        annotate_anomalies(result, metric_def.get("valid_range"))

        return json.dumps(result, indent=2, ensure_ascii=False)

    except asyncio.TimeoutError:
        return json.dumps({"error": "查询超时，请缩小时间范围", "sql": sql}, ensure_ascii=False)
    except Exception as e:
        logger.error("Semantic layer query failed: %s", e)
        return json.dumps({"error": f"查询执行失败: {e!s}", "sql": sql}, ensure_ascii=False)


@tool("metric_list", parse_docstring=True)
def metric_list_tool() -> str:
    """列出语义层中所有可用的预定义指标。返回每个指标的名称、描述、适用维度和单位。

    在使用 metric_query 前，先用此工具查看有哪些可用指标。
    """
    metrics_data = _load_metrics()
    metrics = metrics_data.get("metrics", {})

    if not metrics:
        return json.dumps({
            "error": "语义层未配置指标。请在 metrics.yaml 中定义指标。",
            "yaml_path": str(_metrics_yaml_path()),
        }, ensure_ascii=False)

    result = []
    for key, mdef in metrics.items():
        raw_dims = mdef.get("dimensions", [])
        dimensions = []
        for d in raw_dims:
            if isinstance(d, str):
                dimensions.append(d)
            elif isinstance(d, dict):
                dimensions.append(f"{d.get('name')}({d.get('label', '')})")
        result.append({
            "name": key,
            "aliases": mdef.get("aliases", []),
            "description": mdef.get("description", ""),
            "table": mdef.get("table", ""),
            "unit": mdef.get("unit", ""),
            "category": mdef.get("category", ""),
            "dimensions": dimensions,
        })

    return json.dumps({"metrics": result, "total": len(result)}, indent=2, ensure_ascii=False)
