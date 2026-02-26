%% Test queries for Prolog logic - copy and paste into SWI-Prolog
%% Load: swipl course_advisory.pl
%% Then run these queries one by one

%% ============================================
%% TEST 1: Basic Facts (Data Loading)
%% ============================================

%% Check students
student(Name, ID).

%% Check courses and semesters
course_semester(Course, Semester).

%% Check prerequisites
prerequisite(Course, Prereq).

%% Check enrollments
enrolled(StudentID, Course).

%% ============================================
%% TEST 2: Requirement 1 - Eligible to Enroll
%% ============================================

%% Check if student can enroll in cs102 (requires cs101)
eligible_to_enroll('AM2512022031', 'cs102').

%% Find all courses student can enroll in
eligible_to_enroll('AM2512022031', Course).

%% ============================================
%% TEST 3: Requirement 2 - Recommend Courses
%% ============================================

%% Get recommended courses
recommend_courses('AM2512022031', Course).

%% Recommend courses for sem1
recommend_courses_for_semester('AM2512022031', sem1, Course).

%% Recommend courses for sem2
recommend_courses_for_semester('AM2512022031', sem2, Course).

%% ============================================
%% TEST 4: Requirement 3 - Graduation Eligibility
%% ============================================

%% Check if student can graduate
eligible_for_graduation('AM2512022031').

%% Find all students eligible for graduation
student(_, ID), eligible_for_graduation(ID).

%% ============================================
%% TEST 5: Semester System
%% ============================================

%% Determine student's current semester
student_current_semester('AM2512022031', Semester).

%% Courses student can enroll in (current semester)
courses_can_enroll_current_semester('AM2512022031', Course).

%% Check progress in sem1
student_progress('AM2512022031', sem1, Completed, Total).

%% Check progress in sem2
student_progress('AM2512022031', sem2, Completed, Total).

%% ============================================
%% TEST 6: Prerequisites Logic
%% ============================================

%% Verify cs102 requires cs101
prerequisite('cs102', 'cs101').

%% Verify math101 requires cs101
prerequisite('math101', 'cs101').

%% Verify cs201 requires cs102 AND math101
prerequisite('cs201', 'cs102').
prerequisite('cs201', 'math101').

%% Check if student completed cs101 (prerequisite for cs102)
completed('AM2512022031', 'cs101').

%% Check if all prerequisites for cs102 are completed
all_prereqs_completed('AM2512022031', 'cs102').

%% ============================================
%% EXPECTED RESULTS SUMMARY
%% ============================================
%%
%% For student 'AM2512022031' who completed cs101:
%% - eligible_to_enroll('AM2512022031', 'cs102') should return true
%% - eligible_to_enroll('AM2512022031', 'math101') should return true
%% - eligible_to_enroll('AM2512022031', 'cs201') should return false (needs cs102 + math101)
%% - student_current_semester('AM2512022031', Semester) should return sem1
%% - courses_can_enroll_current_semester('AM2512022031', Course) should return cs102, math101
%% - eligible_for_graduation('AM2512022031') should return false (needs all 6 courses)
%%
