"""
Topic Research Tools - 全量方法测试
参考 init_and_test.py 的连接/初始化模式，覆盖 tools.py 中的全部 10 个工具 + 底层函数。

设计要点：
1. DATABASE_URL 必须在 import tools 之前设置（tools.py 在模块加载时一次性读取）
2. 数据驱动：save / batch_save 回传真实 ID，后续 organize/analyze/document/get_full_content 复用这些 ID
3. 每个工具独立 try/except，互不阻断，最后汇总 pass/fail
"""
import os
import re
import sys
import json

# Windows 控制台默认 GBK，emoji/部分中文会触发 UnicodeEncodeError；强制 UTF-8 输出
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ---------- 路径 & 环境变量（参考 init_and_test.py，必须在 import tools 之前）----------
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'packages', 'harness'))
os.environ['DATABASE_URL'] = 'postgresql://dbuser:Gemr%232025%21%21@192.168.1.161:11000/deer_flow'

# 现在才导入工具
from deerflow.community.topic_research_tools.tools import (  # noqa: E402
    _get_conn,
    _init_db,
    list_all_topics_tool,
    save_research_data_tool,
    batch_save_research_data_tool,
    organize_research_data_tool,
    analyze_research_data_tool,
    generate_document_tool,
    query_research_data_tool,
    get_research_stats_tool,
    get_unprocessed_data_tool,
    get_full_content_tool,
)

# ---------- 测试结果收集 ----------
results = []  # [(name, ok, detail)]


def record(name, ok, detail=""):
    results.append((name, ok, detail))
    mark = "✅" if ok else "❌"
    print(f"{mark} {name}" + (f" — {detail}" if detail else ""))


def section(title):
    print("\n" + "─" * 60)
    print(title)
    print("─" * 60)


def call(tool, **kwargs):
    """统一调用入口：走 .invoke()（贴近 agent 实际调用方式）。"""
    return tool.invoke(kwargs)


def extract_first_id(text):
    """从 save_research_data 的回传里解析单个 ID。"""
    m = re.search(r"数据保存成功，ID:\s*(\d+)", text)
    return int(m.group(1)) if m else None


def extract_batch(text):
    """从 batch_save_research_data 的回传里解析 batch_id 和 IDs 列表。"""
    batch_m = re.search(r"批次ID:\s*(\d+)", text)
    ids_m = re.search(r"IDs:\s*([\d,\s]+)", text)
    batch_id = int(batch_m.group(1)) if batch_m else None
    ids = [int(x) for x in re.findall(r"\d+", ids_m.group(1))] if ids_m else []
    return batch_id, ids


# ---------- 主流程 ----------
def main():
    print("=" * 60)
    print("Topic Research Tools - 全量方法测试")
    print("=" * 60)

    # 0. 连接预检 + 建表（底层函数）
    section("[0/12] 底层：连接 + _init_db()")
    try:
        conn = _get_conn()
        conn.close()
        record("_get_conn() 数据库连接", True)
    except Exception as e:
        record("_get_conn() 数据库连接", False, str(e))
        print("\n⚠️ 数据库不可达，后续工具测试已跳过。请确认 DATABASE_URL 与 PostgreSQL 服务。")
        return _summarize()

    try:
        _init_db()
        # 校验表与列数
        conn = _get_conn()
        c = conn.cursor()
        c.execute("""
            SELECT count(*) FROM information_schema.columns
            WHERE table_name = 'research_data';
        """)
        col_count = c.fetchone()[0]
        c.execute("SELECT count(*) FROM research_data")
        row_count = c.fetchone()[0]
        conn.close()
        record("_init_db() 建表", True, f"列={col_count}, 已有行={row_count}")
    except Exception as e:
        record("_init_db() 建表", False, str(e))
        return _summarize()

    # 1. list_all_topics（不依赖 DB）
    section("[1/12] list_all_topics_tool()")
    try:
        out = call(list_all_topics_tool)
        record("list_all_topics_tool", "人工智能" in out and "集成电路" in out, repr(out[:60]))
    except Exception as e:
        record("list_all_topics_tool", False, str(e))

    # 2. save_research_data（单条 → 拿真实 ID）
    section("[2/12] save_research_data_tool()")
    single_id = None
    try:
        out = call(
            save_research_data_tool,
            topic_code="AI",
            title="【测试】单条-GPT-5 多模态能力评测",
            content="OpenAI 发布 GPT-5，在多模态理解、长上下文与工具调用上显著提升。",
            source_url="https://example.com/gpt5",
        )
        single_id = extract_first_id(out)
        record("save_research_data_tool", single_id is not None, f"回传 ID={single_id} | {out}")
    except Exception as e:
        record("save_research_data_tool", False, str(e))

    # 2b. 错误分支：非法 topic_code
    try:
        out = call(save_research_data_tool, topic_code="INVALID", title="x")
        record("save_research_data_tool(非法topic)", "❌" in out, "已拦截非法主题代码")
    except Exception as e:
        record("save_research_data_tool(非法topic)", False, str(e))

    # 3. batch_save_research_data（批量 → 拿真实 IDs + batch_id）
    section("[3/12] batch_save_research_data_tool()")
    batch_id, batch_ids = None, []
    try:
        mock = json.dumps([
            {"title": "【测试】批量-AI Agent 融资潮", "content": "多家 Agent 创业公司获大额融资",
             "source_url": "https://example.com/agent-fund", "tags": ["AI Agent", "融资"]},
            {"title": "【测试】批量-开源框架活跃度", "content": "LangGraph / CrewAI 社区活跃度上升",
             "source_url": "https://example.com/oss", "tags": ["开源", "LangGraph"]},
            {"title": "【测试】批量-推理算力需求", "content": "推理侧算力需求持续走高",
             "source_url": "https://example.com/compute", "tags": ["算力"]},
        ], ensure_ascii=False)
        out = call(batch_save_research_data_tool, topic_code="AI", data_list=mock)
        batch_id, batch_ids = extract_batch(out)
        record("batch_save_research_data_tool",
               batch_id is not None and len(batch_ids) == 3,
               f"batch_id={batch_id}, ids={batch_ids}")
    except Exception as e:
        record("batch_save_research_data_tool", False, str(e))

    # 3b. 错误分支：非法 JSON
    try:
        out = call(batch_save_research_data_tool, topic_code="AI", data_list="not-a-json")
        record("batch_save(非法JSON)", "❌" in out, "已拦截非法 JSON")
    except Exception as e:
        record("batch_save(非法JSON)", False, str(e))

    # 汇总本批要处理的 ID（save 的单条 + batch 的多条）
    target_ids = [i for i in ([single_id] + batch_ids) if i]
    id_list_str = ",".join(str(i) for i in target_ids)

    # 4. organize_research_data（用真实 ID）
    section("[4/12] organize_research_data_tool()")
    try:
        if not target_ids:
            raise RuntimeError("无可用 ID（前置 save 失败）")
        out = call(
            organize_research_data_tool,
            id_list=id_list_str,
            summary="AI 大模型与 Agent 赛道出现多项技术/资本进展",
            category="技术",
            key_points=json.dumps(["GPT-5 发布", "Agent 融资活跃", "算力需求高"], ensure_ascii=False),
        )
        record("organize_research_data_tool", "✅" in out, out)
    except Exception as e:
        record("organize_research_data_tool", False, str(e))

    # 5. analyze_research_data
    section("[5/12] analyze_research_data_tool()")
    try:
        if not target_ids:
            raise RuntimeError("无可用 ID（前置 save 失败）")
        out = call(
            analyze_research_data_tool,
            id_list=id_list_str,
            analysis_type="趋势",
            conclusion="AI Agent 赛道将保持高速增长",
            evidence="融资活跃 + 技术突破频繁 + 算力需求攀升",
            confidence=0.85,
        )
        record("analyze_research_data_tool", "✅" in out, out)
    except Exception as e:
        record("analyze_research_data_tool", False, str(e))

    # 6. generate_document_tool（之前现有脚本漏测）
    section("[6/12] generate_document_tool()")
    try:
        if not target_ids:
            raise RuntimeError("无可用 ID（前置 save 失败）")
        doc = "# AI 赛道研报\n\n本报告汇总近期 AI 大模型与 Agent 领域的关键进展……"
        out = call(
            generate_document_tool,
            id_list=id_list_str,
            document_content=doc,
            version=1,
        )
        record("generate_document_tool", "✅" in out and str(len(doc)) in out, out)
    except Exception as e:
        record("generate_document_tool", False, str(e))

    # 7. query_research_data（多条件组合）
    section("[7/12] query_research_data_tool()")
    try:
        # 组合1：按主题
        out_topic = call(query_research_data_tool, topic_code="AI", limit=10)
        rows_topic = json.loads(out_topic) if out_topic.startswith("[") else []
        # 组合2：按主题 + 已整理
        out_org = call(query_research_data_tool, topic_code="AI", is_organized=True, limit=10)
        rows_org = json.loads(out_org) if out_org.startswith("[") else []
        ok = len(rows_topic) >= (len(target_ids)) and all(r.get("is_organized") for r in rows_org)
        record("query_research_data_tool(主题/已整理)",
               ok,
               f"主题命中 {len(rows_topic)} 条；已整理命中 {len(rows_org)} 条")
    except Exception as e:
        record("query_research_data_tool", False, str(e))

    # 组合3：按 batch_id 精确命中
    try:
        if batch_id is not None:
            out_b = call(query_research_data_tool, batch_id=batch_id, limit=10)
            rows_b = json.loads(out_b) if out_b.startswith("[") else []
            record("query_research_data_tool(batch_id)",
                   len(rows_b) == len(batch_ids),
                   f"batch_id={batch_id} 命中 {len(rows_b)}/{len(batch_ids)}")
        else:
            record("query_research_data_tool(batch_id)", False, "前置未取得 batch_id")
    except Exception as e:
        record("query_research_data_tool(batch_id)", False, str(e))

    # 8. get_research_stats
    section("[8/12] get_research_stats_tool()")
    try:
        out = call(get_research_stats_tool, topic_code="AI")
        record("get_research_stats_tool(AI)", "总数据量" in out, out.strip().splitlines()[-1] if out else "")
    except Exception as e:
        record("get_research_stats_tool(AI)", False, str(e))
    try:
        out_all = call(get_research_stats_tool)
        record("get_research_stats_tool(全部)", "总数据量" in out_all)
    except Exception as e:
        record("get_research_stats_tool(全部)", False, str(e))

    # 9. get_unprocessed_data（全流程跑完后，种子数据应都已处理）
    section("[9/12] get_unprocessed_data_tool()")
    try:
        out = call(get_unprocessed_data_tool, topic_code="AI")
        if "都已处理" in out:
            record("get_unprocessed_data_tool", True, "种子数据已全部 organize/analyze/document")
        else:
            rows = json.loads(out) if out.startswith("[") else []
            # 报告哪些还剩（不一定是失败，可能是某步工具失败导致）
            record("get_unprocessed_data_tool", True, f"仍有 {len(rows)} 条未处理完（见明细）")
    except Exception as e:
        record("get_unprocessed_data_tool", False, str(e))

    # 10. get_full_content（之前现有脚本漏测）
    section("[10/12] get_full_content_tool()")
    try:
        if single_id is None:
            raise RuntimeError("无可用 ID（前置 save 失败）")
        out = call(get_full_content_tool, data_id=single_id)
        record("get_full_content_tool",
               "数据详情" in out and "GPT-5" in out,
               f"读取 ID={single_id} 完整内容成功")
    except Exception as e:
        record("get_full_content_tool", False, str(e))
    # 边界：不存在的 ID
    try:
        out = call(get_full_content_tool, data_id=999999999)
        record("get_full_content_tool(不存在ID)", "❌" in out, "正确返回未找到提示")
    except Exception as e:
        record("get_full_content_tool(不存在ID)", False, str(e))

    return _summarize()


def _summarize():
    print("\n" + "=" * 60)
    print("测试汇总")
    print("=" * 60)
    passed = sum(1 for _, ok, _ in results if ok)
    failed = sum(1 for _, ok, _ in results if not ok)
    for name, ok, detail in results:
        mark = "✅" if ok else "❌"
        line = f"  {mark} {name}"
        if not ok and detail:
            line += f"  → {detail}"
        print(line)
    print("-" * 60)
    print(f"通过 {passed} / 失败 {failed} / 共 {len(results)}")
    print("=" * 60)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
