"""
Test MySQL connection using config (same DB name and settings).
Run: python test_connection.py
"""
import config
from db import get_connection

def main():
    print("Testing MySQL connection...")
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT DATABASE()")
            db = cur.fetchone()
            print(f"Connected. Database: {db.get('DATABASE()')}")
            cur.execute("SHOW TABLES")
            tables = [list(r.values())[0] for r in cur.fetchall()]
            print("Tables:", ", ".join(tables))
            if "students" in tables:
                cur.execute("SELECT COUNT(*) as n FROM students")
                print("Students count:", cur.fetchone()["n"])
        conn.close()
        print("OK")
    except Exception as e:
        print("Connection failed:", e)
        print("Check config.py: DB_HOST, DB_NAME, DB_USER, DB_PASS")
        raise

if __name__ == "__main__":
    main()
