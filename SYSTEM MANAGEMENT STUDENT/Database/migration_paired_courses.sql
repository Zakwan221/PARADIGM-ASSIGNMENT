-- Migration: Update to PAIRED COURSES system
-- Run this to update your existing database to the new paired structure.
-- Pairing: cs101→cs201, cs102→cs202, math101→math201

USE smart_university;

-- Update course names (change cs301 to math201)
UPDATE courses SET course_code = 'math201', course_name = 'Calculus II' WHERE course_code = 'cs301';

-- Or if cs301 doesn't exist, add math201
INSERT IGNORE INTO courses (course_code, course_name, semester) VALUES ('math201', 'Calculus II', 'sem2');

-- Clear old prerequisites
DELETE FROM prerequisites;

-- Add new PAIRED prerequisites
INSERT INTO prerequisites (course_code, prereq_code) VALUES
('cs201', 'cs101'),      -- cs201 requires cs101 (paired)
('cs202', 'cs102'),      -- cs202 requires cs102 (paired)
('math201', 'math101');  -- math201 requires math101 (paired)

-- Update required_courses (replace cs301 with math201)
DELETE FROM required_courses WHERE course_code = 'cs301';
INSERT IGNORE INTO required_courses (course_code) VALUES ('math201');

-- Update semester assignments
UPDATE courses SET semester = 'sem1' WHERE course_code IN ('cs101', 'cs102', 'math101');
UPDATE courses SET semester = 'sem2' WHERE course_code IN ('cs201', 'cs202', 'math201');
