"""
Run this script ONCE to create the users table and default Lecturer/Student accounts.
Uses the same database (smart_university) and table name (users) as schema.
"""
import config
from db import get_connection

USERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('lecturer', 'student') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""

def main():
    import bcrypt
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(USERS_TABLE_SQL)
        conn.commit()

        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) as n FROM {config.TABLE_USERS}")
            count = cur.fetchone()["n"]

        if count == 0:
            lecturer_hash = bcrypt.hashpw(b"lecturer123", bcrypt.gensalt()).decode("utf-8")
            student_hash = bcrypt.hashpw(b"student123", bcrypt.gensalt()).decode("utf-8")
            with conn.cursor() as cur:
                cur.execute(
                    f"INSERT INTO {config.TABLE_USERS} (username, password_hash, role) VALUES (%s, %s, 'lecturer')",
                    ("lecturer", lecturer_hash),
                )
                cur.execute(
                    f"INSERT INTO {config.TABLE_USERS} (username, password_hash, role) VALUES (%s, %s, 'student')",
                    ("student", student_hash),
                )
            conn.commit()
            print("Default accounts created.")
            print("  Lecturer: username = lecturer, password = lecturer123")
            print("  Student:  username = student,  password = student123")
        else:
            print("Users table already has accounts. Nothing to do.")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
