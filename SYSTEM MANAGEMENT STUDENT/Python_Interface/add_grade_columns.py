"""
Add letter_grade and grade_point columns to enrollment table.
Run this script to update your database schema.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
from db import get_connection

def main():
    print("Adding letter_grade and grade_point columns to enrollment table...")
    
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            # Check if columns already exist
            cur.execute("""
                SELECT COUNT(*) as count 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = %s 
                AND TABLE_NAME = 'enrollment' 
                AND COLUMN_NAME IN ('letter_grade', 'grade_point')
            """, (config.DB_NAME,))
            result = cur.fetchone()
            
            if result["count"] == 2:
                print("[OK] Columns already exist. Updating existing records...")
            else:
                # Add columns
                print("[OK] Adding letter_grade and grade_point columns...")
                cur.execute("""
                    ALTER TABLE enrollment 
                    ADD COLUMN letter_grade VARCHAR(5) NULL AFTER grade,
                    ADD COLUMN grade_point DECIMAL(3,2) NULL AFTER letter_grade
                """)
                print("[OK] Columns added successfully.")
            
            # Update existing records with calculated values
            print("[OK] Updating existing records with calculated grades...")
            cur.execute("""
                UPDATE enrollment SET
                    letter_grade = CASE
                        WHEN grade >= 90 AND grade <= 100 THEN 'A+'
                        WHEN grade >= 80 AND grade <= 89 THEN 'A'
                        WHEN grade >= 75 AND grade <= 79 THEN 'A-'
                        WHEN grade >= 70 AND grade <= 74 THEN 'B+'
                        WHEN grade >= 65 AND grade <= 69 THEN 'B'
                        WHEN grade >= 60 AND grade <= 64 THEN 'B-'
                        WHEN grade >= 55 AND grade <= 59 THEN 'C+'
                        WHEN grade >= 50 AND grade <= 54 THEN 'C'
                        WHEN grade >= 47 AND grade <= 49 THEN 'C-'
                        WHEN grade >= 44 AND grade <= 46 THEN 'D+'
                        WHEN grade >= 40 AND grade <= 43 THEN 'D'
                        WHEN grade >= 0 AND grade <= 39 THEN 'F'
                        ELSE NULL
                    END,
                    grade_point = CASE
                        WHEN grade >= 90 AND grade <= 100 THEN 4.00
                        WHEN grade >= 80 AND grade <= 89 THEN 4.00
                        WHEN grade >= 75 AND grade <= 79 THEN 3.75
                        WHEN grade >= 70 AND grade <= 74 THEN 3.50
                        WHEN grade >= 65 AND grade <= 69 THEN 3.00
                        WHEN grade >= 60 AND grade <= 64 THEN 2.75
                        WHEN grade >= 55 AND grade <= 59 THEN 2.50
                        WHEN grade >= 50 AND grade <= 54 THEN 2.00
                        WHEN grade >= 47 AND grade <= 49 THEN 1.75
                        WHEN grade >= 44 AND grade <= 46 THEN 1.50
                        WHEN grade >= 40 AND grade <= 43 THEN 1.00
                        WHEN grade >= 0 AND grade <= 39 THEN 0.00
                        ELSE NULL
                    END
                WHERE grade IS NOT NULL
            """)
            
            updated = cur.rowcount
            print(f"[OK] Updated {updated} existing records.")
            
        conn.commit()
        print("\n[SUCCESS] Database updated! Grade information is now stored in database.")
        print("\nColumns added:")
        print("  - letter_grade (VARCHAR): A+, A, A-, B+, B, B-, C+, C, C-, D+, D, F")
        print("  - grade_point (DECIMAL): 4.00, 3.75, 3.50, 3.00, 2.75, 2.50, 2.00, 1.75, 1.50, 1.00, 0.00")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    main()
