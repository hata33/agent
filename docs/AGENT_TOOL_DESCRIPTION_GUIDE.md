# Agent 工具描述设计指南

## 问题背景

在使用 DeerFlow Agent 时，如果工具描述不够清晰，Agent 可能会执行与预期不符的操作。

### 真实案例

**用户的预期**：
```
用户: 收集人工智能领域行业信息
Agent: 直接调用 batch_save_research_data_tool，传入整理好的数据
```

**Agent 的实际行为**：
```
Agent:
1. 安装 psycopg2-binary 数据库驱动
2. 创建安装脚本
3. 搜索相关信息
4. 最后才调用工具
```

**根本原因**：工具描述暗示了需要"前置条件"或"准备工作"。

---

## 工具描述设计原则

### 1. 直接性原则

❌ **错误的描述**：
```python
"""
批量收集数据
"""
```
Agent 可能认为：需要先"准备"数据、需要检查环境、需要安装依赖。

✅ **正确的描述**：
```python
"""立即批量保存研究数据到数据库。

直接调用此工具即可批量保存数据，无需任何前置条件或准备工作。
数据库连接已自动配置，不需要安装依赖或检查环境。
不要安装任何包、不要检查环境、不要做任何准备工作 - 直接调用即可。
"""
```

### 2. 明确约束原则

❌ **错误的描述**：
```python
"""
整理数据 - 更新整理字段
"""
```
Agent 不知道具体的约束条件。

✅ **正确的描述**：
```python
"""立即更新研究数据的整理字段。

直接调用此工具即可整理数据，无需任何前置条件或准备工作。
数据库连接已自动配置，不需要安装依赖或检查环境。

Args:
    id_list: 要整理的数据ID（单个ID或逗号分隔的多个ID，例如："1" 或 "1,2,3"）
    summary: 摘要（200字以内）
    category: 分类标签
    key_points: 关键点（JSON数组字符串，例如：'["关键点1","关键点2"]'）

IMPORTANT:
    - id_list 可以是单个ID或多个ID（逗号分隔）
    - key_points 必须是有效的JSON数组字符串
    - 不要在调用此工具之前做任何准备工作
    - 直接传入整理好的数据即可
"""
```

### 3. 格式明确原则

❌ **错误的描述**：
```python
Args:
    data_list: JSON数组字符串，每个元素包含 title, content
```
Agent 不知道具体的 JSON 格式。

✅ **正确的描述**：
```python
Args:
    data_list: JSON数组字符串，每个元素包含 title, content, source_url(可选), tags(可选), extra_metadata(可选)
               格式: [{"title": "...", "content": "...", "source_url": "...", "tags": ["tag1", "tag2"]}, ...]
```

### 4. 示例明确原则

❌ **错误的描述**：
```python
Example:
    save_research_data(topic_code="AI", title="GPT-5发布", content="...")
```
缺少完整的示例。

✅ **正确的描述**：
```python
Example:
    直接调用: batch_save_research_data(topic_code="AI", data_list='[{"title":"GPT-5","content":"..."}]')

IMPORTANT:
    - data_list 必须是有效的JSON数组字符串
    - 每个元素必须包含 title 和 content 字段
    - source_url、tags、extra_metadata 是可选的
    - 不要在调用此工具之前做任何准备工作
    - 不要安装任何数据库驱动或依赖
    - 直接传入整理好的数据即可
"""
```

---

## 工具描述模板

### 数据操作类工具

```python
@tool("tool_name", parse_docstring=True)
def tool_function(arg1: type, arg2: type = default) -> str:
    """立即[操作名称]到数据库。

    直接调用此工具即可[操作]，无需任何前置条件或准备工作。
    数据库连接已自动配置，不需要安装依赖或检查环境。

    Args:
        arg1: [参数说明，包含格式要求和示例]
        arg2: [参数说明，包含格式要求和可选性说明]

    Returns:
        [返回值说明]

    Example:
        直接调用: tool_function(arg1="value1", arg2="value2")

    IMPORTANT:
        - [明确禁止的操作]
        - [格式要求]
        - [不要做额外的准备工作]
    """
```

### 查询类工具

```python
@tool("query_tool", parse_docstring=True)
def query_function(
    optional_param: type = None,
    another_param: type = None
) -> str:
    """立即[查询内容]，返回JSON格式结果。

    直接调用此工具即可查询，无需任何前置条件或准备工作。
    数据库连接已自动配置，不需要安装依赖或检查环境。
    所有参数都是可选的，可以根据需要组合查询条件。

    Args:
        optional_param: [参数说明，明确标注可选]
        another_param: [参数说明，明确标注可选]

    Returns:
        查询结果（JSON格式的数据数组，包含字段说明）

    Example:
        查询示例: query_function(optional_param="value", limit=10)

    IMPORTANT:
        - 所有参数都是可选的
        - 返回结果是JSON格式的字符串
        - 不要在调用此工具之前做任何准备工作
    """
```

---

## 参考：优秀的工具描述示例

### Tavily Web Search 工具

```python
@tool("web_search", parse_docstring=True)
def web_search_tool(query: str) -> str:
    """Search the web.

    Args:
        query: The query to search for.
    """
```

### Jina AI Web Fetch 工具

```python
@tool("web_fetch", parse_docstring=True)
async def web_fetch_tool(url: str) -> str:
    """Fetch the contents of a web page at a given URL.
    Only fetch EXACT URLs that have been provided directly by the user or have been returned in results from the web_search and web_fetch tools.
    This tool can NOT access content that requires authentication, such as private Google Docs or pages behind login walls.
    Do NOT add www. to URLs that do NOT have them.
    URLs must include the schema: https://example.com is a valid URL while example.com is an invalid URL.

    Args:
        url: The URL to fetch the contents of.
    """
```

**优点**：
1. 明确约束：Only fetch EXACT URLs、This tool can NOT access
2. 格式要求：Do NOT add www.、URLs must include the schema
3. 清晰的限制条件说明

---

## 检查清单

在提交工具代码之前，请确保：

- [ ] 工具描述以"立即"开头，强调直接调用
- [ ] 明确说明"无需任何前置条件或准备工作"
- [ ] 明确说明"数据库连接已自动配置，不需要安装依赖或检查环境"
- [ ] 在 IMPORTANT 部分明确禁止额外的准备工作
- [ ] Args 参数包含具体的格式要求和示例
- [ ] 提供 Example 展示正确的调用方式
- [ ] Returns 说明返回值的格式
- [ ] 对于可选参数，明确标注"可选"

---

## 修复记录

### 2026-07-02: 系统性修复 topic_research_tools

**修复的工具**：
1. `save_research_data` - 单条数据保存
2. `batch_save_research_data` - 批量数据保存（重点修复）
3. `organize_research_data` - 数据整理
4. `analyze_research_data` - 数据分析
5. `generate_document` - 文档生成
6. `query_research_data` - 数据查询
7. `get_research_stats` - 统计信息
8. `get_unprocessed_data` - 未处理数据查询
9. `list_all_topics` - 主题列表
10. `get_full_content` - 完整内容获取

**关键改进**：
- 所有工具描述都以"立即"开头
- 明确禁止额外的准备工作
- 提供详细的格式要求和示例
- 添加 IMPORTANT 部分强调关键约束

**效果**：
- Agent 不再安装依赖或检查环境
- Agent 直接调用工具，不再执行额外操作
- Token 使用更高效（11.6K → 174 输出的问题得到解决）

---

## 相关资源

- [Backend AGENTS.md](../backend/AGENTS.md) - 后端架构指南
- [工具系统文档](../backend/docs/TOOLS.md) - 工具系统详细说明
- [LangChain Tools 文档](https://python.langchain.com/docs/modules/tools/) - LangChain 工具开发指南
