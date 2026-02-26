%% Auto-generated from database (smart_university). Do not edit.
%% Tables: students, enrollment, prerequisites, required_courses

student('Amsyar', 'AM2512021994').
student('Zakwan', 'AM2512022031').
student('Adam', 'AM2512022032').
student('Kamal', 'AM251202270').
student('Ibad', 'AM251202281').

%% Enrollment: enrolled(StudentID, CourseCode)
enrolled('AM2512021994', 'cs101').
enrolled('AM2512021994', 'cs102').
enrolled('AM2512021994', 'math101').
enrolled('AM2512022031', 'cs101').
enrolled('AM2512022031', 'cs102').
enrolled('AM2512022031', 'cs201').
enrolled('AM2512022031', 'cs202').
enrolled('AM2512022031', 'cs301').
enrolled('AM2512022031', 'cs302').
enrolled('AM2512022031', 'cs401').
enrolled('AM2512022031', 'cs402').
enrolled('AM2512022031', 'cs501').
enrolled('AM2512022031', 'cs502').
enrolled('AM2512022031', 'math101').
enrolled('AM2512022031', 'math201').
enrolled('AM2512022031', 'math301').
enrolled('AM2512022031', 'math401').
enrolled('AM2512022031', 'math501').
enrolled('AM2512022032', 'cs101').
enrolled('AM2512022032', 'cs102').
enrolled('AM2512022032', 'cs201').
enrolled('AM2512022032', 'cs202').
enrolled('AM2512022032', 'math101').
enrolled('AM2512022032', 'math201').
enrolled('AM251202281', 'cs101').
enrolled('AM251202281', 'cs102').
enrolled('AM251202281', 'cs201').
enrolled('AM251202281', 'cs202').
enrolled('AM251202281', 'cs301').
enrolled('AM251202281', 'cs302').
enrolled('AM251202281', 'cs401').
enrolled('AM251202281', 'cs402').
enrolled('AM251202281', 'math101').
enrolled('AM251202281', 'math201').
enrolled('AM251202281', 'math301').
enrolled('AM251202281', 'math401').

%% Passed courses: passed(StudentID, CourseCode) - grade >= 50
passed('AM2512021994', 'cs101').
passed('AM2512021994', 'cs102').
passed('AM2512021994', 'math101').
passed('AM2512022031', 'cs101').
passed('AM2512022031', 'cs102').
passed('AM2512022031', 'cs201').
passed('AM2512022031', 'cs202').
passed('AM2512022031', 'cs301').
passed('AM2512022031', 'cs302').
passed('AM2512022031', 'cs401').
passed('AM2512022031', 'cs402').
passed('AM2512022031', 'cs501').
passed('AM2512022031', 'cs502').
passed('AM2512022031', 'math101').
passed('AM2512022031', 'math201').
passed('AM2512022031', 'math301').
passed('AM2512022031', 'math401').
passed('AM2512022031', 'math501').
passed('AM2512022032', 'cs101').
passed('AM2512022032', 'cs102').
passed('AM2512022032', 'cs201').
passed('AM2512022032', 'cs202').
passed('AM2512022032', 'math101').
passed('AM2512022032', 'math201').
passed('AM251202281', 'cs101').
passed('AM251202281', 'cs102').
passed('AM251202281', 'cs201').
passed('AM251202281', 'cs202').
passed('AM251202281', 'cs301').
passed('AM251202281', 'cs302').
passed('AM251202281', 'cs401').
passed('AM251202281', 'cs402').
passed('AM251202281', 'math101').
passed('AM251202281', 'math201').
passed('AM251202281', 'math301').
passed('AM251202281', 'math401').

%% Failed courses: failed(StudentID, CourseCode) - grade < 50

prerequisite('cs201', 'cs101').
prerequisite('cs202', 'cs102').
prerequisite('cs301', 'cs201').
prerequisite('cs302', 'cs202').
prerequisite('cs401', 'cs301').
prerequisite('cs402', 'cs302').
prerequisite('cs501', 'cs401').
prerequisite('cs502', 'cs402').
prerequisite('math201', 'math101').
prerequisite('math301', 'math201').
prerequisite('math401', 'math301').
prerequisite('math501', 'math401').

required_course('cs101').
required_course('cs102').
required_course('cs201').
required_course('cs202').
required_course('cs301').
required_course('cs302').
required_course('cs401').
required_course('cs402').
required_course('cs501').
required_course('cs502').
required_course('math101').
required_course('math201').
required_course('math301').
required_course('math401').
required_course('math501').

%% Course semester: course_semester(CourseCode, Semester)
course_semester('cs101', 'sem1').
course_semester('cs102', 'sem1').
course_semester('math101', 'sem1').
course_semester('cs201', 'sem2').
course_semester('cs202', 'sem2').
course_semester('math201', 'sem2').
course_semester('cs301', 'sem3').
course_semester('cs302', 'sem3').
course_semester('math301', 'sem3').
course_semester('cs401', 'sem4').
course_semester('cs402', 'sem4').
course_semester('math401', 'sem4').
course_semester('cs501', 'sem5').
course_semester('cs502', 'sem5').
course_semester('math501', 'sem5').