-- Add all new values for Smart University (Semester 3, 4, 5 and related).
-- Safe to run multiple times: skips or updates existing rows.
-- Run: mysql -u root -p smart_university < Database/add_new_values.sql

USE smart_university;

-- 1) Allow sem3, sem4, sem5 in courses.semester (skip if already done)
ALTER TABLE courses MODIFY COLUMN semester ENUM('sem1', 'sem2', 'sem3', 'sem4', 'sem5') NOT NULL;

-- 2) Add Semester 3, 4, 5 courses (ignore if already exist)
INSERT IGNORE INTO courses (course_code, course_name, semester) VALUES
('cs301', 'Software Engineering I', 'sem3'),
('cs302', 'Algorithms', 'sem3'),
('math301', 'Linear Algebra', 'sem3'),
('cs401', 'Software Engineering II', 'sem4'),
('cs402', 'Database Systems', 'sem4'),
('math401', 'Statistics', 'sem4'),
('cs501', 'Project I', 'sem5'),
('cs502', 'AI Fundamentals', 'sem5'),
('math501', 'Numerical Methods', 'sem5');

-- 3) Add prerequisites: sem2 -> sem3, sem3 -> sem4, sem4 -> sem5
INSERT IGNORE INTO prerequisites (course_code, prereq_code) VALUES
('cs301', 'cs201'), ('cs302', 'cs202'), ('math301', 'math201'),
('cs401', 'cs301'), ('cs402', 'cs302'), ('math401', 'math301'),
('cs501', 'cs401'), ('cs502', 'cs402'), ('math501', 'math401');

-- 4) Add required_courses for graduation (all 15 courses)
INSERT IGNORE INTO required_courses (course_code) VALUES
('cs101'), ('cs102'), ('math101'),
('cs201'), ('cs202'), ('math201'),
('cs301'), ('cs302'), ('math301'),
('cs401'), ('cs402'), ('math401'),
('cs501'), ('cs502'), ('math501');

-- Done. You can verify with:
-- SELECT course_code, course_name, semester FROM courses ORDER BY semester, course_code;
-- SELECT * FROM required_courses ORDER BY course_code;
