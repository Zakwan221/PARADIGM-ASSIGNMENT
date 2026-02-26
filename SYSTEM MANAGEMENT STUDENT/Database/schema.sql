-- Smart University Management System - MySQL Schema
-- Run this script to create the database and tables.

CREATE DATABASE IF NOT EXISTS smart_university;
USE smart_university;

-- Students
CREATE TABLE IF NOT EXISTS students (
    student_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Courses (with semester: sem1 through sem5)
CREATE TABLE IF NOT EXISTS courses (
    course_code VARCHAR(20) PRIMARY KEY,
    course_name VARCHAR(100) NOT NULL,
    semester ENUM('sem1', 'sem2', 'sem3', 'sem4', 'sem5') NOT NULL
);

-- Prerequisites: course_code requires prereq_code
CREATE TABLE IF NOT EXISTS prerequisites (
    course_code VARCHAR(20) NOT NULL,
    prereq_code VARCHAR(20) NOT NULL,
    PRIMARY KEY (course_code, prereq_code),
    FOREIGN KEY (course_code) REFERENCES courses(course_code),
    FOREIGN KEY (prereq_code) REFERENCES courses(course_code)
);

-- Enrollment: student completed a course (with grade information)
CREATE TABLE IF NOT EXISTS enrollment (
    student_id VARCHAR(20) NOT NULL,
    course_code VARCHAR(20) NOT NULL,
    grade DECIMAL(5,2) NULL,              -- Numeric score (0-100)
    letter_grade VARCHAR(5) NULL,         -- Letter grade (A+, A, A-, B+, B, B-, C+, C, C-, D+, D, F)
    grade_point DECIMAL(3,2) NULL,        -- Grade point / Pointer (4.00, 3.75, 3.50, etc.)
    PRIMARY KEY (student_id, course_code),
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (course_code) REFERENCES courses(course_code)
);

-- Required courses for graduation
CREATE TABLE IF NOT EXISTS required_courses (
    course_code VARCHAR(20) PRIMARY KEY,
    FOREIGN KEY (course_code) REFERENCES courses(course_code)
);

-- Users (for login: Lecturer and Student roles)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('lecturer', 'student') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample data
INSERT INTO students (student_id, name) VALUES
('s001', 'Alice Chen'),
('s002', 'Bob Smith'),
('s003', 'Carol Davis'),
('s004', 'David Lee'),
('s005', 'Eve Wilson');

-- Semesters 1–5: 3 courses each. Chain: sem1 → sem2 → sem3 → sem4 → sem5
INSERT INTO courses (course_code, course_name, semester) VALUES
('cs101', 'Intro to Programming', 'sem1'),
('cs102', 'Data Structures', 'sem1'),
('math101', 'Calculus I', 'sem1'),
('cs201', 'Advanced Programming', 'sem2'),
('cs202', 'Advanced Data Structures', 'sem2'),
('math201', 'Calculus II', 'sem2'),
('cs301', 'Software Engineering I', 'sem3'),
('cs302', 'Algorithms', 'sem3'),
('math301', 'Linear Algebra', 'sem3'),
('cs401', 'Software Engineering II', 'sem4'),
('cs402', 'Database Systems', 'sem4'),
('math401', 'Statistics', 'sem4'),
('cs501', 'Project I', 'sem5'),
('cs502', 'AI Fundamentals', 'sem5'),
('math501', 'Numerical Methods', 'sem5');

-- Prerequisites: sem1→sem2, sem2→sem3, sem3→sem4, sem4→sem5 (paired)
INSERT INTO prerequisites (course_code, prereq_code) VALUES
('cs201', 'cs101'), ('cs202', 'cs102'), ('math201', 'math101'),
('cs301', 'cs201'), ('cs302', 'cs202'), ('math301', 'math201'),
('cs401', 'cs301'), ('cs402', 'cs302'), ('math401', 'math301'),
('cs501', 'cs401'), ('cs502', 'cs402'), ('math501', 'math401');

INSERT INTO enrollment (student_id, course_code, grade) VALUES
('s001', 'cs101', 92), ('s001', 'cs102', 88), ('s001', 'math101', 85), ('s001', 'cs201', 90), ('s001', 'cs202', 87), ('s001', 'math201', 89),
('s002', 'cs101', 78), ('s002', 'math101', 75), ('s002', 'cs102', 80),
('s003', 'cs101', 88), ('s003', 'cs102', 87), ('s003', 'math101', 91), ('s003', 'cs201', 89), ('s003', 'cs202', 86), ('s003', 'math201', 88),
('s004', 'cs101', 65), ('s004', 'math101', 68),
('s005', 'cs101', 95), ('s005', 'cs102', 93), ('s005', 'math101', 90), ('s005', 'cs201', 97), ('s005', 'cs202', 94), ('s005', 'math201', 92);

INSERT INTO required_courses (course_code) VALUES
('cs101'), ('cs102'), ('math101'), ('cs201'), ('cs202'), ('math201'),
('cs301'), ('cs302'), ('math301'), ('cs401'), ('cs402'), ('math401'),
('cs501'), ('cs502'), ('math501');
