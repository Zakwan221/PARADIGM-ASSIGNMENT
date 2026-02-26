-- Migration: Add letter_grade and grade_point columns to enrollment table
-- This stores the calculated grade information (from Haskell) in the database

USE smart_university;

-- Add columns to store letter grade and grade point (pointer)
ALTER TABLE enrollment 
ADD COLUMN letter_grade VARCHAR(5) NULL AFTER grade,
ADD COLUMN grade_point DECIMAL(3,2) NULL AFTER letter_grade;

-- Update existing records: Calculate letter_grade and grade_point from existing grade values
-- This uses the same logic as Haskell grading system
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
WHERE grade IS NOT NULL;
