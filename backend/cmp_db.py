"""对照两个库的 research_data 表状态。"""
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import psycopg2

CONNS = {
    "deer_flow (dbuser / 写入库)": "postgresql://dbuser:Gemr%232025%21%21@192.168.1.161:11000/deer_flow",
    "sii_eosts_uat (codex_ro_uat / tools.py默认)": "postgresql://codex_ro_uat:codex_ro_uat_user_2026@192.168.1.161:11000/sii_eosts_uat",
}
for label, url in CONNS.items():
    print("=" * 60)
    print("库:", label)
    try:
        c = psycopg2.connect(url, connect_timeout=8)
        cur = c.cursor()
        cur.execute("SELECT to_regclass('public.research_data')")
        reg = cur.fetchone()[0]
        print("  research_data 表存在?", reg)
        if reg:
            cur.execute("SELECT count(*), COALESCE(min(id),0), COALESCE(max(id),0) FROM research_data")
            n, lo, hi = cur.fetchone()
            print(f"  行数={n}  id范围=[{lo}..{hi}]")
            cur.execute("SELECT count(*) FROM research_data WHERE title LIKE '%探针%' OR title LIKE '%INSERT_ONE_PROBE%'")
            print("  探针标记行数:", cur.fetchone()[0])
        c.close()
    except Exception as e:
        print("  连接/查询失败:", e)
