import config
from db import get_connection

conn = get_connection()
cur = conn.cursor()

print("=== PREREQUISITES ===")
cur.execute("SELECT course_code, prereq_code FROM prerequisites ORDER BY course_code")
for r in cur.fetchall():
    print(f"{r['course_code']} requires {r['prereq_code']}")

print("\n=== COURSES ===")
cur.execute("SELECT course_code, course_name, semester FROM courses ORDER BY semester, course_code")
for r in cur.fetchall():
    print(f"{r['course_code']} - {r['course_name']} ({r['semester']})")

print("\n=== REQUIRED COURSES ===")
cur.execute("SELECT course_code FROM required_courses ORDER BY course_code")
for r in cur.fetchall():
    print(r['course_code'])

conn.close()
