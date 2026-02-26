"""
Check if semester column exists and add it if missing.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
from db import get_connection

def main():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            # Try to select semester column
            try:
                cur.execute("SELECT course_code, semester FROM courses LIMIT 1")
                print("[OK] Semester column exists!")
            except Exception as e:
                if "Unknown column 'semester'" in str(e):
                    print("[FIXING] Semester column missing. Adding it...")
                    cur.execute("""
                        ALTER TABLE courses 
                        ADD COLUMN semester ENUM('sem1', 'sem2') NOT NULL DEFAULT 'sem1' 
                        AFTER course_name
                    """)
                    conn.commit()
                    print("[OK] Semester column added!")
                else:
                    raise
            
            # Update semesters
            cur.execute("UPDATE courses SET semester = 'sem1' WHERE course_code IN ('cs101', 'cs102', 'math101')")
            cur.execute("UPDATE courses SET semester = 'sem2' WHERE course_code IN ('cs201', 'cs202', 'cs301')")
            conn.commit()
            print("[OK] Course semesters updated.")
            
            # Verify
            cur.execute("SELECT course_code, semester FROM courses ORDER BY semester, course_code")
            for row in cur.fetchall():
                print(f"  {row['course_code']}: {row['semester']}")
                
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == "__main__":
    main()
