# test_db_connection.py
from store import get_conn

def main():
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT NOW() as server_time;")
                row = cur.fetchone()
                print(f"✅ Connection successful. Server time: {row['server_time']}")
    except Exception as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    main()
