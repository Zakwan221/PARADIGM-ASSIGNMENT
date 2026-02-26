-- Migration: Add semester column to courses table
-- Run this if you already have the database and want to add semester support.

USE smart_university;

-- Add semester column
ALTER TABLE courses ADD COLUMN semester ENUM('sem1', 'sem2') NOT NULL DEFAULT 'sem1' AFTER course_name;

-- Update existing courses: first 3 = sem1, last 3 = sem2
UPDATE courses SET semester = 'sem1' WHERE course_code IN ('cs101', 'cs102', 'math101');
UPDATE courses SET semester = 'sem2' WHERE course_code IN ('cs201', 'cs202', 'cs301');

-- Update prerequisites: EVERY sem1 course (except cs101) has prerequisites
-- cs101: no prerequisite (foundation/entry course)
-- cs102 requires cs101
-- math101 requires cs101
-- Ensure prerequisites exist:
INSERT IGNORE INTO prerequisites (course_code, prereq_code) VALUES
('cs102', 'cs101'),      -- sem1: cs102 requires cs101
('math101', 'cs101');    -- sem1: math101 requires cs101
