"""
Add semester column to courses table if it doesn't exist.
Run this once to update your existing database.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
from db import get_connection

def main():
    print("Adding semester column to courses table...")
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            # Check if column exists
            cur.execute("""
                SELECT COUNT(*) as count 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = %s 
                AND TABLE_NAME = 'courses' 
                AND COLUMN_NAME = 'semester'
            """, (config.DB_NAME,))
            exists = cur.fetchone()["count"] > 0
            
            if exists:
                print("[OK] Semester column already exists.")
            else:
                # Add semester column
                cur.execute("""
                    ALTER TABLE courses 
                    ADD COLUMN semester ENUM('sem1', 'sem2') NOT NULL DEFAULT 'sem1' 
                    AFTER course_name
                """)
                conn.commit()
                print("[OK] Semester column added.")
            
            # Update existing courses: first 3 = sem1, rest = sem2
            sem1_courses = ['cs101', 'cs102', 'math101']
            with conn.cursor() as cur:
                for code in sem1_courses:
                    cur.execute(
                        "UPDATE courses SET semester = 'sem1' WHERE course_code = %s",
                        (code,)
                    )
                cur.execute(
                    "UPDATE courses SET semester = 'sem2' WHERE course_code NOT IN ('cs101', 'cs102', 'math101')"
                )
            conn.commit()
            print("[OK] Updated course semesters:")
            print("  Semester 1: cs101, cs102, math101")
            print("  Semester 2: cs201, cs202, cs301")
            
            # Add prerequisites if missing
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT IGNORE INTO prerequisites (course_code, prereq_code) VALUES
                    ('cs102', 'cs101'),
                    ('math101', 'cs101')
                """)
            conn.commit()
            print("[OK] Prerequisites updated (cs102 and math101 require cs101).")
            
        print("\nDone! Your database now has semester support.")
        print("Refresh your web browser to see the changes.")
    except Exception as e:
        print(f"Error: {e}")
        print("\nMake sure MySQL is running and config.py has correct credentials.")
        sys.exit(1)
    finally:
        conn.close()

if __name__ == "__main__":
    main()
