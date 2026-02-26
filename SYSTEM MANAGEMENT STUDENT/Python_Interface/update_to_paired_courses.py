"""
Update database to PAIRED COURSES system.
Pairing: cs101→cs201, cs102→cs202, math101→math201
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
from db import get_connection

def main():
    print("Updating database to PAIRED COURSES system...")
    print("Pairing: cs101->cs201, cs102->cs202, math101->math201\n")
    
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            # Clear old prerequisites FIRST (before updating courses)
            cur.execute("DELETE FROM prerequisites")
            print("[OK] Cleared old prerequisites")
            
            # Delete cs301 from required_courses if exists
            cur.execute("DELETE FROM required_courses WHERE course_code = 'cs301'")
            
            # Check if math201 exists, if not add it
            cur.execute("SELECT COUNT(*) as n FROM courses WHERE course_code = 'math201'")
            if cur.fetchone()["n"] == 0:
                # Check if cs301 exists (old course)
                cur.execute("SELECT COUNT(*) as n FROM courses WHERE course_code = 'cs301'")
                if cur.fetchone()["n"] > 0:
                    # Delete cs301 enrollment records first
                    cur.execute("DELETE FROM enrollment WHERE course_code = 'cs301'")
                    # Now rename cs301 to math201
                    cur.execute("UPDATE courses SET course_code = 'math201', course_name = 'Calculus II' WHERE course_code = 'cs301'")
                    print("[OK] Renamed cs301 to math201")
                else:
                    # Add math201
                    cur.execute("INSERT INTO courses (course_code, course_name, semester) VALUES ('math201', 'Calculus II', 'sem2')")
                    print("[OK] Added math201 course")
            else:
                print("[OK] math201 already exists")
            
            # Update semester assignments
            cur.execute("UPDATE courses SET semester = 'sem1' WHERE course_code IN ('cs101', 'cs102', 'math101')")
            cur.execute("UPDATE courses SET semester = 'sem2' WHERE course_code IN ('cs201', 'cs202', 'math201')")
            print("[OK] Updated semester assignments")
            
            # Add new PAIRED prerequisites
            cur.execute("""
                INSERT INTO prerequisites (course_code, prereq_code) VALUES
                ('cs201', 'cs101'),
                ('cs202', 'cs102'),
                ('math201', 'math101')
            """)
            print("[OK] Added paired prerequisites:")
            print("  cs201 requires cs101")
            print("  cs202 requires cs102")
            print("  math201 requires math101")
            
            # Update required_courses (replace cs301 with math201)
            cur.execute("DELETE FROM required_courses WHERE course_code = 'cs301'")
            cur.execute("INSERT IGNORE INTO required_courses (course_code) VALUES ('math201')")
            print("[OK] Updated required_courses (math201 instead of cs301)")
            
        conn.commit()
        print("\n[SUCCESS] Database updated to paired courses system!")
        print("\nNext steps:")
        print("1. Run: python export_db_for_haskell_prolog.py")
        print("2. Restart Flask app: python app.py")
        print("3. Refresh browser")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    main()
