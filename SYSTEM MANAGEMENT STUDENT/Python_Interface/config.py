"""
Database config - connect to your MySQL (smart_university).
Set these to match your MySQL server.
"""
import os

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_NAME = os.environ.get("DB_NAME", "smart_university")
DB_USER = os.environ.get("DB_USER", "root")
# MySQL password for root (empty = no password; set if your root has a password)
DB_PASS = ""  # No password - change to "yourpassword" if MySQL root has a password

# Table names (must match MySQL schema exactly)
TABLE_STUDENTS = "students"
TABLE_COURSES = "courses"
TABLE_ENROLLMENT = "enrollment"
TABLE_PREREQUISITES = "prerequisites"
TABLE_REQUIRED_COURSES = "required_courses"
TABLE_USERS = "users"

SECRET_KEY = os.environ.get("SECRET_KEY", "smart-university-secret-change-in-production")
