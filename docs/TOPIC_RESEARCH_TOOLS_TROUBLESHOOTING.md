# Topic Research Tools - 工具描述收集机制与问题解决

## 问题背景

你发现了一个重要问题：即使修改了工具描述，Agent 仍然尝试安装 psycopg2-binary 而不是直接调用工具。

## 根本原因

### 1. 工具描述收集机制

工具描述通过以下流程传递给 LLM：

```
1. 代码定义 (@tool 装饰器)
   ↓
2. Gateway 启动时加载工具
   ↓
3. LangChain 解析工具 docstring
   ↓
4. 工具描述传递给 LLM
   ↓
5. LLM 根据描述决定行为
```

**关键点**：工具描述在 **Gateway 启动时** 被加载到内存中。修改代码后，必须重启 Gateway 才能生效。

### 2. 你的工具描述已经正确修复

从你选中的代码可以看出，工具描述已经正确更新：

```python
"""立即批量保存研究数据到数据库。

直接调用此工具即可批量保存数据，无需任何前置条件或准备工作。
数据库连接已自动配置，不需要安装依赖或检查环境。
不要安装任何包、不要检查环境、不要做任何准备工作 - 直接调用即可。
...
IMPORTANT:
    - 不要在调用此工具之前做任何准备工作
    - 不要安装任何数据库驱动或依赖
    - 直接传入整理好的数据即可
"""
```

### 3. 问题：Gateway 未重启

从日志可以看出：

```
INFO:     Started server process [75136]  # 第一次启动（旧描述）
INFO:     Finished server process [75136]  # 关闭
INFO:     Started server process [41280]   # 第二次启动（应该有新描述）
```

但是，**Agent 的行为仍然在尝试安装 psycopg2**，说明：

1. 要么 Gateway 没有正确重启
2. 要么工具缓存没有清除
3. 要么 LLM 仍然使用旧的上下文

---

## 解决方案

### 步骤 1: 完全重启 Gateway

```bash
# 停止当前 Gateway
cd backend
make stop

# 确认进程已停止
# Windows: taskkill /F /PID <进程ID>
# Linux/Mac: kill -9 <进程ID>

# 重新启动
make dev
```

### 步骤 2: 清除可能的缓存

```bash
# 清除 Python 缓存
cd backend
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete

# 或者手动删除
rm -rf packages/harness/deerflow/community/topic_research_tools/__pycache__
```

### 步骤 3: 验证工具描述已更新

运行诊断脚本：

```bash
cd backend
python diagnose_research_tools.py
```

应该看到：

```
✅ 工具描述已更新（包含'立即'说明）
✅ 工具描述包含约束条件
```

### 步骤 4: 测试工具功能

运行完整测试：

```bash
cd backend
python test_all_research_tools.py
```

应该看到：

```
✅ 所有工具测试完成！
```

### 步骤 5: 在 Web UI 中测试

1. 打开 Web UI (http://localhost:2026)
2. 创建新对话（清除旧的上下文）
3. 测试工具调用：

```
用户: 列出所有主题
Agent: list_all_topics()
```

```
用户: 保存一条测试数据
Agent: save_research_data(topic_code="AI", title="测试", content="内容")
```

---

## 工具描述详细机制

### 1. LangChain @tool 装饰器的工作原理

```python
@tool("tool_name", parse_docstring=True)
def tool_function(arg1: type, arg2: type = default) -> str:
    """工具描述

    Args:
        arg1: 参数说明
        arg2: 参数说明

    Returns:
        返回值说明

    Example:
        使用示例
    """
    pass
```

LangChain 会：

1. **解析 docstring**：
   - 提取工具描述
   - 解析 Args 参数说明
   - 解析 Returns 返回值说明
   - 解析 Example 示例

2. **创建工具对象**：
   ```python
   tool.name = "tool_name"
   tool.description = """工具描述..."""
   tool.args_schema = <参数的 Pydantic 模型>
   ```

3. **传递给 LLM**：
   ```python
   tools = [tool_function]
   llm_with_tools = llm.bind_tools(tools)
   ```

4. **LLM 接收工具定义**：
   ```json
   {
     "type": "function",
     "function": {
       "name": "tool_name",
       "description": "工具描述...",
       "parameters": {
         "arg1": {"type": "string", "description": "..."},
         "arg2": {"type": "string", "description": "..."}
       }
     }
   }
   ```

### 2. Gateway 的工具加载流程

```python
# deerflow/config/tools.py
def get_available_tools(...):
    # 1. 扫描工具目录
    # 2. 导入工具模块
    # 3. 解析 @tool 装饰器
    # 4. 注册到工具列表
    pass

# app/gateway/app.py
@app.on_event("startup")
async def startup():
    # 启动时加载所有工具
    tools = get_available_tools()
    # 工具描述在此时被固定
```

**关键**：工具描述在 Gateway 启动时被加载，之后不会自动更新。

---

## 数据库建表问题

### 问题：表没有创建

从错误日志可以看出：

```python
File "...tools.py", line 24, in _get_conn
    import psycopg2
ModuleNotFoundError: No module named 'psycopg2'
```

**原因**：

```python
def _init_db():
    conn = _get_conn()  # ← 这里失败，因为 psycopg2 未安装
    # ... 后续的建表代码根本没有机会执行
```

### 解决方案

#### 1. 安装 psycopg2-binary

```bash
# 在 backend 目录下
cd backend
pip install psycopg2-binary

# 或者使用 uv
uv add psycopg2-binary
```

#### 2. 运行测试脚本自动建表

```bash
cd backend
python test_all_research_tools.py
```

测试脚本会：

1. 检查 psycopg2 是否安装
2. 检查数据库连接
3. 调用 `_init_db()` 创建表
4. 验证表是否创建成功
5. 测试所有工具功能

#### 3. 手动创建表（可选）

如果需要手动创建表：

```sql
-- 连接到数据库
psql -h localhost -U postgres -d postgres

-- 创建表
CREATE TABLE research_data (
    id SERIAL PRIMARY KEY,
    topic_id TEXT NOT NULL,
    title TEXT,
    content TEXT,
    source_url TEXT,
    collect_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_organized BOOLEAN DEFAULT FALSE,
    organize_time TIMESTAMP,
    summary TEXT,
    category TEXT,
    key_points TEXT,
    is_analyzed BOOLEAN DEFAULT FALSE,
    analyze_time TIMESTAMP,
    analysis_type TEXT,
    conclusion TEXT,
    evidence TEXT,
    confidence REAL DEFAULT 0.8,
    is_documented BOOLEAN DEFAULT FALSE,
    document_time TIMESTAMP,
    document_content TEXT,
    document_version INTEGER DEFAULT 1,
    batch_id INTEGER,
    parent_id INTEGER,
    tags TEXT,
    extra_metadata TEXT
);

-- 创建索引
CREATE INDEX idx_research_topic ON research_data(topic_id);
CREATE INDEX idx_research_batch ON research_data(batch_id);
CREATE INDEX idx_research_organized ON research_data(is_organized);
CREATE INDEX idx_research_analyzed ON research_data(is_analyzed);
CREATE INDEX idx_research_documented ON research_data(is_documented);
```

---

## 验证工具描述是否生效

### 方法 1: 检查工具定义

在 Python 中检查：

```python
import sys
sys.path.insert(0, 'packages/harness')

from deerflow.community.topic_research_tools.tools import batch_save_research_data_tool

print("工具名称:", batch_save_research_data_tool.name)
print("工具描述:", batch_save_research_data_tool.description)
```

应该看到：

```
工具名称: batch_save_research_data
工具描述: 立即批量保存研究数据到数据库。

直接调用此工具即可批量保存数据，无需任何前置条件或准备工作。
...
```

### 方法 2: 在 Web UI 中观察 Agent 行为

创建新对话，测试：

```
用户: 保存一条测试数据，主题是AI，标题是"测试"，内容是"内容"
```

**正确行为（修复后）**：
```
Agent: save_research_data(topic_code="AI", title="测试", content="内容")
```

**错误行为（修复前）**：
```
Agent:
1. 搜索 "安装 psycopg2"
2. 创建安装脚本
3. 尝试安装
4. 最后调用工具
```

### 方法 3: 查看 Gateway 日志

Gateway 启动时会加载工具：

```bash
cd backend
make dev 2>&1 | grep -i "tool"
```

应该看到工具加载日志。

---

## 常见问题

### Q1: 修改了工具描述，但 Agent 行为没有改变

**A**: Gateway 没有重启，工具描述仍在内存中。

**解决**：
```bash
cd backend
make stop
make dev
```

### Q2: psycopg2 安装了，但工具仍然报错

**A**: 可能在错误的 Python 环境中安装。

**解决**：
```bash
# 确认当前 Python 环境
which python
python --version

# 在正确的环境中安装
cd backend
pip install psycopg2-binary
```

### Q3: 表创建成功，但查询不到数据

**A**: 可能使用了错误的主题代码或数据库。

**解决**：
```bash
# 检查数据库中的数据
psql -h localhost -U postgres -d postgres -c "
  SELECT id, topic_id, title, is_organized, is_analyzed, is_documented
  FROM research_data
  ORDER BY id DESC
  LIMIT 10;
"
```

### Q4: 工具描述中有 IMPORTANT 部分，但 LLM 仍然忽略

**A**: 某些 LLM 可能不重视 IMPORTANT 部分。

**解决**：
1. 将重要信息放在描述的开头
2. 重复强调关键约束
3. 使用更强烈的语言（"必须"、"禁止"）

---

## 总结

### 核心问题

1. **工具描述修改后需要重启 Gateway**
2. **psycopg2 必须在运行环境中安装**
3. **表需要在第一次调用工具时创建**

### 解决步骤

1. ✅ 安装 psycopg2-binary
2. ✅ 完全重启 Gateway
3. ✅ 运行测试脚本验证
4. ✅ 在 Web UI 中测试工具调用

### 验证方法

1. 运行 `diagnose_research_tools.py` 检查环境
2. 运行 `test_all_research_tools.py` 测试功能
3. 在 Web UI 中创建新对话测试 Agent 行为

### 预期效果

修复后，Agent 应该：

```
用户: 收集人工智能领域行业信息
Agent:
1. 使用 web_search 搜索相关信息
2. 使用 web_fetch 获取详细内容
3. 直接调用 batch_save_research_data 保存数据
4. 不尝试安装任何依赖
5. 不创建任何安装脚本
```

---

**现在请按照以上步骤操作，工具描述修复应该会生效！** 🚀
