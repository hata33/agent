"""
Data Analysis Tool — Analyze structured data using DuckDB.

Supports aggregation, trend calculation, comparison, and statistical analysis
on JSON data (typically from db_query results).
"""

import asyncio
import json
import logging
import re

from langchain.tools import tool

logger = logging.getLogger(__name__)

ANALYSIS_SYSTEM_PROMPT = """\
你是一个数据分析专家。根据提供的查询数据和分析指令，进行数据分析并给出结论文本。

## 分析能力
- 汇总统计（合计、平均、最大、最小）
- 同比/环比增速计算
- 排名与占比
- 趋势判断（上升/下降/平稳）
- 分组对比
- 异常值检测

## 输出要求
1. 先列出关键数据点
2. 给出分析结论
3. 指出值得关注的异常或趋势
4. 使用中文，数值保留 2 位小数，大数字使用亿元/万元单位

## 数据
{data}

## 分析指令
{instruction}
"""


def _prepare_data(data_json: str) -> str:
    """Parse and format the input data for analysis."""
    try:
        parsed = json.loads(data_json)
        # If it's a db_query result, extract the essential parts
        if isinstance(parsed, dict):
            columns = parsed.get("columns", [])
            rows = parsed.get("rows", [])
            row_count = parsed.get("row_count", len(rows))
            summary = f"列名: {columns}\n数据行数: {row_count}\n"
            if rows:
                # Show up to 50 rows for analysis context
                preview_rows = rows[:50]
                summary += "数据样本:\n"
                for i, row in enumerate(preview_rows):
                    summary += f"  行{i+1}: {json.dumps(row, ensure_ascii=False)}\n"
                if len(rows) > 50:
                    summary += f"  ... (省略 {len(rows) - 50} 行)\n"
            return summary
        # Fallback: pretty print
        return json.dumps(parsed, indent=2, ensure_ascii=False)
    except (json.JSONDecodeError, TypeError):
        return data_json


@tool("data_analysis", parse_docstring=True)
async def data_analysis_tool(data_json: str, instruction: str) -> str:
    """对查询结果进行数据分析。使用 LLM 对结构化数据进行分析，支持汇总、同比环比、趋势判断、占比排名等。

    Args:
        data_json: JSON 格式的查询结果（来自 db_query 工具的返回值）。
        instruction: 分析指令，如"计算同比增速"、"按业务线分组汇总利润并排名"、"判断趋势并指出异常"。
    """
    try:
        from deerflow.models import create_chat_model
        from langchain_core.messages import HumanMessage, SystemMessage
    except ImportError:
        return json.dumps({"error": "无法加载模型模块"}, ensure_ascii=False)

    # Prepare data context
    data_context = _prepare_data(data_json)
    system_prompt = ANALYSIS_SYSTEM_PROMPT.format(data=data_context, instruction=instruction)

    try:
        llm = create_chat_model(name=None, thinking_enabled=False, attach_tracing=False)
        response = await llm.ainvoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"请对以上数据进行分析：{instruction}"),
        ])
        return response.content

    except Exception as e:
        logger.error("Data analysis failed: %s", e)
        # Fallback: use duckdb for basic stats (offload sync DuckDB to thread)
        try:
            return await asyncio.to_thread(_duckdb_fallback_analysis, data_json, instruction)
        except Exception as e2:
            return f"分析失败: {e!s}\n回退分析也失败: {e2!s}"


def _duckdb_fallback_analysis(data_json: str, instruction: str) -> str:
    """Fallback analysis using DuckDB when LLM is unavailable."""
    import duckdb

    parsed = json.loads(data_json)
    if isinstance(parsed, dict) and "rows" in parsed:
        rows = parsed["rows"]
        columns = parsed.get("columns", [])
    else:
        return "数据格式无法解析"

    if not rows:
        return "无数据可供分析"

    # Load into duckdb
    con = duckdb.connect(":memory:")
    con.execute("CREATE TABLE data AS SELECT * FROM read_json_auto(?)", [json.dumps(rows)])

    # Basic stats
    result_parts = ["## DuckDB 快速分析\n"]

    # Numeric column stats
    for col in columns:
        try:
            stats = con.execute(f"""
                SELECT
                    COUNT(*) as cnt,
                    AVG("{col}") as avg_val,
                    MIN("{col}") as min_val,
                    MAX("{col}") as max_val,
                    SUM("{col}") as sum_val
                FROM data
                WHERE TRY_CAST("{col}" AS DOUBLE) IS NOT NULL
            """).fetchone()
            if stats and stats[1] is not None:
                result_parts.append(
                    f"- **{col}**: 总计={stats[4]:.2f}, 均值={stats[1]:.2f}, "
                    f"最小={stats[2]:.2f}, 最大={stats[3]:.2f}, 记录数={stats[0]}"
                )
        except Exception:
            pass

    con.close()
    return "\n".join(result_parts)
