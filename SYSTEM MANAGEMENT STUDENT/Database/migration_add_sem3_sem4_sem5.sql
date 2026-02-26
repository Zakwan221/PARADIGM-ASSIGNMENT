-- Migration: Add Semester 3, 4, 5 (3 subjects each). Each semester depends on previous.
-- Run after schema / migration_paired_courses.

USE smart_university;

-- Allow sem3, sem4, sem5 in courses.semester
ALTER TABLE courses MODIFY COLUMN semester ENUM('sem1', 'sem2', 'sem3', 'sem4', 'sem5') NOT NULL;

-- Semester 3: 3 courses (prereq from sem2)
INSERT INTO courses (course_code, course_name, semester) VALUES
('cs301', 'Software Engineering I', 'sem3'),
('cs302', 'Algorithms', 'sem3'),
('math301', 'Linear Algebra', 'sem3');

-- Semester 4: 3 courses (prereq from sem3)
INSERT INTO courses (course_code, course_name, semester) VALUES
('cs401', 'Software Engineering II', 'sem4'),
('cs402', 'Database Systems', 'sem4'),
('math401', 'Statistics', 'sem4');

-- Semester 5: 3 courses (prereq from sem4)
INSERT INTO courses (course_code, course_name, semester) VALUES
('cs501', 'Project I', 'sem5'),
('cs502', 'AI Fundamentals', 'sem5'),
('math501', 'Numerical Methods', 'sem5');

-- Prerequisites: sem2 -> sem3, sem3 -> sem4, sem4 -> sem5 (paired chain)
INSERT INTO prerequisites (course_code, prereq_code) VALUES
('cs301', 'cs201'), ('cs302', 'cs202'), ('math301', 'math201'),
('cs401', 'cs301'), ('cs402', 'cs302'), ('math401', 'math301'),
('cs501', 'cs401'), ('cs502', 'cs402'), ('math501', 'math401');

-- Required courses for graduation: all 15 courses
INSERT INTO required_courses (course_code) VALUES
('cs301'), ('cs302'), ('math301'),
('cs401'), ('cs402'), ('math401'),
('cs501'), ('cs502'), ('math501')
ON DUPLICATE KEY UPDATE course_code = course_code;
