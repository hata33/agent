"""Initialize database and test first tool"""
import sys
import os

# Add packages to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'packages', 'harness'))

# Set database URL
os.environ['DATABASE_URL'] = 'postgresql://dbuser:Gemr%232025%21%21@192.168.1.161:11000/deer_flow'

print("=" * 60)
print("Initializing research_data table...")
print("=" * 60)

try:
    from deerflow.community.topic_research_tools.tools import _init_db, _get_conn

    # Initialize table
    _init_db()
    print("Table initialization executed")

    # Verify table exists
    conn = _get_conn()
    c = conn.cursor()

    c.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables
            WHERE table_name = 'research_data'
        );
    """)
    exists = c.fetchone()[0]

    if exists:
        print("SUCCESS: research_data table created successfully")

        # Check table structure
        c.execute("""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_name = 'research_data'
            ORDER BY ordinal_position;
        """)
        columns = c.fetchall()
        print(f"Table has {len(columns)} columns")

        # Check current data
        c.execute("SELECT COUNT(*) FROM research_data")
        count = c.fetchone()[0]
        print(f"Current row count: {count}")

    else:
        print("ERROR: Table was not created")

    conn.close()

except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
