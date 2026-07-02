"""
SQL Review Tool — Adversarial review of SQL queries and results.

Uses a separate LLM invocation to aggressively challenge the SQL query,
checking for wrong tables, missing filters, incorrect joins, and other
common failure modes.

Table definitions are loaded from review_tables.yaml (not hardcoded),
so changing databases only requires updating that YAML file.

Inspired by Anthropic's adversarial review:
"Employing a Claude skill to aggressively challenge all underlying assumptions
on a potential final answer increased accuracy by 6% within our eval set,
at the cost of 32% more tokens and 72% higher latency."
"""

import json
import logging
from pathlib import Path

import yaml
from langchain.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage

from deerflow.config import get_app_config

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Review tables config loading
# ---------------------------------------------------------------------------

_REVIEW_TABLES_CACHE: list[dict] | None = None
_REVIEW_TABLES_MTIME: float = 0.0


def _review_tables_yaml_path() -> Path:
    """Resolve review_tables.yaml path."""
    cfg = get_app_config().get_tool_config("sql_review")
    if cfg is not None and cfg.model_extra.get("tables_path"):
        return Path(cfg.model_extra["tables_path"])
    return Path(__file__).parent / "review_tables.yaml"


def _load_review_tables() -> list[dict]:
    """Load and cache review tables from YAML (auto-reload on file change)."""
    global _REVIEW_TABLES_CACHE, _REVIEW_TABLES_MTIME  # noqa: PLW0603

    yaml_path = _review_tables_yaml_path()
    if not yaml_path.exists():
        return []

    mtime = yaml_path.stat().st_mtime
    if _REVIEW_TABLES_CACHE is not None and mtime == _REVIEW_TABLES_MTIME:
        return _REVIEW_TABLES_CACHE

    with yaml_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    _REVIEW_TABLES_CACHE = data.get("tables", [])
    _REVIEW_TABLES_MTIME = mtime
    return _REVIEW_TABLES_CACHE


def _build_review_tables_section() -> str:
    """Build the 'known tables' section of the review prompt from YAML config."""
    tables = _load_review_tables()
    if not tables:
        return "（未配置规范表信息，请基于通用 SQL 最佳实践审查）"

    lines = ["| 表名 | 必须过滤条件 | 粒度 | 说明 |", "|------|-------------|------|------|"]
    for t in tables:
        table_name = t.get("table", "")
        filters = ", ".join(t.get("required_where", [])) or "无"
        grain = t.get("grain", "")
        desc = t.get("description", "")
        lines.append(f"| {table_name} | {filters} | {grain} | {desc} |")

    return "\n".join(lines)


ADVERSARIAL_REVIEW_PROMPT_TEMPLATE = """\
你是一个严格且敌对的 SQL 审查员。你的唯一目标是找出给定 SQL 查询中的问题。
你必须**假设 SQL 有问题**，除非你能逐一证明每个环节都是正确的。不要放过任何疑点。

## 审查维度

### 1. 表和字段正确性
- 是否使用了规范表？（参考下方表名列表）
- 字段名是否正确？是否存在字段名拼写错误？
- 是否使用了已废弃的字段？（如应用 v2 版本而非 v1）

### 2. 过滤条件完整性
- 是否缺少必要的 WHERE 条件？（参考下方各表的必须过滤条件）
- 时间范围是否与原始问题完全匹配？
- 是否遗漏了业务规则要求的排除条件？

### 3. JOIN 正确性
- JOIN 是否会导致行数膨胀？（检查两边的粒度/grain）
- JOIN 条件是否正确？是否漏了关联键？
- 是否需要 LEFT JOIN 而非 INNER JOIN？

### 4. 聚合正确性
- 聚合函数是否正确？（SUM vs COUNT vs AVG vs MAX）
- 分组（GROUP BY）是否完整？是否有字段在 SELECT 但未 GROUP BY？
- 是否存在除零风险？是否使用了 NULLIF？

### 5. 业务逻辑正确性
- SQL 返回的指标是否与用户问的一致？（如用户问净利润但 SQL 查的是利润总额）
- 同比/环比的计算窗口是否正确？（同比 = 去年同期，不是上月）
- 排名逻辑是否正确？并列情况如何处理？

### 6. 结果合理性
- 结果的数值量级是否符合业务常识？
- 是否存在 NULL 或 0 的异常？
- 如果有同比/环比，变化幅度是否合理？（超过 50% 的变化需警惕）

## 已知的规范表和必须过滤条件

{review_tables_section}

## 审查规则

1. **宁可误报，不可漏报** — 如果你不确定某个环节是否正确，标记为问题
2. **逐条验证** — 不要笼统说"看起来没问题"，必须逐一检查每个维度
3. **给出具体修复建议** — 如果发现问题，给出具体的 SQL 修改建议
4. **关注高风险项** — 缺少 filter > JOIN 膨胀 > 聚合错误 > 显示格式

## 原始问题
{question}

## 待审查的 SQL
```sql
{sql}
```

## 查询结果摘要
{results_summary}

## 输出格式

严格返回 JSON（不要 markdown 代码块包裹）：

{{
  "passed": true 或 false,
  "confidence": "high" 或 "medium" 或 "low",
  "issues": [
    {{
      "severity": "critical" 或 "warning" 或 "info",
      "dimension": "表字段|过滤条件|JOIN|聚合|业务逻辑|结果合理性",
      "description": "问题的具体描述",
      "evidence": "为什么认为这是个问题",
      "suggestion": "修复建议（具体的 SQL 修改）"
    }}
  ],
  "summary": "一句话总结审查结论"
}}

如果没有发现任何问题，issues 为空数组，passed 为 true。
只要有一个 critical 级别的问题，passed 必须为 false。
"""


def _prepare_results_summary(results: str) -> str:
    """Extract a concise summary from query results for review context."""
    try:
        parsed = json.loads(results)
        if isinstance(parsed, dict):
            row_count = parsed.get("row_count", 0)
            returned = parsed.get("returned_rows", 0)
            truncated = parsed.get("truncated", False)
            columns = parsed.get("columns", [])
            rows = parsed.get("rows", [])

            summary_parts = [f"列: {columns}", f"总行数: {row_count}"]
            if truncated:
                summary_parts.append(f"（已截断，返回 {returned} 行）")

            if rows:
                # Show first 5 rows
                preview_rows = rows[:5]
                summary_parts.append("数据预览:")
                for i, row in enumerate(preview_rows):
                    summary_parts.append(f"  行{i + 1}: {json.dumps(row, ensure_ascii=False)}")
                if len(rows) > 5:
                    summary_parts.append(f"  ... (省略 {len(rows) - 5} 行)")

            return "\n".join(summary_parts)
        return results[:1000]
    except (json.JSONDecodeError, TypeError):
        return results[:1000]


@tool("sql_review", parse_docstring=True)
async def sql_review_tool(question: str, sql: str, results: str = "") -> str:
    """对 SQL 查询进行对抗性审查。使用独立的 LLM 严格检查 SQL 的正确性，找出错误的表、遗漏的过滤条件、JOIN 膨胀等问题。

    在向用户呈现查询结果前，必须调用此工具审查 SQL。如果审查未通过，修复 SQL 后重新执行并重新审查。

    Args:
        question: 用户的原始问题（自然语言）。
        sql: 待审查的 SQL 语句。
        results: 查询结果的 JSON 字符串（来自 db_query 或 metric_query 的返回值）。可选，但强烈建议提供以便检查结果合理性。
    """
    try:
        from deerflow.models import create_chat_model
    except ImportError:
        return json.dumps({"error": "无法加载模型模块"}, ensure_ascii=False)

    # Prepare review context
    results_summary = _prepare_results_summary(results) if results else "（未提供查询结果）"

    # Build review tables section from YAML config
    review_tables_section = _build_review_tables_section()

    # Determine model
    config = get_app_config().get_tool_config("sql_review")
    model_name = None
    if config is not None:
        model_name = config.model_extra.get("model", None)

    system_prompt = ADVERSARIAL_REVIEW_PROMPT_TEMPLATE.format(
        review_tables_section=review_tables_section,
        question=question,
        sql=sql,
        results_summary=results_summary,
    )

    try:
        llm = create_chat_model(name=model_name, thinking_enabled=False, attach_tracing=False)
        response = await llm.ainvoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content="请严格按照输出格式要求，返回 JSON 格式的审查结果。"),
        ])

        # Parse the response
        content = response.content.strip()

        # Clean markdown code block wrapping if present
        if content.startswith("```"):
            import re
            content = re.sub(r"^```(?:json)?\s*", "", content)
            content = re.sub(r"\s*```$", "", content)

        # Validate JSON
        try:
            review_result = json.loads(content)
        except json.JSONDecodeError:
            # Try to extract JSON from text
            import re
            json_match = re.search(r"\{[\s\S]*\}", content)
            if json_match:
                review_result = json.loads(json_match.group())
            else:
                return json.dumps({
                    "error": "审查结果解析失败",
                    "raw_response": content[:500],
                    "passed": False,
                }, ensure_ascii=False)

        # Add metadata
        review_result["reviewed_sql"] = sql
        review_result["source"] = "adversarial_review"

        return json.dumps(review_result, indent=2, ensure_ascii=False)

    except Exception as e:
        logger.error("SQL review failed: %s", e)
        return json.dumps({
            "error": f"审查执行失败: {e!s}",
            "passed": False,
            "issues": [{
                "severity": "warning",
                "dimension": "系统",
                "description": "对抗性审查未能执行，建议人工验证 SQL 正确性",
                "evidence": str(e),
                "suggestion": "请人工检查 SQL 是否正确",
            }],
        }, ensure_ascii=False)
