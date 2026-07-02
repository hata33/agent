"""
简化版测试脚本 - 直接测试数据库连接
"""
import os
import sys
import json

# 读取环境变量
from dotenv import load_dotenv
load_dotenv()

# 测试数据库连接
def test_db_connection():
    """测试 PostgreSQL 连接"""
    print("=" * 60)
    print("[测试] 数据库连接")
    print("=" * 60)

    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres123@localhost:5433/postgres")
    print(f"数据库地址: {DATABASE_URL}")

    try:
        import psycopg2
        from psycopg2.extras import RealDictCursor

        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()

        # 测试查询
        cursor.execute("SELECT version();")
        version = cursor.fetchone()

        print(f"[OK] 数据库连接成功")
        print(f"PostgreSQL 版本: {version[0]}")

        # 测试创建表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_table (
                id SERIAL PRIMARY KEY,
                test_data TEXT
            );
        """)

        # 测试插入
        cursor.execute("INSERT INTO test_table (test_data) VALUES (%s) RETURNING id", ("测试数据",))
        test_id = cursor.fetchone()[0]
        print(f"[OK] 测试表创建成功，插入ID: {test_id}")

        # 清理测试表
        cursor.execute("DROP TABLE test_table;")
        conn.commit()

        conn.close()
        return True

    except ImportError:
        print("[ERROR] psycopg2 未安装，请运行: pip install psycopg2-binary")
        return False
    except Exception as e:
        print(f"[ERROR] 数据库连接失败: {e}")
        return False

def test_env_vars():
    """测试环境变量"""
    print("\n" + "=" * 60)
    print("[检查] 环境变量")
    print("=" * 60)

    required_vars = ["DATABASE_URL"]
    missing_vars = []

    for var in required_vars:
        value = os.getenv(var)
        if value:
            # 隐藏敏感信息
            if "password" in var.lower() or "key" in var.lower():
                print(f"[OK] {var}: ***已设置***")
            else:
                print(f"[OK] {var}: {value}")
        else:
            print(f"[ERROR] {var}: 未设置")
            missing_vars.append(var)

    return len(missing_vars) == 0

def main():
    """运行测试"""
    print("\n" + "=" * 60)
    print("[测试] 主题研报SQL工具 - 数据库连接测试")
    print("=" * 60)

    # 测试环境变量
    env_ok = test_env_vars()

    # 测试数据库连接
    db_ok = test_db_connection()

    print("\n" + "=" * 60)
    if env_ok and db_ok:
        print("[SUCCESS] 所有测试通过！数据库配置正常。")
        print("\n下一步:")
        print("1. 重启 DeerFlow: make dev")
        print("2. 在对话中测试工具:")
        print("   - list_all_topics()")
        print("   - save_research_data(topic_code='AI', title='测试', content='内容')")
        print("   - get_research_stats(topic_code='AI')")
        return 0
    else:
        print("[FAILED] 测试失败，请检查配置。")
        if not env_ok:
            print("\n请设置 .env 文件中的 DATABASE_URL")
        if not db_ok:
            print("\n请检查:")
            print("- PostgreSQL 是否运行")
            print("- 数据库连接字符串是否正确")
            print("- 是否安装了 psycopg2-binary")
        return 1

if __name__ == "__main__":
    exit(main())
