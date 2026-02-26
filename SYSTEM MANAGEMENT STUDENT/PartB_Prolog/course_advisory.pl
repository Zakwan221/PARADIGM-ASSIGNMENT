%% Smart University Management System - Part B
%% Logic Programming (Prolog): Course Advisory System with Semesters
%% Facts are loaded from course_advisory_data.pl (exported from database).
%% Run export_db_for_haskell_prolog.py first to refresh data from MySQL.
%%
%% Semester System:
%% - Semester 1: 3 courses (no prerequisites)
%% - Semester 2: 3 courses (require sem1/sem2 prerequisites)
%% - Students in sem1 see courses they can enroll in
%% - Students in sem2 see graduation status

:- ensure_loaded(course_advisory_data).

%% ---------------------------------------------------------------------------
%% RULES: completed(StudentID, CourseCode) - student has completed this course
%% ---------------------------------------------------------------------------
completed(StudentID, CourseCode) :-
    enrolled(StudentID, CourseCode).

%% ---------------------------------------------------------------------------
%% Helper: Get all courses in a semester
%% ---------------------------------------------------------------------------
courses_in_semester(Semester, CourseCode) :-
    course_semester(CourseCode, Semester).

%% ---------------------------------------------------------------------------
%% Helper: Student has completed all courses in a semester
%% ---------------------------------------------------------------------------
completed_all_in_semester(StudentID, Semester) :-
    forall(courses_in_semester(Semester, Course), completed(StudentID, Course)).

%% ---------------------------------------------------------------------------
%% RULES: student_current_semester(StudentID, Semester)
%% Determines which semester the student is currently in (sem1..sem5).
%% ---------------------------------------------------------------------------
student_current_semester(StudentID, sem1) :-
    \+ completed_all_in_semester(StudentID, sem1).

student_current_semester(StudentID, sem2) :-
    completed_all_in_semester(StudentID, sem1),
    \+ completed_all_in_semester(StudentID, sem2).

student_current_semester(StudentID, sem3) :-
    completed_all_in_semester(StudentID, sem1),
    completed_all_in_semester(StudentID, sem2),
    \+ completed_all_in_semester(StudentID, sem3).

student_current_semester(StudentID, sem4) :-
    completed_all_in_semester(StudentID, sem1),
    completed_all_in_semester(StudentID, sem2),
    completed_all_in_semester(StudentID, sem3),
    \+ completed_all_in_semester(StudentID, sem4).

student_current_semester(StudentID, sem5) :-
    completed_all_in_semester(StudentID, sem1),
    completed_all_in_semester(StudentID, sem2),
    completed_all_in_semester(StudentID, sem3),
    completed_all_in_semester(StudentID, sem4).

%% ---------------------------------------------------------------------------
%% All prerequisites completed (helper): true if course has no prereqs or
%% student completed every prerequisite.
%% ---------------------------------------------------------------------------
all_prereqs_completed(StudentID, CourseCode) :-
    forall(prerequisite(CourseCode, Prereq), completed(StudentID, Prereq)).

%% ---------------------------------------------------------------------------
%% RULES: eligible_to_enroll(StudentID, CourseCode)
%% Student is eligible if they have completed ALL prerequisites and are not
%% already enrolled in the course.
%% ---------------------------------------------------------------------------
eligible_to_enroll(StudentID, CourseCode) :-
    all_prereqs_completed(StudentID, CourseCode),
    \+ enrolled(StudentID, CourseCode).

%% ---------------------------------------------------------------------------
%% RULES: recommend_courses(StudentID, CourseCode)
%% Recommends courses the student can take (eligible, not yet enrolled).
%% ---------------------------------------------------------------------------
recommend_courses(StudentID, CourseCode) :-
    all_prereqs_completed(StudentID, CourseCode),
    \+ enrolled(StudentID, CourseCode).

%% ---------------------------------------------------------------------------
%% RULES: recommend_courses_for_semester(StudentID, Semester, CourseCode)
%% Recommends courses in a specific semester that the student can enroll in.
%% ---------------------------------------------------------------------------
recommend_courses_for_semester(StudentID, Semester, CourseCode) :-
    course_semester(CourseCode, Semester),
    eligible_to_enroll(StudentID, CourseCode).

%% ---------------------------------------------------------------------------
%% RULES: courses_can_enroll_current_semester(StudentID, CourseCode)
%% Shows courses the student can enroll in for their CURRENT semester.
%% For sem1 students: shows sem1 courses they can enroll in.
%% For sem2 students: shows sem2 courses they can enroll in.
%% ---------------------------------------------------------------------------
courses_can_enroll_current_semester(StudentID, CourseCode) :-
    student_current_semester(StudentID, Semester),
    recommend_courses_for_semester(StudentID, Semester, CourseCode).

%% ---------------------------------------------------------------------------
%% RULES: eligible_for_graduation(StudentID)
%% Student has completed all required courses.
%% ---------------------------------------------------------------------------
eligible_for_graduation(StudentID) :-
    forall(required_course(C), completed(StudentID, C)).

%% ---------------------------------------------------------------------------
%% RULES: student_progress(StudentID, Semester, Completed, Total)
%% Shows progress: how many courses completed vs total in semester.
%% ---------------------------------------------------------------------------
student_progress(StudentID, Semester, Completed, Total) :-
    findall(Course, courses_in_semester(Semester, Course), AllCourses),
    length(AllCourses, Total),
    findall(Course, (courses_in_semester(Semester, Course), completed(StudentID, Course)), CompletedCourses),
    length(CompletedCourses, Completed).

%% ---------------------------------------------------------------------------
%% RULES: passed(StudentID, CourseCode)
%% Student passed a course (grade >= 50).
%% Facts are exported from database (grade >= 50).
%% ---------------------------------------------------------------------------
%% Facts are loaded from course_advisory_data.pl (exported from database)

%% ---------------------------------------------------------------------------
%% RULES: failed(StudentID, CourseCode)
%% Student failed a course (grade < 50).
%% Facts are exported from database (grade < 50).
%% ---------------------------------------------------------------------------
%% Facts are loaded from course_advisory_data.pl (exported from database)

%% ---------------------------------------------------------------------------
%% RULES: must_retake(StudentID, CourseCode)
%% Student must retake a failed course before proceeding.
%% ---------------------------------------------------------------------------
must_retake(StudentID, CourseCode) :-
    failed(StudentID, CourseCode).

%% ---------------------------------------------------------------------------
%% RULES: can_proceed_to_sem2(StudentID)
%% Student can proceed to semester 2 only if all sem1 courses are passed.
%% ---------------------------------------------------------------------------
can_proceed_to_sem2(StudentID) :-
    forall(courses_in_semester(sem1, Course), passed(StudentID, Course)).

%% ---------------------------------------------------------------------------
%% RULES: cannot_proceed_to_sem2(StudentID, FailedCourses)
%% ---------------------------------------------------------------------------
cannot_proceed_to_sem2(StudentID, FailedCourses) :-
    findall(Course, (courses_in_semester(sem1, Course), failed(StudentID, Course)), FailedCourses),
    length(FailedCourses, Count),
    Count > 0.

%% ---------------------------------------------------------------------------
%% RULES: can_proceed_to_sem3(StudentID), cannot_proceed_to_sem3(StudentID, FailedCourses)
%% ---------------------------------------------------------------------------
can_proceed_to_sem3(StudentID) :-
    forall(courses_in_semester(sem2, Course), passed(StudentID, Course)).
cannot_proceed_to_sem3(StudentID, FailedCourses) :-
    findall(Course, (courses_in_semester(sem2, Course), failed(StudentID, Course)), FailedCourses),
    length(FailedCourses, Count),
    Count > 0.

%% ---------------------------------------------------------------------------
%% RULES: can_proceed_to_sem4(StudentID), cannot_proceed_to_sem4(StudentID, FailedCourses)
%% ---------------------------------------------------------------------------
can_proceed_to_sem4(StudentID) :-
    forall(courses_in_semester(sem3, Course), passed(StudentID, Course)).
cannot_proceed_to_sem4(StudentID, FailedCourses) :-
    findall(Course, (courses_in_semester(sem3, Course), failed(StudentID, Course)), FailedCourses),
    length(FailedCourses, Count),
    Count > 0.

%% ---------------------------------------------------------------------------
%% RULES: can_proceed_to_sem5(StudentID), cannot_proceed_to_sem5(StudentID, FailedCourses)
%% ---------------------------------------------------------------------------
can_proceed_to_sem5(StudentID) :-
    forall(courses_in_semester(sem4, Course), passed(StudentID, Course)).
cannot_proceed_to_sem5(StudentID, FailedCourses) :-
    findall(Course, (courses_in_semester(sem4, Course), failed(StudentID, Course)), FailedCourses),
    length(FailedCourses, Count),
    Count > 0.

%% ---------------------------------------------------------------------------
%% RULES: can_graduate(StudentID)
%% Student can graduate only if all required courses are passed (not just enrolled).
%% ---------------------------------------------------------------------------
can_graduate(StudentID) :-
    forall(required_course(Course), passed(StudentID, Course)).

%% ---------------------------------------------------------------------------
%% RULES: cannot_graduate(StudentID, FailedCourses)
%% Student cannot graduate because of failed required courses.
%% Returns list of failed required courses.
%% ---------------------------------------------------------------------------
cannot_graduate(StudentID, FailedCourses) :-
    findall(Course, (required_course(Course), failed(StudentID, Course)), FailedCourses),
    length(FailedCourses, Count),
    Count > 0.

%% ---------------------------------------------------------------------------
%% Demo / Queries (run in REPL after loading)
%% ---------------------------------------------------------------------------
%% Basic queries:
%% ?- student(Name, ID).
%% ?- eligible_to_enroll('AM2512022031', 'cs102').
%% ?- recommend_courses('AM2512022031', Course).
%% ?- eligible_for_graduation('AM2512022031').
%%
%% Semester-based queries:
%% ?- student_current_semester('AM2512022031', Semester).
%% ?- courses_can_enroll_current_semester('AM2512022031', Course).
%% ?- recommend_courses_for_semester('AM2512022031', sem1, Course).
%% ?- recommend_courses_for_semester('AM2512022031', sem2, Course).
%% ?- student_progress('AM2512022031', sem1, Completed, Total).
%% ?- student_progress('AM2512022031', sem2, Completed, Total).
%%
%% For sem1 students: see what courses they can enroll in
%% ?- student_current_semester(StudentID, sem1), courses_can_enroll_current_semester(StudentID, Course).
%%
%% For sem2 students: check graduation
%% ?- student_current_semester(StudentID, sem2), eligible_for_graduation(StudentID).
%%
%% Retake requirements (new):
%% ?- cannot_proceed_to_sem2('AM2512022031', FailedCourses).
%% ?- cannot_graduate('AM2512022031', FailedCourses).
%% ?- can_proceed_to_sem2('AM2512022031').
%% ?- can_graduate('AM2512022031').
