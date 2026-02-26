"""
Export data from MySQL (smart_university) for Haskell and Prolog.
Run from Python_Interface: python export_db_for_haskell_prolog.py
Uses same tables as schema: students, enrollment, courses, prerequisites, required_courses.
"""
import os
import sys

# Allow running from project root or Python_Interface
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
from db import get_connection

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HASKELL_DATA = os.path.join(PROJECT_ROOT, "PartA_Haskell", "students_grades.txt")
PROLOG_DATA = os.path.join(PROJECT_ROOT, "PartB_Prolog", "course_advisory_data.pl")


def export_for_haskell(conn):
    """Export students and grades (from enrollment) for Haskell. Format: name\\tcourse:grade,course:grade,...
    Only exports enrollments where grade IS NOT NULL (students with actual grades assigned)."""
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT s.student_id, s.name FROM {config.TABLE_STUDENTS} s ORDER BY s.student_id"
        )
        students = cur.fetchall()
    lines = []
    total_enrollments = 0
    for row in students:
        sid = row["student_id"]
        name = row["name"]
        with conn.cursor() as cur:
            # Only get enrollments with actual grades (not NULL)
            cur.execute(
                f"SELECT course_code, grade FROM {config.TABLE_ENROLLMENT} WHERE student_id = %s AND grade IS NOT NULL",
                (sid,),
            )
            enrollments = cur.fetchall()
        grade_parts = []
        for e in enrollments:
            g = e["grade"]
            if g is not None:  # Double check - should already be filtered by SQL
                val = int(round(float(g)))  # Ensure it's a number
                grade_parts.append(f"{e['course_code']}:{val}")
                total_enrollments += 1
        # Only add line if student has at least one grade
        if grade_parts:
            line = name + "\t" + ",".join(grade_parts)
            lines.append(line)
    with open(HASKELL_DATA, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Exported Haskell data: {HASKELL_DATA} ({len(lines)} students with grades, {total_enrollments} total enrollments)")


def export_for_prolog(conn):
    """Export student/2, enrolled/2, prerequisite/2, required_course/1 from DB to .pl file."""
    out = []
    out.append("%% Auto-generated from database (smart_university). Do not edit.")
    out.append("%% Tables: students, enrollment, prerequisites, required_courses")
    out.append("")

    def atom(S):
        s = str(S).replace("'", "''")
        return f"'{s}'"

    with conn.cursor() as cur:
        cur.execute(f"SELECT student_id, name FROM {config.TABLE_STUDENTS} ORDER BY student_id")
        for row in cur.fetchall():
            sid = row["student_id"]
            name = row["name"].replace("'", "''")
            out.append(f"student('{name}', {atom(sid)}).")

    out.append("")
    out.append("%% Enrollment: enrolled(StudentID, CourseCode)")
    with conn.cursor() as cur:
        cur.execute(f"SELECT student_id, course_code FROM {config.TABLE_ENROLLMENT} ORDER BY student_id, course_code")
        for row in cur.fetchall():
            out.append(f"enrolled({atom(row['student_id'])}, {atom(row['course_code'])}).")
    
    out.append("")
    out.append("%% Passed courses: passed(StudentID, CourseCode) - grade >= 50")
    with conn.cursor() as cur:
        cur.execute(f"SELECT student_id, course_code, grade FROM {config.TABLE_ENROLLMENT} WHERE grade IS NOT NULL AND grade >= 50 ORDER BY student_id, course_code")
        for row in cur.fetchall():
            out.append(f"passed({atom(row['student_id'])}, {atom(row['course_code'])}).")
    
    out.append("")
    out.append("%% Failed courses: failed(StudentID, CourseCode) - grade < 50")
    with conn.cursor() as cur:
        cur.execute(f"SELECT student_id, course_code, grade FROM {config.TABLE_ENROLLMENT} WHERE grade IS NOT NULL AND grade < 50 ORDER BY student_id, course_code")
        for row in cur.fetchall():
            out.append(f"failed({atom(row['student_id'])}, {atom(row['course_code'])}).")

    out.append("")
    with conn.cursor() as cur:
        cur.execute(f"SELECT course_code, prereq_code FROM {config.TABLE_PREREQUISITES} ORDER BY course_code, prereq_code")
        for row in cur.fetchall():
            out.append(f"prerequisite({atom(row['course_code'])}, {atom(row['prereq_code'])}).")

    out.append("")
    with conn.cursor() as cur:
        cur.execute(f"SELECT course_code FROM {config.TABLE_REQUIRED_COURSES} ORDER BY course_code")
        for row in cur.fetchall():
            out.append(f"required_course({atom(row['course_code'])}).")

    out.append("")
    out.append("%% Course semester: course_semester(CourseCode, Semester)")
    try:
        with conn.cursor() as cur:
            cur.execute(f"SELECT course_code, semester FROM {config.TABLE_COURSES} ORDER BY semester, course_code")
            for row in cur.fetchall():
                out.append(f"course_semester({atom(row['course_code'])}, {atom(row['semester'])}).")
    except Exception:
        # Fallback: assign semester by course code pattern (if semester column doesn't exist)
        sem_by_code = {
            'cs101': 'sem1', 'cs102': 'sem1', 'math101': 'sem1',
            'cs201': 'sem2', 'cs202': 'sem2', 'math201': 'sem2',
            'cs301': 'sem3', 'cs302': 'sem3', 'math301': 'sem3',
            'cs401': 'sem4', 'cs402': 'sem4', 'math401': 'sem4',
            'cs501': 'sem5', 'cs502': 'sem5', 'math501': 'sem5',
        }
        with conn.cursor() as cur:
            cur.execute(f"SELECT course_code FROM {config.TABLE_COURSES} ORDER BY course_code")
            courses = [r["course_code"] for r in cur.fetchall()]
        for code in courses:
            sem = sem_by_code.get(code, 'sem1')
            out.append(f"course_semester({atom(code)}, {atom(sem)}).")

    with open(PROLOG_DATA, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Exported Prolog data: {PROLOG_DATA}")


def main():
    try:
        conn = get_connection()
        export_for_haskell(conn)
        export_for_prolog(conn)
        conn.close()
        print("Done. Run Haskell and Prolog; they will use this data.")
    except Exception as e:
        print("Error:", e)
        print("Check config.py (DB_HOST, DB_NAME, DB_USER, DB_PASS) and that MySQL is running.")
        sys.exit(1)


if __name__ == "__main__":
    main()
