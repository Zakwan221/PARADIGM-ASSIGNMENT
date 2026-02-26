"""
Smart University - Python (Flask) interface.
Uses the same MySQL database and table names as the PHP/schema.
Tables: students, courses, enrollment, prerequisites, required_courses, users.
"""
import functools
import json
import subprocess
import os
from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory
import pymysql
import bcrypt

import config
from db import get_connection

# Semester order: sem1 .. sem5 (each has 3 subjects; next semester unlocks when previous is fully passed)
SEMESTERS_ORDER = ["sem1", "sem2", "sem3", "sem4", "sem5"]
# Prolog-aligned: course_code -> semester (used when DB semester column missing or wrong)
COURSE_SEMESTER_MAP = {
    "cs101": "sem1", "cs102": "sem1", "math101": "sem1",
    "cs201": "sem2", "cs202": "sem2", "math201": "sem2",
    "cs301": "sem3", "cs302": "sem3", "math301": "sem3",
    "cs401": "sem4", "cs402": "sem4", "math401": "sem4",
    "cs501": "sem5", "cs502": "sem5", "math501": "sem5",
}


# --- Part C: Student class (name, id, courses, grades) + functional style + predict_performance ---
class Student:
    """Student class with attributes: name, id, courses and grades (Part C multi-paradigm)."""
    def __init__(self, name, id, courses=None, grades=None):
        self.name = name
        self.id = id
        self.courses = courses if courses is not None else []
        self.grades = grades if grades is not None else {}

    def average_grade(self):
        if not self.grades:
            return None
        return sum(self.grades.values()) / len(self.grades)

    def predict_performance(self):
        """Predict performance category based on the student's average grade."""
        avg = self.average_grade()
        if avg is None:
            return "No grades yet"
        if avg >= 80:
            return "Excellent – likely distinction"
        if avg >= 65:
            return "Good – on track"
        if avg >= 50:
            return "Satisfactory – consider support"
        return "At risk – recommend intervention"


app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# Serve images from project Picture folder (logo, backgrounds, etc.)
_project_picture_dir = None
def _picture_dir():
    global _project_picture_dir
    if _project_picture_dir is None:
        _project_picture_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Picture")
    return _project_picture_dir

@app.route("/images/<path:filename>")
def serve_picture(filename):
    return send_from_directory(_picture_dir(), filename)

# --- Auth ---
def require_login(f):
    @functools.wraps(f)
    def wrapped(*args, **kwargs):
        if not session.get("user_id") or not session.get("role"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapped

def require_lecturer(f):
    @functools.wraps(f)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))
        if session.get("role") != "lecturer":
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return wrapped

def is_lecturer():
    return session.get("role") == "lecturer"

# --- Routes ---
@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("index"))
    error = None
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = (request.form.get("password") or "").strip()
        if not username or not password:
            error = "Please enter username and password."
        else:
            conn = get_connection()
            try:
                # 1) Try lecturer: users table (username + password_hash)
                with conn.cursor() as cur:
                    cur.execute(
                        f"SELECT id, username, password_hash, role FROM {config.TABLE_USERS} WHERE username = %s AND role = 'lecturer'",
                        (username,),
                    )
                    user = cur.fetchone()
                if user:
                    pw_hash = (user.get("password_hash") or "").replace("$2y$", "$2b$")
                    if bcrypt.checkpw(password.encode("utf-8"), pw_hash.encode("utf-8")):
                        session["user_id"] = user["id"]
                        session["username"] = user["username"]
                        session["role"] = "lecturer"
                        return redirect(url_for("index"))

                # 2) Try student: students table — name = username, student_id = password (schema: students.student_id, students.name)
                with conn.cursor() as cur:
                    cur.execute(
                        f"SELECT student_id, name FROM {config.TABLE_STUDENTS} WHERE LOWER(TRIM(name)) = LOWER(%s) AND student_id = %s",
                        (username, password),
                    )
                    student = cur.fetchone()
                if student:
                    session["user_id"] = student["student_id"]
                    session["username"] = student["name"]
                    session["role"] = "student"
                    return redirect(url_for("index"))

                error = "Invalid username or password."
            finally:
                conn.close()
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
@require_login
def index():
    """Dashboard: Shows different content for lecturers vs students."""
    # If student, redirect to their dashboard (privacy: students only see their own data)
    if session.get("role") == "student":
        return redirect(url_for("student_dashboard"))
    
    # Lecturer view: Shows all students' data
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(f"SELECT student_id, name FROM {config.TABLE_STUDENTS} ORDER BY student_id")
            students = cur.fetchall()

        student_stats = []
        for row in students:
            sid = row["student_id"]
            with conn.cursor() as cur:
                cur.execute(
                    f"SELECT course_code, grade FROM {config.TABLE_ENROLLMENT} WHERE student_id = %s",
                    (sid,),
                )
                enrollments = cur.fetchall()
            grades = [e["grade"] for e in enrollments if e.get("grade") is not None]
            avg = (sum(grades) / len(grades)) if grades else 0
            courses = [e["course_code"] for e in enrollments]
            grades_dict = {e["course_code"]: float(e["grade"]) for e in enrollments if e.get("grade") is not None}
            # Requirement 1: Student class (name, id, courses, grades); Requirement 3: predict_performance()
            student_obj = Student(row["name"], sid, courses, grades_dict)
            student_stats.append({
                "student_id": student_obj.id,
                "name": student_obj.name,
                "courses": student_obj.courses,
                "grades": student_obj.grades,
                "enrollments": enrollments,
                "average": round(avg, 1),
                "distinction": avg > 80,
                "predict_performance": student_obj.predict_performance(),  # Requirement 3: method to predict performance from average grade
            })

        top_student = None
        top_avg = -1
        for s in student_stats:
            if s["average"] > top_avg:
                top_avg = s["average"]
                top_student = s["name"]

        with conn.cursor() as cur:
            cur.execute(f"SELECT course_code FROM {config.TABLE_REQUIRED_COURSES}")
            required = [r["course_code"] for r in cur.fetchall()]

        graduation_eligible = []
        for s in student_stats:
            completed = [e["course_code"] for e in s["enrollments"]]
            if set(required) <= set(completed):
                graduation_eligible.append(s["name"])

        # Part C Requirement 2: functional-style (lambda, filter, map, reduce) to process and analyze student data
        student_objs = [
            Student(s["name"], s["student_id"], s["courses"], s["grades"])
            for s in student_stats
        ]
        passing_students = list(filter(
            lambda s: s.average_grade() is not None and s.average_grade() >= 50,
            student_objs
        ))
        name_avg_list = list(map(
            lambda s: (s.name, round(s.average_grade(), 1)),
            passing_students
        ))
        # reduce: count of passing students (alternative to len(passing_students))
        passing_count_reduce = functools.reduce(lambda acc, s: acc + 1, passing_students, 0)

        return render_template(
            "index.html",
            student_stats=student_stats,
            top_student=top_student,
            top_avg=top_avg,
            required=required,
            graduation_eligible=graduation_eligible,
            name_avg_list=name_avg_list,
            passing_count_reduce=passing_count_reduce,
        )
    finally:
        conn.close()

@app.route("/add_student", methods=["GET", "POST"])
@require_lecturer
def add_student():
    message = None
    error = None
    if request.method == "POST":
        student_id = (request.form.get("student_id") or "").strip()
        name = (request.form.get("name") or "").strip()
        if not student_id or not name:
            error = "Please fill Student ID and Name."
        else:
            conn = get_connection()
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        f"INSERT INTO {config.TABLE_STUDENTS} (student_id, name) VALUES (%s, %s)",
                        (student_id, name),
                    )
                conn.commit()
                message = "Student registered successfully."
            except pymysql.IntegrityError:
                error = "A student with this ID already exists."
            except Exception as e:
                error = f"Could not save: {e}"
            finally:
                conn.close()
    return render_template("add_student.html", message=message, error=error)

def _normalize_course_semester(c):
    """Ensure course has semester in sem1..sem5 (Prolog-aligned); use COURSE_SEMESTER_MAP if missing."""
    sem = c.get("semester")
    if sem in SEMESTERS_ORDER:
        return c
    code = c.get("course_code") or ""
    c = dict(c)
    c["semester"] = COURSE_SEMESTER_MAP.get(code, "sem1")
    return c

def _courses_by_semester(all_courses):
    """Return dict sem_name -> list of course dicts. Uses normalized semester (Prolog-aligned)."""
    normalized = [_normalize_course_semester(c) for c in all_courses]
    out = {}
    for sem in SEMESTERS_ORDER:
        out[sem] = [c for c in normalized if c.get("semester") == sem]
    return out

def _passed_in_semester(enrollments, course_codes, passing_grade=50):
    """Return list of course codes that are passed (grade >= passing_grade). Prolog-aligned: passed = grade >= 50."""
    codes = {c["course_code"] for c in course_codes}
    result = []
    for r in enrollments:
        if r["course_code"] not in codes:
            continue
        g = r.get("grade")
        if g is None:
            continue
        try:
            num_grade = float(g) if not isinstance(g, (int, float)) else g
        except (TypeError, ValueError):
            continue
        if num_grade >= passing_grade:
            result.append(r["course_code"])
    return result

@app.route("/enroll_courses", methods=["GET", "POST"])
@require_login
def enroll_courses():
    """Student enrollment: select and enroll in courses (sem1 through sem5 if eligible)."""
    if session.get("role") != "student":
        return redirect(url_for("index"))
    
    student_id = session.get("user_id")
    message = None
    error = None
    PASSING_GRADE = 50
    
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            try:
                cur.execute(
                    f"SELECT course_code, course_name, semester FROM {config.TABLE_COURSES} ORDER BY course_code"
                )
                all_courses = cur.fetchall()
            except Exception:
                cur.execute(
                    f"SELECT course_code, course_name FROM {config.TABLE_COURSES} ORDER BY course_code"
                )
                all_courses = [dict(r, semester=None) for r in cur.fetchall()]
        # Normalize semester so sem3/sem4/sem5 work (Prolog logic); map by course_code if DB has wrong/missing semester
        all_courses = [_normalize_course_semester(c) for c in all_courses]
        by_sem = _courses_by_semester(all_courses)
        sem1_courses = by_sem["sem1"]
        sem2_courses = by_sem["sem2"]
        sem3_courses = by_sem["sem3"]
        sem4_courses = by_sem["sem4"]
        sem5_courses = by_sem["sem5"]
        
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT course_code, grade, letter_grade, grade_point FROM {config.TABLE_ENROLLMENT} WHERE student_id = %s",
                (student_id,)
            )
            enrollments = cur.fetchall()
        enrolled = [r["course_code"] for r in enrollments]
        enrollment_details = {
            r["course_code"]: {
                "grade": r.get("grade"),
                "letter_grade": r.get("letter_grade"),
                "grade_point": r.get("grade_point")
            } for r in enrollments
        }
        
        # Eligibility (Prolog logic): can enroll in sem N+1 only if sem N has courses AND all passed; cascade so sem5 requires sem4,sem3,sem2,sem1
        sem1_passed = _passed_in_semester(enrollments, sem1_courses, PASSING_GRADE)
        sem2_passed = _passed_in_semester(enrollments, sem2_courses, PASSING_GRADE)
        sem3_passed = _passed_in_semester(enrollments, sem3_courses, PASSING_GRADE)
        sem4_passed = _passed_in_semester(enrollments, sem4_courses, PASSING_GRADE)
        def _all_passed(passed_list, courses_list):
            return len(courses_list) > 0 and len(passed_list) >= len(courses_list)
        can_enroll_sem2 = _all_passed(sem1_passed, sem1_courses)
        can_enroll_sem3 = _all_passed(sem2_passed, sem2_courses) and can_enroll_sem2
        can_enroll_sem4 = _all_passed(sem3_passed, sem3_courses) and can_enroll_sem3
        can_enroll_sem5 = _all_passed(sem4_passed, sem4_courses) and can_enroll_sem4
        
        if request.method == "POST":
            selected = request.form.getlist("courses")
            semester = request.form.get("semester", "sem1")
            
            if not selected:
                error = "Please select at least one course."
            else:
                eligibility_ok = True
                if semester == "sem2" and not can_enroll_sem2:
                    error = "You must pass all Semester 1 courses before enrolling in Semester 2."
                    eligibility_ok = False
                elif semester == "sem3" and not can_enroll_sem3:
                    error = "You must pass all Semester 2 courses before enrolling in Semester 3."
                    eligibility_ok = False
                elif semester == "sem4" and not can_enroll_sem4:
                    error = "You must pass all Semester 3 courses before enrolling in Semester 4."
                    eligibility_ok = False
                elif semester == "sem5" and not can_enroll_sem5:
                    error = "You must pass all Semester 4 courses before enrolling in Semester 5."
                    eligibility_ok = False
                
                if eligibility_ok:
                    try:
                        with conn.cursor() as cur:
                            for course_code in selected:
                                if course_code not in enrolled:
                                    cur.execute(
                                        f"INSERT INTO {config.TABLE_ENROLLMENT} (student_id, course_code, grade) VALUES (%s, %s, NULL)",
                                        (student_id, course_code)
                                    )
                        conn.commit()
                        message = f"Successfully enrolled in {len(selected)} course(s)."
                        with conn.cursor() as cur:
                            cur.execute(
                                f"SELECT course_code, grade, letter_grade, grade_point FROM {config.TABLE_ENROLLMENT} WHERE student_id = %s",
                                (student_id,)
                            )
                            enrollments = cur.fetchall()
                        enrolled = [r["course_code"] for r in enrollments]
                        enrollment_details = {
                            r["course_code"]: {
                                "grade": r.get("grade"),
                                "letter_grade": r.get("letter_grade"),
                                "grade_point": r.get("grade_point")
                            } for r in enrollments
                        }
                        sem1_passed = _passed_in_semester(enrollments, sem1_courses, PASSING_GRADE)
                        sem2_passed = _passed_in_semester(enrollments, sem2_courses, PASSING_GRADE)
                        sem3_passed = _passed_in_semester(enrollments, sem3_courses, PASSING_GRADE)
                        sem4_passed = _passed_in_semester(enrollments, sem4_courses, PASSING_GRADE)
                        can_enroll_sem2 = _all_passed(sem1_passed, sem1_courses)
                        can_enroll_sem3 = _all_passed(sem2_passed, sem2_courses) and can_enroll_sem2
                        can_enroll_sem4 = _all_passed(sem3_passed, sem3_courses) and can_enroll_sem3
                        can_enroll_sem5 = _all_passed(sem4_passed, sem4_courses) and can_enroll_sem4
                    except Exception as e:
                        error = f"Could not enroll: {e}"
                        conn.rollback()
        
        # First incomplete semester (Prolog: student_current_semester) — for "above semester is not eligible"
        first_incomplete_semester = None
        for sem, passed_list, courses_list in [
            ("sem1", sem1_passed, sem1_courses),
            ("sem2", sem2_passed, sem2_courses),
            ("sem3", sem3_passed, sem3_courses),
            ("sem4", sem4_passed, sem4_courses),
        ]:
            if len(passed_list) < len(courses_list):
                first_incomplete_semester = sem
                break
        first_incomplete_sem_num = {"sem1": 1, "sem2": 2, "sem3": 3, "sem4": 4}.get(first_incomplete_semester, 1)
        
        return render_template(
            "enroll_courses.html",
            sem1_courses=sem1_courses,
            sem2_courses=sem2_courses,
            sem3_courses=sem3_courses,
            sem4_courses=sem4_courses,
            sem5_courses=sem5_courses,
            enrolled=enrolled,
            enrollment_details=enrollment_details,
            can_enroll_sem2=can_enroll_sem2,
            can_enroll_sem3=can_enroll_sem3,
            can_enroll_sem4=can_enroll_sem4,
            can_enroll_sem5=can_enroll_sem5,
            sem1_passed=sem1_passed,
            sem1_total=len(sem1_courses),
            sem2_passed=sem2_passed,
            sem2_total=len(sem2_courses),
            sem3_passed=sem3_passed,
            sem3_total=len(sem3_courses),
            sem4_passed=sem4_passed,
            sem4_total=len(sem4_courses),
            first_incomplete_semester=first_incomplete_semester,
            first_incomplete_sem_num=first_incomplete_sem_num,
            message=message,
            error=error
        )
    finally:
        conn.close()

@app.route("/assign_grades", methods=["GET", "POST"])
@require_lecturer
def assign_grades():
    """Lecturer: view student enrollments and assign/edit grades."""
    message = None
    error = None
    
    conn = get_connection()
    try:
        if request.method == "POST":
            action = request.form.get("action", "")

            # New feature: Save all grades at once (save 1-by-1 unchanged)
            if action == "save_all":
                grades_data_str = request.form.get("grades_data", "[]")
                try:
                    grades_list = json.loads(grades_data_str)
                except (ValueError, TypeError):
                    grades_list = []
                updated = 0
                errors = []
                for item in grades_list:
                    sid = item.get("student_id")
                    code = item.get("course_code")
                    score_str = str(item.get("score", "")).strip()
                    if sid is None or code is None or not score_str:
                        continue
                    sid, code = str(sid), str(code)
                    try:
                        score = int(score_str)
                        if score < 0 or score > 100:
                            errors.append(f"{code}: score must be 0–100")
                            continue
                    except ValueError:
                        errors.append(f"{code}: invalid score")
                        continue
                    grade_info = calculate_grade_haskell(score)
                    if not grade_info:
                        errors.append(f"{code}: could not calculate grade")
                        continue
                    letter_grade, grade_point, status = grade_info
                    try:
                        with conn.cursor() as cur:
                            cur.execute(
                                f"UPDATE {config.TABLE_ENROLLMENT} SET grade = %s, letter_grade = %s, grade_point = %s WHERE student_id = %s AND course_code = %s",
                                (score, letter_grade, grade_point, sid, code)
                            )
                        conn.commit()
                        updated += 1
                    except Exception as e:
                        errors.append(f"{code}: {e}")
                        conn.rollback()
                try:
                    from export_db_for_haskell_prolog import export_for_prolog
                    export_for_prolog(conn)
                except Exception as e:
                    print(f"Warning: Could not re-export Prolog data: {e}")
                if updated:
                    message = f"Saved {updated} grade(s) successfully."
                if errors:
                    error = "; ".join(errors[:5])
                    if len(errors) > 5:
                        error += f" (+{len(errors) - 5} more)"
            else:
                # Save one by one (unchanged)
                student_id = request.form.get("student_id")
                course_code = request.form.get("course_code")
                score_str = request.form.get("score", "").strip()

                if not score_str:
                    error = "Please enter a score."
                else:
                    try:
                        score = int(score_str)
                        if score < 0 or score > 100:
                            error = "Score must be between 0 and 100."
                        else:
                            # Calculate grade using Haskell
                            grade_info = calculate_grade_haskell(score)
                            if grade_info:
                                letter_grade, grade_point, status = grade_info

                                # Update enrollment with grade, letter_grade, and grade_point (store in database)
                                with conn.cursor() as cur:
                                    cur.execute(
                                        f"UPDATE {config.TABLE_ENROLLMENT} SET grade = %s, letter_grade = %s, grade_point = %s WHERE student_id = %s AND course_code = %s",
                                        (score, letter_grade, grade_point, student_id, course_code)
                                    )
                                conn.commit()

                                # Check if this was a retake (failed -> passed)
                                action = request.form.get("action", "")
                                if action == "retake" and score >= 50:
                                    message = f"Retake successful! Grade updated: {score}% -> {letter_grade} ({grade_point} - {status}). Student can now proceed."
                                elif action == "retake" and score < 50:
                                    message = f"Retake grade updated: {score}% -> {letter_grade} ({grade_point} - {status}). Student must retake again (score < 50%)."
                                else:
                                    message = f"Grade assigned: {score}% -> {letter_grade} ({grade_point} - {status})"

                                # Re-export Prolog data to update passed/failed facts after grade change
                                try:
                                    from export_db_for_haskell_prolog import export_for_prolog
                                    export_for_prolog(conn)
                                except Exception as e:
                                    print(f"Warning: Could not re-export Prolog data: {e}")
                                    pass  # Don't fail if export fails
                            else:
                                error = "Could not calculate grade. Please check Haskell installation."
                    except ValueError:
                        error = "Invalid score format. Please enter a number."
                    except Exception as e:
                        error = f"Could not save grade: {e}"
                        conn.rollback()
        
        # Get all students with their enrollments (including stored letter_grade and grade_point)
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT s.student_id, s.name, e.course_code, e.grade, e.letter_grade, e.grade_point, c.course_name, c.semester "
                f"FROM {config.TABLE_STUDENTS} s "
                f"LEFT JOIN {config.TABLE_ENROLLMENT} e ON s.student_id = e.student_id "
                f"LEFT JOIN {config.TABLE_COURSES} c ON e.course_code = c.course_code "
                f"ORDER BY s.student_id, c.semester, e.course_code"
            )
            enrollments = cur.fetchall()
        
        # Group by student (use stored grade information from database)
        students_data = []
        current_student = None
        for row in enrollments:
            sid = row["student_id"]
            if current_student is None or current_student["student_id"] != sid:
                # New student
                if current_student is not None:
                    # Calculate semester averages before adding
                    current_student = calculate_semester_averages(current_student)
                    students_data.append(current_student)
                current_student = {
                    "student_id": sid,
                    "name": row["name"],
                    "enrollments": []
                }
            if row["course_code"]:  # Only add if enrolled
                grade = row["grade"]
                # Use stored values from database (not calculated on the fly)
                letter_grade = row.get("letter_grade")
                grade_point = row.get("grade_point")
                is_passed = None
                
                if grade is not None:
                    # If letter_grade/grade_point not stored, calculate them (for backward compatibility)
                    if letter_grade is None or grade_point is None:
                        grade_info = calculate_grade_haskell(grade)
                        if grade_info:
                            letter_grade, grade_point, status = grade_info
                            # Update database with calculated values
                            try:
                                with conn.cursor() as cur:
                                    cur.execute(
                                        f"UPDATE {config.TABLE_ENROLLMENT} SET letter_grade = %s, grade_point = %s WHERE student_id = %s AND course_code = %s",
                                        (letter_grade, grade_point, sid, row["course_code"])
                                    )
                                conn.commit()
                            except:
                                pass
                    is_passed = grade >= 50
                
                current_student["enrollments"].append({
                    "course_code": row["course_code"],
                    "course_name": row["course_name"],
                    "semester": row["semester"],
                    "grade": grade,
                    "letter_grade": letter_grade,  # From database
                    "grade_point": grade_point,     # From database
                    "is_passed": is_passed
                })
        if current_student is not None:
            # Calculate semester averages before adding
            current_student = calculate_semester_averages(current_student)
            students_data.append(current_student)
        
        return render_template(
            "assign_grades.html",
            students_data=students_data,
            message=message,
            error=error
        )
    finally:
        conn.close()

def calculate_semester_averages(student_data):
    """Calculate semester averages (GPA) for sem1 through sem5."""
    sem_grades = {sem: [] for sem in SEMESTERS_ORDER}
    for enroll in student_data["enrollments"]:
        if enroll.get("grade_point") is not None and enroll.get("semester") in sem_grades:
            sem_grades[enroll["semester"]].append(enroll["grade_point"])
    for sem in SEMESTERS_ORDER:
        g = sem_grades[sem]
        student_data[f"{sem}_average"] = round(sum(g) / len(g), 2) if g else None
        student_data[f"{sem}_count"] = len(g)
    
    # Check for failed courses
    failed_courses = []
    for enroll in student_data["enrollments"]:
        if enroll.get("is_passed") == False:
            failed_courses.append({
                "course_code": enroll["course_code"],
                "semester": enroll["semester"],
                "course_name": enroll["course_name"]
            })
    student_data["failed_courses"] = failed_courses
    
    # Check retake requirements using Prolog logic
    student_data["retake_requirements"] = check_retake_requirements_prolog(
        student_data["student_id"], failed_courses
    )
    
    return student_data

def check_retake_requirements_prolog(student_id, failed_courses):
    """Use Prolog logic to determine retake requirements (sem1..sem5 progression and graduation)."""
    if not failed_courses:
        return None
    for sem, next_sem_label in [
        ("sem1", "Semester 2"), ("sem2", "Semester 3"), ("sem3", "Semester 4"), ("sem4", "Semester 5")
    ]:
        failed = [f for f in failed_courses if f["semester"] == sem]
        if failed:
            return {
                "type": f"cannot_proceed_{sem}",
                "message": f"Must pass all {sem.upper()} courses before proceeding to {next_sem_label}",
                "failed_courses": failed
            }
    sem5_failed = [f for f in failed_courses if f["semester"] == "sem5"]
    if sem5_failed:
        return {
            "type": "cannot_graduate",
            "message": "Must pass all required courses to graduate",
            "failed_courses": sem5_failed
        }
    return None

def calculate_grade_haskell(score):
    """Call Haskell to calculate grade from score. Returns (letter_grade, grade_point, status) or None."""
    try:
        # Path to Haskell GradeCalculator
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        haskell_file = os.path.join(base_dir, "PartA_Haskell", "GradeCalculator.hs")
        haskell_dir = os.path.join(base_dir, "PartA_Haskell")
        
        # Try different Haskell commands
        commands = [
            ["runhaskell", haskell_file, str(score)],  # Simple runhaskell (no imports needed)
        ]
        
        for cmd in commands:
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=5,
                    cwd=haskell_dir,
                    shell=False
                )
                
                if result.returncode == 0:
                    # Parse output: "85 -> A | 4.0 | Cemerlang"
                    output = result.stdout.strip()
                    if " -> " in output and " | " in output:
                        parts = output.split(" | ")
                        if len(parts) >= 3:
                            letter = parts[0].split(" -> ")[1].strip()
                            point = float(parts[1].strip())
                            status = parts[2].strip()
                            return (letter, point, status)
            except (FileNotFoundError, subprocess.TimeoutExpired):
                continue
        
        # Fallback: Use Python implementation (same logic as Haskell)
        # This ensures the system works even if Haskell is not installed
        return calculate_grade_python(score)
    except Exception as e:
        print(f"Error calling Haskell: {e}")
        # Fallback to Python implementation
        return calculate_grade_python(score)

def calculate_grade_python(score):
    """Python fallback implementation of Haskell grading logic."""
    if score >= 90 and score <= 100:
        return ("A+", 4.00, "Amat Cemerlang")
    elif score >= 80 and score <= 89:
        return ("A", 4.00, "Cemerlang")
    elif score >= 75 and score <= 79:
        return ("A-", 3.75, "Cemerlang")
    elif score >= 70 and score <= 74:
        return ("B+", 3.50, "Kepujian")
    elif score >= 65 and score <= 69:
        return ("B", 3.00, "Kepujian")
    elif score >= 60 and score <= 64:
        return ("B-", 2.75, "Lulus")
    elif score >= 55 and score <= 59:
        return ("C+", 2.50, "Lulus")
    elif score >= 50 and score <= 54:
        return ("C", 2.00, "Lulus")
    elif score >= 47 and score <= 49:
        return ("C-", 1.75, "Lulus")
    elif score >= 44 and score <= 46:
        return ("D+", 1.50, "Lulus")
    elif score >= 40 and score <= 43:
        return ("D", 1.00, "Lulus")
    else:
        return ("F", 0.00, "Gagal")

@app.route("/student_dashboard")
@require_login
def student_dashboard():
    """Student view: courses they can enroll in (by semester) and graduation status."""
    if session.get("role") != "student":
        return redirect(url_for("index"))
    
    student_id = session.get("user_id")  # student_id from login
    conn = get_connection()
    try:
        # Get student's completed courses (with passing grade >= 50) - includes stored grade info
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT course_code, grade, letter_grade, grade_point FROM {config.TABLE_ENROLLMENT} WHERE student_id = %s",
                (student_id,),
            )
            enrollments = cur.fetchall()
        # Only count courses with passing grade (>= 50) as completed
        PASSING_GRADE = 50
        completed = [
            r["course_code"] for r in enrollments 
            if r.get("grade") is not None and r["grade"] >= PASSING_GRADE
        ]
        # All enrollments (including failed) for display
        all_enrolled = [r["course_code"] for r in enrollments]

        # Get prerequisites
        with conn.cursor() as cur:
            cur.execute(f"SELECT course_code, prereq_code FROM {config.TABLE_PREREQUISITES}")
            prereqs = {}
            for r in cur.fetchall():
                prereqs.setdefault(r["course_code"], []).append(r["prereq_code"])

        # Get all courses with semester (fallback if semester column doesn't exist); normalize for Prolog sem1..sem5
        try:
            with conn.cursor() as cur:
                cur.execute(f"SELECT course_code, course_name, semester FROM {config.TABLE_COURSES} ORDER BY course_code")
                all_courses = cur.fetchall()
        except Exception:
            with conn.cursor() as cur:
                cur.execute(f"SELECT course_code, course_name FROM {config.TABLE_COURSES} ORDER BY course_code")
                all_courses = [dict(r, semester=None) for r in cur.fetchall()]
        all_courses = [_normalize_course_semester(c) for c in all_courses]
        by_sem = _courses_by_semester(all_courses)
        sem_codes = {sem: [c["course_code"] for c in by_sem[sem]] for sem in SEMESTERS_ORDER}
        completed_per_sem = {sem: [c for c in completed if c in sem_codes[sem]] for sem in SEMESTERS_ORDER}
        # Current semester: first semester where not all courses are completed
        current_semester = "sem5"
        for sem in SEMESTERS_ORDER:
            if len(completed_per_sem[sem]) < len(sem_codes[sem]):
                current_semester = sem
                break

        enrollment_data = {
            r["course_code"]: {"grade": r.get("grade"), "letter_grade": r.get("letter_grade"), "grade_point": r.get("grade_point")}
            for r in enrollments
        }

        # Build with_status for each semester
        semesters_with_status = []
        for sem in SEMESTERS_ORDER:
            all_sem_courses = by_sem[sem]
            with_status = []
            for c in all_sem_courses:
                code = c["course_code"]
                enroll_info = enrollment_data.get(code, {})
                is_enrolled = code in all_enrolled
                is_completed = code in completed
                is_failed = is_enrolled and not is_completed
                needed_prereqs = prereqs.get(code, [])
                missing_prereqs = [p for p in needed_prereqs if p not in completed]
                is_eligible = not is_enrolled and len(missing_prereqs) == 0
                with_status.append({
                    **c,
                    "is_completed": is_completed,
                    "is_failed": is_failed,
                    "is_eligible": is_eligible,
                    "missing_prereqs": missing_prereqs,
                    "grade": enroll_info.get("grade"),
                    "letter_grade": enroll_info.get("letter_grade"),
                    "grade_point": enroll_info.get("grade_point"),
                })
            semesters_with_status.append({
                "semester": sem,
                "courses": sem_codes[sem],
                "with_status": with_status,
                "completed_count": len(completed_per_sem[sem]),
                "total": len(sem_codes[sem]),
            })

        with conn.cursor() as cur:
            cur.execute(f"SELECT course_code FROM {config.TABLE_REQUIRED_COURSES}")
            required = [r["course_code"] for r in cur.fetchall()]
        can_graduate = set(required) <= set(completed)
        # First incomplete semester (Prolog: student_current_semester) — for "above semester is not eligible"
        first_incomplete_semester = None
        for sem in SEMESTERS_ORDER:
            if len(completed_per_sem[sem]) < len(sem_codes[sem]):
                first_incomplete_semester = sem
                break
        first_incomplete_sem_num = {"sem1": 1, "sem2": 2, "sem3": 3, "sem4": 4, "sem5": 5}.get(first_incomplete_semester, None)

        return render_template(
            "student_dashboard.html",
            student_id=student_id,
            completed=completed,
            all_enrolled=all_enrolled,
            current_semester=current_semester,
            semesters_with_status=semesters_with_status,
            required=required,
            can_graduate=can_graduate,
            passing_grade=50,
            first_incomplete_semester=first_incomplete_semester,
            first_incomplete_sem_num=first_incomplete_sem_num,
        )
    finally:
        conn.close()

CREDITS_PER_COURSE = 3  # For transcript

@app.route("/my_transcript")
@require_login
def my_transcript():
    """Student: view and download academic transcript (only semesters that have been graded)."""
    if session.get("role") != "student":
        return redirect(url_for("index"))
    student_id = session.get("user_id")
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT name FROM {config.TABLE_STUDENTS} WHERE student_id = %s",
                (student_id,),
            )
            row = cur.fetchone()
        if not row:
            return redirect(url_for("logout"))
        student_name = row["name"]

        with conn.cursor() as cur:
            cur.execute(
                f"""SELECT e.course_code, e.grade, e.letter_grade, e.grade_point, c.course_name, c.semester
                    FROM {config.TABLE_ENROLLMENT} e
                    JOIN {config.TABLE_COURSES} c ON e.course_code = c.course_code
                    WHERE e.student_id = %s AND e.grade IS NOT NULL
                    ORDER BY c.semester, e.course_code""",
                (student_id,),
            )
            rows = cur.fetchall()
        # Normalize semester if needed
        for r in rows:
            if r.get("semester") not in SEMESTERS_ORDER and r.get("course_code") in COURSE_SEMESTER_MAP:
                r["semester"] = COURSE_SEMESTER_MAP[r["course_code"]]

        # Group by semester (only semesters that have graded courses)
        by_sem = {}
        for r in rows:
            sem = r.get("semester") or COURSE_SEMESTER_MAP.get(r["course_code"], "sem1")
            if sem not in by_sem:
                by_sem[sem] = []
            gp = r.get("grade_point")
            if gp is not None:
                try:
                    gp = float(gp)
                except (TypeError, ValueError):
                    gp = 0.0
            by_sem[sem].append({
                "course_code": r["course_code"],
                "course_name": r["course_name"],
                "letter_grade": r.get("letter_grade") or "—",
                "grade_point": gp,
                "credits": CREDITS_PER_COURSE,
            })

        # Build semester rows in order (sem1, sem2, ...) with term and cumulative GPA
        semester_rows = []
        total_credits = 0
        total_quality = 0.0
        deans_list_semesters = []

        for sem in SEMESTERS_ORDER:
            if sem not in by_sem or not by_sem[sem]:
                continue
            courses = by_sem[sem]
            term_credits = sum(c["credits"] for c in courses)
            term_quality = sum(c["credits"] * (c["grade_point"] or 0) for c in courses)
            term_gpa = round(term_quality / term_credits, 2) if term_credits else 0
            total_credits += term_credits
            total_quality += term_quality
            cum_gpa = round(total_quality / total_credits, 2) if total_credits else 0
            sem_num = int(sem.replace("sem", "")) if sem.replace("sem", "").isdigit() else 0
            if term_gpa >= 3.5:
                deans_list_semesters.append(sem_num)
            semester_rows.append({
                "semester": sem,
                "sem_num": sem_num,
                "courses": courses,
                "term_credits": term_credits,
                "term_quality": round(term_quality, 2),
                "term_gpa": term_gpa,
                "cumulative_credits": total_credits,
                "cumulative_gpa": cum_gpa,
            })

        overall_gpa = round(total_quality / total_credits, 2) if total_credits else 0

        with conn.cursor() as cur:
            cur.execute(f"SELECT course_code FROM {config.TABLE_REQUIRED_COURSES}")
            required = [r["course_code"] for r in cur.fetchall()]
            cur.execute(
                f"SELECT course_code FROM {config.TABLE_ENROLLMENT} WHERE student_id = %s AND grade IS NOT NULL AND grade >= 50",
                (student_id,),
            )
            passed = [r["course_code"] for r in cur.fetchall()]
        all_required_passed = set(required) <= set(passed)
        graduated_with_distinction = all_required_passed and overall_gpa >= 3.5

        return render_template(
            "my_transcript.html",
            student_name=student_name,
            student_id=student_id,
            semester_rows=semester_rows,
            total_credits=total_credits,
            total_quality=round(total_quality, 2),
            overall_gpa=overall_gpa,
            deans_list_semesters=deans_list_semesters,
            graduated_with_distinction=graduated_with_distinction,
        )
    finally:
        conn.close()

@app.route("/eligible_enroll")
@require_login
def eligible_enroll():
    """Course recommendations: Students see only their own, Lecturers see all."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(f"SELECT course_code, prereq_code FROM {config.TABLE_PREREQUISITES}")
            rows = cur.fetchall()
        prereqs = {}
        for r in rows:
            prereqs.setdefault(r["course_code"], []).append(r["prereq_code"])

        with conn.cursor() as cur:
            cur.execute(f"SELECT course_code FROM {config.TABLE_COURSES} ORDER BY course_code")
            all_courses = [r["course_code"] for r in cur.fetchall()]

        # Privacy: Students only see their own recommendations
        if session.get("role") == "student":
            student_id = session.get("user_id")
            with conn.cursor() as cur:
                cur.execute(
                    f"SELECT name FROM {config.TABLE_STUDENTS} WHERE student_id = %s",
                    (student_id,)
                )
                student_row = cur.fetchone()
            if not student_row:
                return redirect(url_for("logout"))
            
            with conn.cursor() as cur:
                cur.execute(
                    f"SELECT course_code FROM {config.TABLE_ENROLLMENT} WHERE student_id = %s",
                    (student_id,),
                )
                completed = [r["course_code"] for r in cur.fetchall()]
            
            eligible = []
            for course in all_courses:
                if course in completed:
                    continue
                needed = prereqs.get(course, [])
                if all(p in completed for p in needed):
                    eligible.append(course)
            
            recommendations = [{
                "student_id": student_id,
                "name": student_row["name"],
                "completed": completed,
                "recommended": eligible,
            }]
        else:
            # Lecturer view: Shows all students
            with conn.cursor() as cur:
                cur.execute(f"SELECT student_id, name FROM {config.TABLE_STUDENTS} ORDER BY student_id")
                students = cur.fetchall()

            recommendations = []
            for row in students:
                sid = row["student_id"]
                with conn.cursor() as cur:
                    cur.execute(
                        f"SELECT course_code FROM {config.TABLE_ENROLLMENT} WHERE student_id = %s",
                        (sid,),
                    )
                    completed = [r["course_code"] for r in cur.fetchall()]
                eligible = []
                for course in all_courses:
                    if course in completed:
                        continue
                    needed = prereqs.get(course, [])
                    if all(p in completed for p in needed):
                        eligible.append(course)
                recommendations.append({
                    "student_id": sid,
                    "name": row["name"],
                    "completed": completed,
                    "recommended": eligible,
                })

        return render_template("eligible_enroll.html", recommendations=recommendations)
    finally:
        conn.close()

@app.route("/analyze_graph")
@require_lecturer
def analyze_graph():
    """Lecturer: Display graphs for each student by semester; show semester-by-semester improvement."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT s.student_id, s.name, e.course_code, e.grade, e.letter_grade, e.grade_point, c.course_name, c.semester "
                f"FROM {config.TABLE_STUDENTS} s "
                f"LEFT JOIN {config.TABLE_ENROLLMENT} e ON s.student_id = e.student_id "
                f"LEFT JOIN {config.TABLE_COURSES} c ON e.course_code = c.course_code "
                f"ORDER BY s.student_id, c.semester, e.course_code"
            )
            rows = cur.fetchall()
        # Group by student and compute semester averages (reuse same structure as assign_grades)
        students_chart = []
        current = None
        for row in rows:
            sid = row["student_id"]
            if current is None or current["student_id"] != sid:
                if current is not None:
                    _add_semester_averages_to_student(current)
                    students_chart.append(current)
                current = {"student_id": sid, "name": row["name"], "enrollments": []}
            if row["course_code"]:
                grade = row["grade"]
                letter_grade = row.get("letter_grade")
                grade_point = row.get("grade_point")
                if grade is not None and (letter_grade is None or grade_point is None):
                    gi = calculate_grade_haskell(grade)
                    if gi:
                        letter_grade, grade_point, _ = gi
                current["enrollments"].append({
                    "course_code": row["course_code"],
                    "semester": row["semester"],
                    "grade": grade,
                    "grade_point": grade_point,
                })
        if current is not None:
            _add_semester_averages_to_student(current)
            students_chart.append(current)
        return render_template("analyze_graph.html", students_chart=students_chart)
    finally:
        conn.close()

def _add_semester_averages_to_student(student):
    """Add sem1_average..sem5_average and improvement flag for analyze graph."""
    sem_grades = {sem: [] for sem in SEMESTERS_ORDER}
    for enroll in student.get("enrollments", []):
        if enroll.get("grade_point") is not None and enroll.get("semester") in sem_grades:
            sem_grades[enroll["semester"]].append(enroll["grade_point"])
    for sem in SEMESTERS_ORDER:
        g = sem_grades[sem]
        student[f"{sem}_average"] = round(sum(g) / len(g), 2) if g else None
    avgs = [student.get(f"{sem}_average") for sem in SEMESTERS_ORDER]
    avgs = [a for a in avgs if a is not None]
    student["improvement"] = len(avgs) >= 2 and avgs[-1] > avgs[0]
    student["has_improvement_data"] = len(avgs) >= 2
    student["semester_labels"] = ["Sem 1", "Sem 2", "Sem 3", "Sem 4", "Sem 5"]
    student["semester_values"] = [student.get(f"sem{i}_average") for i in [1, 2, 3, 4, 5]]

@app.route("/top_student_by_subject", methods=["GET", "POST"])
@require_lecturer
def top_student_by_subject():
    """Lecturer: Find top-scoring student for a specific subject (all semesters 1–5) using Haskell."""
    result = None
    error = None
    
    conn = get_connection()
    try:
        # Get all courses for dropdown (include semester; order by semester then code so sem1..sem5 and new subjects appear)
        with conn.cursor() as cur:
            try:
                cur.execute(
                    f"SELECT course_code, course_name, semester FROM {config.TABLE_COURSES} ORDER BY semester, course_code"
                )
                courses = cur.fetchall()
            except Exception:
                cur.execute(f"SELECT course_code, course_name FROM {config.TABLE_COURSES} ORDER BY course_code")
                courses = [dict(**r, semester=None) for r in cur.fetchall()]
        
        if request.method == "POST":
            course_code = request.form.get("course_code", "").strip()
            
            if not course_code:
                error = "Please select a subject."
            else:
                # First, check if there are any students with grades for this subject
                with conn.cursor() as cur:
                    cur.execute(
                        f"SELECT COUNT(*) as count FROM {config.TABLE_ENROLLMENT} WHERE course_code = %s AND grade IS NOT NULL",
                        (course_code,)
                    )
                    grade_count = cur.fetchone()["count"]
                
                if grade_count == 0:
                    error = f"No students found with grades for {course_code}. Please assign grades to students enrolled in this subject first."
                else:
                    # Export data for Haskell (REQUIRED before calling Haskell)
                    try:
                        import sys
                        export_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export_db_for_haskell_prolog.py")
                        sys.path.insert(0, os.path.dirname(export_path))
                        from export_db_for_haskell_prolog import export_for_haskell
                        export_for_haskell(conn)
                        print(f"Data exported for Haskell analysis ({grade_count} enrollments with grades for {course_code})")
                    except Exception as e:
                        error = f"Error exporting data for Haskell: {e}. Please check database connection."
                        import traceback
                        traceback.print_exc()
                        return render_template(
                            "top_student_by_subject.html",
                            courses=courses,
                            result=None,
                            error=error
                        )
                    
                    # Call Haskell to find top student and all students for this subject
                    haskell_result = find_top_student_by_subject_haskell(course_code)
                
                    if haskell_result:
                        # Get course name
                        course_name = next((c["course_name"] for c in courses if c["course_code"] == course_code), course_code)
                        result = {
                            "course_code": course_code,
                            "course_name": course_name,
                            "top_student": haskell_result["top_student"],
                            "top_grade": haskell_result["top_grade"],
                            "all_students": haskell_result["all_students"]  # List of (name, grade) tuples
                        }
                    else:
                        # Fallback: Query database directly if Haskell fails
                        print(f"Haskell failed, trying database fallback for {course_code}")
                        with conn.cursor() as cur:
                            cur.execute(
                                f"""
                                SELECT s.name, e.grade 
                                FROM {config.TABLE_ENROLLMENT} e
                                JOIN {config.TABLE_STUDENTS} s ON e.student_id = s.student_id
                                WHERE e.course_code = %s AND e.grade IS NOT NULL
                                ORDER BY e.grade DESC
                                """,
                                (course_code,)
                            )
                            db_results = cur.fetchall()
                        
                        if db_results:
                            # Use database results as fallback
                            all_students_db = [(r["name"], int(round(float(r["grade"])))) for r in db_results]
                            top_student_db = all_students_db[0]  # Already sorted DESC
                            course_name = next((c["course_name"] for c in courses if c["course_code"] == course_code), course_code)
                            result = {
                                "course_code": course_code,
                                "course_name": course_name,
                                "top_student": top_student_db[0],
                                "top_grade": top_student_db[1],
                                "all_students": all_students_db
                            }
                            print(f"Using database fallback: Found {len(all_students_db)} students")
                        else:
                            error = f"No students found with grades for {course_code} in database. Please assign grades to students enrolled in this subject."
        
        return render_template(
            "top_student_by_subject.html",
            courses=courses,
            result=result,
            error=error
        )
    finally:
        conn.close()

def find_top_student_by_subject_haskell(course_code):
    """Call Haskell to find top-scoring student and all students for a specific subject.
    Returns dict with 'top_student', 'top_grade', and 'all_students' list of (name, grade) tuples."""
    try:
        # Path to Haskell TopStudentBySubject
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        haskell_file = os.path.join(base_dir, "PartA_Haskell", "TopStudentBySubject.hs")
        haskell_dir = os.path.join(base_dir, "PartA_Haskell")
        data_file = os.path.join(haskell_dir, "students_grades.txt")
        
        # Check if data file exists
        if not os.path.exists(data_file):
            print(f"Error: Data file not found: {data_file}")
            return None
        
        # Run Haskell: runhaskell TopStudentBySubject.hs <course_code>
        result = subprocess.run(
            ["runhaskell", haskell_file, course_code],
            capture_output=True,
            text=True,
            timeout=10,
            cwd=haskell_dir
        )
        
        if result.returncode == 0:
            output = result.stdout.strip()
            # Parse new format: "TOP|StudentName|Grade|ALL|Name1|Grade1|Name2|Grade2|..."
            if output.startswith("TOP|"):
                parts = output.split("|")
                if len(parts) >= 6 and parts[0] == "TOP" and parts[3] == "ALL":
                    top_name = parts[1]
                    top_grade = int(parts[2])
                    # Parse all students (pairs of name|grade)
                    all_students = []
                    i = 4  # Start after "ALL"
                    while i + 1 < len(parts):  # Ensure we have both name and grade
                        name = parts[i].strip()
                        try:
                            grade = int(parts[i + 1].strip())
                            if name:  # Only add if name is not empty
                                all_students.append((name, grade))
                        except (ValueError, IndexError):
                            pass
                        i += 2
                    if all_students:
                        return {
                            "top_student": top_name,
                            "top_grade": top_grade,
                            "all_students": all_students
                        }
            # Fallback: try old format "Student Name | 85"
            elif " | " in output:
                parts = output.split(" | ")
                if len(parts) == 2:
                    student_name = parts[0].strip()
                    grade = int(parts[1].strip())
                    return {
                        "top_student": student_name,
                        "top_grade": grade,
                        "all_students": [(student_name, grade)]
                    }
        else:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            stdout_msg = result.stdout.strip() if result.stdout else "(no output)"
            print(f"Haskell error (returncode {result.returncode}): {error_msg}")
            print(f"Haskell stdout: {stdout_msg}")
            # If stdout contains "No students found", that's the actual message
            if "No students found" in stdout_msg:
                return None
        return None
    except FileNotFoundError:
        print("Error: 'runhaskell' command not found. Make sure Haskell is installed.")
        return None
    except subprocess.TimeoutExpired:
        print("Error: Haskell script timed out")
        return None
    except Exception as e:
        print(f"Error calling Haskell: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("\n  >>> Open in browser: http://127.0.0.1:5000 <<<\n")
    app.run(host="127.0.0.1", port=5000, debug=True)
