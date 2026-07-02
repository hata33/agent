"""最小验证：往数据库插入 1 条，并立即回读确认。明确打印连接串与前后行数。"""
import os
import sys
import re

# Windows 控制台 UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'packages', 'harness'))
os.environ['DATABASE_URL'] = 'postgresql://dbuser:Gemr%232025%21%21@192.168.1.161:11000/deer_flow'

from deerflow.community.topic_research_tools.tools import (  # noqa: E402
    _get_conn, _init_db, save_research_data_tool, get_full_content_tool,
)

# 脱敏打印连接串（隐藏密码）
url = os.environ['DATABASE_URL']
m = re.search(r"@(.*?):(\d+)/(\w+)", url)
host, port, db = (m.group(1), m.group(2), m.group(3)) if m else ("?", "?", "?")
print("=" * 60)
print(f"连接目标: host={host}  port={port}  database={db}")
print("=" * 60)

# 插入前计数
_init_db()
conn = _get_conn()
c = conn.cursor()
c.execute("SELECT count(*), COALESCE(min(id),0), COALESCE(max(id),0) FROM research_data")
before, min_id, max_id = c.fetchone()
conn.close()
print(f"插入前: 行数={before}  id范围=[{min_id}..{max_id}]")

# 插入 1 条（带明显标记，便于事后定位）
marker = "INSERT_ONE_PROBE_20260702"
out = save_research_data_tool.invoke({
    "topic_code": "AI",
    "title": f"【探针】{marker}",
    "content": "这条是单条插入验证用数据，确认写入是否真正持久化。",
    "source_url": "https://example.com/probe",
})
print(f"工具回传: {out}")

mid = re.search(r"ID:\s*(\d+)", out)
new_id = int(mid.group(1)) if mid else None

# 插入后计数 + 回读
conn = _get_conn()
c = conn.cursor()
c.execute("SELECT count(*), COALESCE(max(id),0) FROM research_data")
after, after_max = c.fetchone()
c.execute("SELECT id, title FROM research_data WHERE id = %s", (new_id,))
row = c.fetchone()
conn.close()

print(f"插入后: 行数={after}  max(id)={after_max}")
print(f"回读 id={new_id}: {row}")
print("=" * 60)
if row and row[0] == new_id:
    print(f"✅ 验证通过：1 条已真正写入 {db} 库，行数 {before} → {after}")
else:
    print(f"❌ 异常：工具报告成功，但回读不到该行！")
print("=" * 60)
