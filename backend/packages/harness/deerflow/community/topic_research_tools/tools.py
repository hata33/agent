"""
固定主题研报SQL工具集 - 大宽表版本
支持3个固定主题：人工智能、数字新基建、集成电路
"""
import os
import json
from datetime import datetime
from langchain.tools import tool

# 从 .env 读取 DATABASE_URL
DATABASE_URL = os.getenv("DATABASE_URL", "sii_eosts_uatpostgresql://dbuser:Gemr%232025%21%21@192.168.1.161:11000/deer_flow")

# 固定的3个主题
TOPIC_IDS = {
    "AI": "人工智能",
    "DIGITAL_INFRA": "数字新基建",
    "IC": "集成电路"
}

# PostgreSQL 连接函数
def _get_conn():
    """获取数据库连接"""
    try:
        import psycopg2
        return psycopg2.connect(DATABASE_URL)
    except ImportError:
        raise ImportError("❌ 需要安装 psycopg2：pip install psycopg2-binary")

def _get_dict_cursor(conn):
    """获取字典游标（用于返回字典格式的结果）"""
    try:
        from psycopg2.extras import RealDictCursor
        # psycopg2 connection.cursor() 的关键字参数是 cursor_factory（不是 cursor）
        # 传错关键字会抛 TypeError，原 except ImportError 接不住，需一并兜底
        return conn.cursor(cursor_factory=RealDictCursor)
    except (ImportError, TypeError):
        # 如果 RealDictCursor 不可用或游标工厂不支持，返回普通游标
        return conn.cursor()

# ==================== 初始化表 ====================

def _init_db():
    """初始化大宽表"""
    conn = _get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS research_data (
            id SERIAL PRIMARY KEY,
            topic_id TEXT NOT NULL,

            -- 原始信息（收集阶段）
            title TEXT,
            content TEXT,
            source_url TEXT,
            collect_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            -- 整理阶段
            is_organized BOOLEAN DEFAULT FALSE,
            organize_time TIMESTAMP,
            summary TEXT,
            category TEXT,
            key_points TEXT,

            -- 分析阶段
            is_analyzed BOOLEAN DEFAULT FALSE,
            analyze_time TIMESTAMP,
            analysis_type TEXT,
            conclusion TEXT,
            evidence TEXT,
            confidence REAL DEFAULT 0.8,

            -- 文档阶段
            is_documented BOOLEAN DEFAULT FALSE,
            document_time TIMESTAMP,
            document_content TEXT,
            document_version INTEGER DEFAULT 1,

            -- 关联字段
            batch_id INTEGER,
            parent_id INTEGER,
            tags TEXT,
            extra_metadata TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_research_topic ON research_data(topic_id);
        CREATE INDEX IF NOT EXISTS idx_research_batch ON research_data(batch_id);
        CREATE INDEX IF NOT EXISTS idx_research_organized ON research_data(is_organized);
        CREATE INDEX IF NOT EXISTS idx_research_analyzed ON research_data(is_analyzed);
        CREATE INDEX IF NOT EXISTS idx_research_documented ON research_data(is_documented);
    """)

    conn.commit()
    conn.close()

# ==================== 收集工具 ====================

@tool("save_research_data", parse_docstring=True)
def save_research_data_tool(
    topic_code: str,
    title: str = "",
    content: str = "",
    source_url: str = ""
) -> str:
    """
    收集原始数据 - 写入大宽表

    Args:
        topic_code: 主题代码（AI/DIGITAL_INFRA/IC）
        title: 信息标题
        content: 信息内容
        source_url: 来源URL（可选）

    Returns:
        写入结果（包含ID）

    Example:
        save_research_data(topic_code="AI", title="GPT-5发布", content="...")
    """
    if topic_code not in TOPIC_IDS:
        return f"❌ 主题代码错误，必须是：{', '.join(TOPIC_IDS.keys())}"

    topic_id = TOPIC_IDS[topic_code]

    _init_db()
    conn = _get_conn()
    c = conn.cursor()

    c.execute("""
        INSERT INTO research_data (topic_id, title, content, source_url)
        VALUES (%s, %s, %s, %s)
        RETURNING id
    """, (topic_id, title, content, source_url))

    row_id = c.fetchone()[0]
    conn.commit()
    conn.close()

    return f"✅ [{topic_id}] 数据保存成功，ID: {row_id}"

@tool("batch_save_research_data", parse_docstring=True)
def batch_save_research_data_tool(
    topic_code: str,
    data_list: str
) -> str:
    """
    批量收集数据

    Args:
        topic_code: 主题代码（AI/DIGITAL_INFRA/IC）
        data_list: JSON数组字符串

    Returns:
        批量写入结果
    """
    if topic_code not in TOPIC_IDS:
        return f"❌ 主题代码错误，必须是：{', '.join(TOPIC_IDS.keys())}"

    try:
        items = json.loads(data_list)
        if not isinstance(items, list):
            return "❌ data_list 必须是JSON数组"
    except json.JSONDecodeError:
        return "❌ data_list JSON格式错误"

    if not items:
        return "❌ 数据列表为空"

    topic_id = TOPIC_IDS[topic_code]
    batch_id = int(datetime.now().timestamp())

    _init_db()
    conn = _get_conn()
    c = conn.cursor()

    success_count = 0
    ids = []

    for item in items:
        title = item.get("title", "")
        content = item.get("content", "")
        source_url = item.get("source_url", "")
        tags = json.dumps(item.get("tags", []), ensure_ascii=False)
        extra_metadata = json.dumps(item.get("extra_metadata", {}), ensure_ascii=False)

        c.execute("""
            INSERT INTO research_data (topic_id, title, content, source_url, batch_id, tags, extra_metadata)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (topic_id, title, content, source_url, batch_id, tags, extra_metadata))

        ids.append(str(c.fetchone()[0]))
        success_count += 1

    conn.commit()
    conn.close()

    return f"✅ [{topic_id}] 批量保存成功：{success_count} 条，批次ID: {batch_id}，IDs: {', '.join(ids)}"

# ==================== 整理工具 ====================

@tool("organize_research_data", parse_docstring=True)
def organize_research_data_tool(
    id_list: str,
    summary: str,
    category: str,
    key_points: str
) -> str:
    """
    整理数据 - 更新整理字段

    Args:
        id_list: 要整理的数据ID（单个ID或逗号分隔的多个ID）
        summary: 摘要（200字以内）
        category: 分类标签
        key_points: 关键点（JSON数组字符串）

    Returns:
        整理结果
    """
    ids = [int(x.strip()) for x in id_list.split(",") if x.strip()]
    if not ids:
        return "❌ 至少指定一个ID"

    _init_db()
    conn = _get_conn()
    c = conn.cursor()

    placeholders = ",".join(["%s"] * len(ids))
    c.execute(f"SELECT id, is_organized FROM research_data WHERE id IN ({placeholders})", ids)
    rows = c.fetchall()
    already_organized = [row[0] for row in rows if row[1]]

    c.execute(f"""
        UPDATE research_data
        SET is_organized = TRUE, organize_time = CURRENT_TIMESTAMP, summary = %s, category = %s, key_points = %s
        WHERE id IN ({placeholders})
    """, (summary, category, key_points, *ids))

    updated_count = c.rowcount
    conn.commit()
    conn.close()

    result = f"✅ 整理成功：{updated_count} 条"
    if already_organized:
        result += f"（其中 {len(already_organized)} 条已整理过，已覆盖）"
    result += f"，IDs: {', '.join(map(str, ids))}"

    return result

# ==================== 分析工具 ====================

@tool("analyze_research_data", parse_docstring=True)
def analyze_research_data_tool(
    id_list: str,
    analysis_type: str,
    conclusion: str,
    evidence: str,
    confidence: float = 0.8
) -> str:
    """
    分析数据 - 更新分析字段

    Args:
        id_list: 要分析的数据ID（单个ID或逗号分隔的多个ID）
        analysis_type: 分析类型（SWOT/趋势/风险/竞争）
        conclusion: 分析结论
        evidence: 支撑证据
        confidence: 置信度（0-1）

    Returns:
        分析结果
    """
    ids = [int(x.strip()) for x in id_list.split(",") if x.strip()]
    if not ids:
        return "❌ 至少指定一个ID"

    _init_db()
    conn = _get_conn()
    c = conn.cursor()

    placeholders = ",".join(["%s"] * len(ids))
    c.execute(f"SELECT id, is_analyzed FROM research_data WHERE id IN ({placeholders})", ids)
    rows = c.fetchall()
    already_analyzed = [row[0] for row in rows if row[1]]

    c.execute(f"""
        UPDATE research_data
        SET is_analyzed = TRUE, analyze_time = CURRENT_TIMESTAMP, analysis_type = %s, conclusion = %s, evidence = %s, confidence = %s
        WHERE id IN ({placeholders})
    """, (analysis_type, conclusion, evidence, confidence, *ids))

    updated_count = c.rowcount
    conn.commit()
    conn.close()

    result = f"✅ 分析成功：{updated_count} 条"
    if already_analyzed:
        result += f"（其中 {len(already_analyzed)} 条已分析过，已覆盖）"
    result += f"，IDs: {', '.join(map(str, ids))}"

    return result

# ==================== 文档工具 ====================

@tool("generate_document", parse_docstring=True)
def generate_document_tool(
    id_list: str,
    document_content: str,
    version: int = 1
) -> str:
    """
    生成文档 - 更新文档字段

    Args:
        id_list: 要生成文档的数据ID（单个ID或逗号分隔的多个ID）
        document_content: 文档内容
        version: 版本号

    Returns:
        文档生成结果
    """
    ids = [int(x.strip()) for x in id_list.split(",") if x.strip()]
    if not ids:
        return "❌ 至少指定一个ID"

    _init_db()
    conn = _get_conn()
    c = conn.cursor()

    placeholders = ",".join(["%s"] * len(ids))
    c.execute(f"SELECT id, is_documented FROM research_data WHERE id IN ({placeholders})", ids)
    rows = c.fetchall()
    already_documented = [row[0] for row in rows if row[1]]

    c.execute(f"""
        UPDATE research_data
        SET is_documented = TRUE, document_time = CURRENT_TIMESTAMP, document_content = %s, document_version = %s
        WHERE id IN ({placeholders})
    """, (document_content, version, *ids))

    updated_count = c.rowcount
    conn.commit()
    conn.close()

    result = f"✅ 文档生成成功：{updated_count} 条"
    if already_documented:
        result += f"（其中 {len(already_documented)} 条已生成过，已覆盖）"
    result += f"，IDs: {', '.join(map(str, ids))}"
    result += f"，字数: {len(document_content)}"

    return result

# ==================== 查询工具 ====================

@tool("query_research_data", parse_docstring=True)
def query_research_data_tool(
    topic_code: str = None,
    batch_id: int = None,
    is_organized: bool = None,
    is_analyzed: bool = None,
    is_documented: bool = None,
    category: str = None,
    tag: str = None,
    limit: int = 50
) -> str:
    """
    灵活查询研究数据

    Args:
        topic_code: 主题代码（可选）
        batch_id: 批次ID（可选）
        is_organized: 是否已整理（可选）
        is_analyzed: 是否已分析（可选）
        is_documented: 是否已生成文档（可选）
        category: 分类筛选（可选）
        tag: 标签筛选（可选）
        limit: 返回条数限制（默认50）

    Returns:
        查询结果（JSON格式）
    """
    _init_db()
    conn = _get_conn()
    c = _get_dict_cursor(conn)

    conditions = []
    params = []

    if topic_code:
        if topic_code not in TOPIC_IDS:
            return f"❌ 主题代码错误，必须是：{', '.join(TOPIC_IDS.keys())}"
        conditions.append("topic_id = %s")
        params.append(TOPIC_IDS[topic_code])

    if batch_id is not None:
        conditions.append("batch_id = %s")
        params.append(batch_id)

    if is_organized is not None:
        conditions.append("is_organized = %s")
        params.append(is_organized)

    if is_analyzed is not None:
        conditions.append("is_analyzed = %s")
        params.append(is_analyzed)

    if is_documented is not None:
        conditions.append("is_documented = %s")
        params.append(is_documented)

    if category:
        conditions.append("category = %s")
        params.append(category)

    if tag:
        conditions.append("tags::text LIKE %s")
        params.append(f'%"{tag}"%')

    where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""

    query = f"""
        SELECT
            id, topic_id, title,
            LEFT(content, 200) as content_preview,
            is_organized, organize_time, summary, category, key_points,
            is_analyzed, analyze_time, analysis_type, conclusion, confidence,
            is_documented, document_time, LEFT(document_content, 200) as document_preview,
            batch_id, tags, collect_time
        FROM research_data
        {where_clause}
        ORDER BY id DESC
        LIMIT %s
    """
    params.append(limit)

    c.execute(query, params)
    rows = c.fetchall()
    conn.close()

    if not rows:
        return "📭 未找到匹配的数据"

    result = []
    for row in rows:
        result.append({
            "id": row["id"],
            "topic": row["topic_id"],
            "title": row["title"],
            "content_preview": row["content_preview"],
            "is_organized": row["is_organized"],
            "summary": row["summary"],
            "category": row["category"],
            "is_analyzed": row["is_analyzed"],
            "analysis_type": row["analysis_type"],
            "conclusion": row["conclusion"],
            "confidence": row["confidence"],
            "is_documented": row["is_documented"],
            "batch_id": row["batch_id"],
            "tags": row["tags"]
        })

    return json.dumps(result, ensure_ascii=False, indent=2)

# ==================== 统计工具 ====================

@tool("get_research_stats", parse_docstring=True)
def get_research_stats_tool(
    topic_code: str = None
) -> str:
    """
    获取研究数据统计

    Args:
        topic_code: 主题代码（可选，不传则统计所有）

    Returns:
        统计信息
    """
    _init_db()
    conn = _get_conn()
    c = conn.cursor()

    if topic_code:
        if topic_code not in TOPIC_IDS:
            return f"❌ 主题代码错误，必须是：{', '.join(TOPIC_IDS.keys())}"
        topic_id = TOPIC_IDS[topic_code]
        filter_condition = f"WHERE topic_id = '{topic_id}'"
        title = f"[{topic_id}]"
    else:
        filter_condition = ""
        title = "[全部主题]"

    c.execute(f"""
        SELECT
            COUNT(*) as total,
            SUM(CASE WHEN is_organized THEN 1 ELSE 0 END) as organized_count,
            SUM(CASE WHEN is_analyzed THEN 1 ELSE 0 END) as analyzed_count,
            SUM(CASE WHEN is_documented THEN 1 ELSE 0 END) as documented_count,
            COUNT(DISTINCT batch_id) as batch_count
        FROM research_data
        {filter_condition}
    """)

    row = c.fetchone()
    total = row[0] or 0

    return f"""
📊 研究数据统计 {title}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
总数据量:   {total} 条
已整理:     {row[1] or 0} 条 ({row[1]/total*100:.1f}% if total > 0 else 0%)
已分析:     {row[2] or 0} 条 ({row[2]/total*100:.1f}% if total > 0 else 0%)
已生成文档: {row[3] or 0} 条 ({row[3]/total*100:.1f}% if total > 0 else 0%)
批次数量:   {row[4] or 0}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

@tool("get_unprocessed_data", parse_docstring=True)
def get_unprocessed_data_tool(
    topic_code: str = None
) -> str:
    """
    获取未处理的数据（未整理、未分析、未生成文档）

    Args:
        topic_code: 主题代码（可选）

    Returns:
        未处理数据列表（JSON格式）
    """
    _init_db()
    conn = _get_conn()
    c = _get_dict_cursor(conn)

    conditions = []
    params = []

    if topic_code:
        if topic_code not in TOPIC_IDS:
            return f"❌ 主题代码错误，必须是：{', '.join(TOPIC_IDS.keys())}"
        conditions.append("topic_id = %s")
        params.append(TOPIC_IDS[topic_code])

    conditions.append("(is_organized = FALSE OR is_analyzed = FALSE OR is_documented = FALSE)")

    where_clause = "WHERE " + " AND ".join(conditions)

    c.execute(f"""
        SELECT
            id, topic_id, title,
            is_organized, is_analyzed, is_documented,
            collect_time
        FROM research_data
        {where_clause}
        ORDER BY id DESC
        LIMIT 100
    """, params)

    rows = c.fetchall()
    conn.close()

    if not rows:
        return "✅ 所有数据都已处理完成！"

    result = []
    for row in rows:
        status = []
        if not row["is_organized"]:
            status.append("待整理")
        if not row["is_analyzed"]:
            status.append("待分析")
        if not row["is_documented"]:
            status.append("待生成文档")

        result.append({
            "id": row["id"],
            "topic": row["topic_id"],
            "title": row["title"],
            "status": " | ".join(status)
        })

    return json.dumps(result, ensure_ascii=False, indent=2)

# ==================== 辅助工具 ====================

@tool("list_all_topics", parse_docstring=True)
def list_all_topics_tool() -> str:
    """列出所有主题"""
    result = "📋 所有主题概览\n\n"
    for code, name in TOPIC_IDS.items():
        result += f"• {name} ({code})\n"
    return result

@tool("get_full_content", parse_docstring=True)
def get_full_content_tool(
    data_id: int
) -> str:
    """
    获取完整数据内容（包括原始内容、整理、分析、文档）

    Args:
        data_id: 数据ID

    Returns:
        完整内容
    """
    _init_db()
    conn = _get_conn()
    c = _get_dict_cursor(conn)

    c.execute("SELECT * FROM research_data WHERE id = %s", (data_id,))
    row = c.fetchone()
    conn.close()

    if not row:
        return f"❌ 未找到 ID: {data_id}"

    result = f"""
📄 数据详情 (ID: {data_id})
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
主题: {row['topic_id']}
标题: {row['title']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【原始内容】
{row.get('content', '无')}

【整理信息】
状态: {'✅ 已整理' if row['is_organized'] else '❌ 未整理'}
摘要: {row.get('summary', '无')}
分类: {row.get('category', '无')}
关键点: {row.get('key_points', '无')}

【分析信息】
状态: {'✅ 已分析' if row['is_analyzed'] else '❌ 未分析'}
类型: {row.get('analysis_type', '无')}
结论: {row.get('conclusion', '无')}
证据: {row.get('evidence', '无')}
置信度: {row.get('confidence', '无')}

【文档内容】
状态: {'✅ 已生成' if row['is_documented'] else '❌ 未生成'}
内容:
{row.get('document_content', '无')}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

    return result
