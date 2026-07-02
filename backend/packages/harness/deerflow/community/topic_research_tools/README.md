# Topic Research Tools - 完整使用指南

固定主题研报SQL工具集，支持完整的研究数据生命周期管理。

## 📋 目录

- [快速开始](#快速开始)
- [功能概述](#功能概述)
- [支持的主题](#支持的主题)
- [工具列表](#工具列表)
- [重要说明](#重要说明)
- [典型工作流](#典型工作流)
- [在Agent中使用](#在agent中使用)
- [故障排除](#故障排除)

---

## 🚀 快速开始

### 1. 确认 PostgreSQL 连接

确保 `.env` 文件中包含：

```bash
DATABASE_URL=postgresql://postgres:postgres123@localhost:5433/postgres
```

### 2. 安装依赖

```bash
cd backend
pip install psycopg2-binary
```

**注意**：Agent 调用工具时**不需要安装任何依赖**。数据库连接已自动配置。

### 3. 运行测试

```bash
cd backend
python test_research_tools.py
```

如果所有测试通过，说明工具已正常工作！

---

## 📊 功能概述

这是一套专门用于**固定主题研究工作流**的数据库工具集，支持：

- **收集阶段**：原始数据入库（单条/批量）
- **整理阶段**：数据清洗、摘要、分类
- **分析阶段**：SWOT分析、趋势分析、风险分析
- **文档阶段**：生成最终研报
- **查询阶段**：灵活查询和统计

---

## 🎯 支持的主题

| 主题代码 | 主题名称 | 说明 |
|---------|---------|------|
| `AI` | 人工智能 | AI Agent、大模型、算力基础设施等 |
| `DIGITAL_INFRA` | 数字新基建 | 5G、云计算、数据中心等 |
| `IC` | 集成电路 | 芯片设计、制造、封装测试等 |

---

## 🛠️ 工具列表

### ⭐ 重点工具：批量数据保存

#### `batch_save_research_data` - 批量数据保存

**用途**：立即批量保存研究数据到数据库

**直接调用即可，无需任何准备工作**。这是最常用的数据收集工具。

**参数**：
- `topic_code` (必需): 主题代码（AI/DIGITAL_INFRA/IC）
- `data_list` (必需): JSON数组字符串

**data_list 格式**：
```json
[
  {
    "title": "信息标题",
    "content": "信息内容",
    "source_url": "来源URL（可选）",
    "tags": ["标签1", "标签2"],
    "extra_metadata": {"key": "value"}
  }
]
```

**示例**：
```python
batch_save_research_data(
    topic_code="AI",
    data_list='[{"title":"GPT-5发布","content":"OpenAI宣布...","tags":["GPT","大模型"]}]'
)
```

**返回**：
```
✅ [人工智能] 批量保存成功：3 条，批次ID: 1234567890，IDs: 124, 125, 126
```

**重要说明**：
- ✅ 数据库连接已自动配置
- ✅ 不需要安装任何依赖
- ✅ 不需要检查环境
- ❌ 不要在调用此工具之前做任何准备工作
- ❌ 不要安装 psycopg2 或其他数据库驱动

---

### 数据收集工具

#### 1. `save_research_data` - 单条数据保存

**用途**：立即保存单条研究数据到数据库

**直接调用即可，无需任何准备工作**。

**参数**：
- `topic_code` (必需): 主题代码（AI/DIGITAL_INFRA/IC）
- `title` (必需): 信息标题
- `content` (必需): 信息内容
- `source_url` (可选): 来源URL

**示例**：
```python
save_research_data(
    topic_code="AI",
    title="GPT-5发布",
    content="OpenAI宣布GPT-5即将发布...",
    source_url="https://example.com/news/gpt5"
)
```

**返回**：
```
✅ [人工智能] 数据保存成功，ID: 123
```

---

### 数据整理工具

#### 2. `organize_research_data` - 数据整理

**用途**：立即更新研究数据的整理字段

**直接调用即可，无需任何准备工作**。

**参数**：
- `id_list` (必需): 数据ID，单个ID或逗号分隔的多个ID（例如："1" 或 "1,2,3"）
- `summary` (必需): 摘要（200字以内）
- `category` (必需): 分类标签
- `key_points` (必需): 关键点，JSON数组字符串

**示例**：
```python
organize_research_data(
    id_list="124,125,126",
    summary="AI大模型领域出现多项技术突破",
    category="技术",
    key_points='["GPT-5即将发布", "开源框架活跃度提升"]'
)
```

**返回**：
```
✅ 整理成功：3 条，IDs: 124, 125, 126
```

---

### 数据分析工具

#### 3. `analyze_research_data` - 数据分析

**用途**：立即更新研究数据的分析字段

**直接调用即可，无需任何准备工作**。

**参数**：
- `id_list` (必需): 数据ID，单个ID或逗号分隔的多个ID
- `analysis_type` (必需): 分析类型（SWOT/趋势/风险/竞争）
- `conclusion` (必需): 分析结论
- `evidence` (必需): 支撑证据
- `confidence` (可选): 置信度（0-1之间的浮点数，默认0.8）

**示例**：
```python
analyze_research_data(
    id_list="124,125,126",
    analysis_type="趋势",
    conclusion="AI Agent赛道将保持高速增长",
    evidence="多家创业公司获得大额融资",
    confidence=0.85
)
```

**返回**：
```
✅ 分析成功：3 条，IDs: 124, 125, 126
```

---

### 文档生成工具

#### 4. `generate_document` - 文档生成

**用途**：立即更新研究数据的文档字段

**直接调用即可，无需任何准备工作**。

**参数**：
- `id_list` (必需): 数据ID，单个ID或逗号分隔的多个ID
- `document_content` (必需): 文档内容（Markdown格式）
- `version` (可选): 版本号（整数，默认1）

**示例**：
```python
generate_document(
    id_list="124,125,126",
    document_content="# AI Agent赛道研报\n\n## 一、市场概况\n...",
    version=1
)
```

**返回**：
```
✅ 文档生成成功：3 条，IDs: 124, 125, 126，字数: 5234
```

---

### 查询工具

#### 5. `query_research_data` - 灵活查询

**用途**：立即查询研究数据，返回JSON格式结果

**直接调用即可，无需任何准备工作**。所有参数都是可选的。

**参数**：
- `topic_code` (可选): 主题代码
- `batch_id` (可选): 批次ID（整数）
- `is_organized` (可选): 是否已整理（布尔值）
- `is_analyzed` (可选): 是否已分析（布尔值）
- `is_documented` (可选): 是否已生成文档（布尔值）
- `category` (可选): 分类筛选
- `tag` (可选): 标签筛选
- `limit` (可选): 返回条数限制（默认50）

**示例**：
```python
# 查询AI主题未整理的数据
query_research_data(topic_code="AI", is_organized=false, limit=10)

# 查询特定批次
query_research_data(batch_id=1234567890, limit=20)

# 查询所有数据
query_research_data(limit=50)
```

**返回**：
```json
[
  {
    "id": 124,
    "topic": "人工智能",
    "title": "GPT-5发布",
    "content_preview": "OpenAI宣布...",
    "is_organized": true,
    "summary": "AI大模型领域...",
    "category": "技术",
    "is_analyzed": false,
    "analysis_type": null,
    "conclusion": null,
    "confidence": null,
    "is_documented": false,
    "batch_id": 1234567890,
    "tags": "[\"GPT\",\"大模型\"]"
  }
]
```

---

### 统计工具

#### 6. `get_research_stats` - 统计信息

**用途**：立即获取研究数据的统计信息

**直接调用即可，无需任何准备工作**。

**参数**：
- `topic_code` (可选): 主题代码，不传则统计所有主题

**示例**：
```python
# 统计所有主题
get_research_stats()

# 统计AI主题
get_research_stats(topic_code="AI")
```

**返回**：
```
📊 研究数据统计 [人工智能]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
总数据量:   150 条
已整理:     120 条 (80.0%)
已分析:     90 条 (60.0%)
已生成文档: 60 条 (40.0%)
批次数量:   5
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

#### 7. `get_unprocessed_data` - 未处理数据查询

**用途**：立即获取未处理的研究数据列表

**直接调用即可，无需任何准备工作**。返回未整理、未分析或未生成文档的数据。

**参数**：
- `topic_code` (可选): 主题代码，不传则查询所有主题

**示例**：
```python
# 查询所有未处理数据
get_unprocessed_data()

# 查询AI主题未处理数据
get_unprocessed_data(topic_code="AI")
```

**返回**：
```json
[
  {
    "id": 127,
    "topic": "人工智能",
    "title": "AI Agent新框架",
    "status": "待整理 | 待分析 | 待生成文档"
  }
]
```

---

### 辅助工具

#### 8. `list_all_topics` - 主题列表

**用途**：立即列出所有可用的研究主题

**直接调用即可，无需任何准备工作**。

**参数**：无

**示例**：
```python
list_all_topics()
```

**返回**：
```
📋 所有主题概览

• 人工智能 (AI)
• 数字新基建 (DIGITAL_INFRA)
• 集成电路 (IC)
```

#### 9. `get_full_content` - 完整内容获取

**用途**：立即获取指定数据的完整内容

**直接调用即可，无需任何准备工作**。返回包括原始内容、整理信息、分析信息、文档内容的完整数据。

**参数**：
- `data_id` (必需): 数据ID（整数）

**示例**：
```python
get_full_content(data_id=124)
```

**返回**：
```
📄 数据详情 (ID: 124)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
主题: 人工智能
标题: GPT-5发布
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【原始内容】
OpenAI宣布GPT-5即将发布...

【整理信息】
状态: ✅ 已整理
摘要: AI大模型领域出现多项技术突破
分类: 技术
关键点: ["GPT-5即将发布", "开源框架活跃度提升"]

【分析信息】
状态: ✅ 已分析
类型: 趋势
结论: AI Agent赛道将保持高速增长
证据: 多家创业公司获得大额融资
置信度: 0.85

【文档内容】
状态: ✅ 已生成
内容:
# AI Agent赛道研报
...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## ⚠️ 重要说明

### ✅ 正确的使用方式

1. **直接调用工具**：所有工具都支持直接调用，无需前置条件
2. **数据库连接自动配置**：工具内部已处理数据库连接
3. **传入整理好的数据**：确保数据格式正确后直接调用工具

### ❌ 错误的使用方式

1. **不要安装依赖**：不要在调用工具前安装 psycopg2 或其他包
2. **不要检查环境**：不要检查数据库连接或环境配置
3. **不要做额外工作**：不要执行搜索、爬虫等额外操作

### Agent 行为说明

当工具描述清晰时，Agent 会：
- ✅ 直接调用工具，传入整理好的数据
- ✅ 信任工具的内置功能
- ✅ 避免执行不必要的准备工作

如果工具描述不够清晰，Agent 可能会：
- ❌ 尝试安装依赖
- ❌ 检查环境配置
- ❌ 执行额外的搜索或数据准备

**真实案例**：
- 用户的预期：直接调用 `batch_save_research_data`，传入整理好的数据
- Agent 的实际行为（修复前）：安装 psycopg2、创建安装脚本、搜索相关信息、最后才调用工具
- 修复后：Agent 直接调用工具，不再执行额外操作

---

## 🔄 典型工作流

### 1. 数据收集阶段

```python
# 方式1：单条保存
save_research_data(
    topic_code="AI",
    title="GPT-5发布",
    content="OpenAI宣布GPT-5即将发布...",
    source_url="https://example.com/news/gpt5"
)

# 方式2：批量保存（推荐）
batch_save_research_data(
    topic_code="AI",
    data_list=json.dumps([
        {"title": "GPT-5发布", "content": "...", "tags": ["GPT", "大模型"]},
        {"title": "AI Agent融资", "content": "...", "tags": ["融资", "创业"]}
    ])
)
```

### 2. 数据整理阶段

```python
# 查询未整理的数据
unprocessed = query_research_data(topic_code="AI", is_organized=false, limit=10)

# 整理数据
organize_research_data(
    id_list="124,125,126",
    summary="AI大模型领域出现多项技术突破",
    category="技术",
    key_points='["GPT-5即将发布", "开源框架活跃度提升"]'
)
```

### 3. 数据分析阶段

```python
# 分析数据
analyze_research_data(
    id_list="124,125,126",
    analysis_type="趋势",
    conclusion="AI Agent赛道将保持高速增长",
    evidence="多家创业公司获得大额融资",
    confidence=0.85
)
```

### 4. 文档生成阶段

```python
# 生成最终研报
generate_document(
    id_list="124,125,126",
    document_content="# AI Agent赛道研报\n\n## 一、市场概况\n...",
    version=1
)
```

### 5. 数据查询阶段

```python
# 统计数据
stats = get_research_stats(topic_code="AI")

# 查询特定数据
data = query_research_data(topic_code="AI", category="技术", limit=20)

# 获取完整内容
full = get_full_content(data_id=124)
```

---

## 🤖 在Agent中使用

### Agent 配置示例

你可以为每个步骤配置专门的 Agent：

```yaml
# agents/collector/config.yaml
name: collector
display_name: 信息收集专家
description: 专门负责收集研报素材
tools:
  - save_research_data
  - batch_save_research_data
  - web_search
  - web_fetch

# agents/organizer/config.yaml
name: organizer
display_name: 信息整理专家
description: 将原始信息结构化
tools:
  - query_research_data
  - organize_research_data

# agents/analyzer/config.yaml
name: analyzer
display_name: 分析专家
description: 深度分析整理后的信息
tools:
  - query_research_data
  - analyze_research_data

# agents/writer/config.yaml
name: writer
display_name: 研报编写专家
description: 生成最终研究报告
tools:
  - query_research_data
  - generate_document
  - present_files
```

---

## 🔧 故障排除

### 问题 1: 提示 "需要安装 psycopg2"

**解决方案**：
```bash
cd backend
pip install psycopg2-binary
```

### 问题 2: 数据库连接失败

**检查**：
1. PostgreSQL 是否运行：`docker ps | grep postgres`
2. DATABASE_URL 是否正确：`echo $DATABASE_URL`
3. 数据库是否存在：`psql -h localhost -U postgres -c "\l"`

### 问题 3: 工具返回 "❌ 主题代码错误"

**解决方案**：确保使用正确的主题代码（AI/DIGITAL_INFRA/IC）

### 问题 4: batch_save_research_data 返回 "❌ data_list JSON格式错误"

**解决方案**：确保 data_list 是有效的JSON数组字符串，例如：
```python
'[{"title":"...","content":"..."}]'  # ✅ 正确
'{"title":"...","content":"..."}'   # ❌ 错误（不是数组）
'[{"title":"..."}]'                  # ❌ 错误（缺少content字段）
```

### 问题 5: Agent 不直接调用工具，而是尝试安装依赖

**解决方案**：检查工具描述是否清晰，应该包含：
- ✅ "立即调用"说明
- ✅ "无需前置条件"说明
- ✅ "不要安装依赖"的明确禁止

---

## 🗄️ 数据库表结构

所有数据存储在 `research_data` 大宽表中：

```sql
CREATE TABLE research_data (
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
```

---

## 📚 相关文档

- [Agent 工具描述设计指南](../../docs/AGENT_TOOL_DESCRIPTION_GUIDE.md) - 如何编写清晰的工具描述
- [Backend AGENTS.md](../../backend/AGENTS.md) - 后端架构指南
- [工具系统文档](../../backend/docs/TOOLS.md) - 工具系统详细说明

---

## 📝 更新日志

### 2026-07-02
- ✅ 系统性修复所有工具描述，解决 Agent 行为偏差问题
- ✅ 添加明确的"立即调用"说明
- ✅ 添加详细的格式要求和示例
- ✅ 添加 IMPORTANT 部分强调关键约束
- ✅ 更新 README.md，添加完整的使用说明
- ✅ 创建 Agent 工具描述设计指南

### 2025-XX-XX
- 🎉 初始版本发布，支持3个固定主题的研究工作流

---

**开始使用吧！** 🚀
