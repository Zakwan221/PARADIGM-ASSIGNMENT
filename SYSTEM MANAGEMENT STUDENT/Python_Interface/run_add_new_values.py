"""
Run Database/add_new_values.sql using the project's DB config.
Insert sem3, sem4, sem5 courses, prerequisites, and required_courses.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import get_connection

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQL_FILE = os.path.join(PROJECT_ROOT, "Database", "add_new_values.sql")

def main():
    with open(SQL_FILE, "r", encoding="utf-8") as f:
        content = f.read()
    # Split into statements; skip comments and USE
    statements = []
    for line in content.split("\n"):
        line = line.strip()
        if not line or line.startswith("--"):
            continue
        statements.append(line)
    sql = " ".join(statements)
    # Remove USE smart_university;
    sql = sql.replace("USE smart_university;", "").strip()
    # Execute each statement (split by ;)
    for stmt in sql.split(";"):
        stmt = stmt.strip()
        if not stmt:
            continue
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(stmt)
            conn.commit()
            print(f"OK: {stmt[:60]}...")
        except Exception as e:
            print(f"Skip/Error: {e}")
            conn.rollback()
        finally:
            conn.close()
    print("Done. New values inserted (or skipped if already exist).")

if __name__ == "__main__":
    main()
