"""
Smart University Management System - Part C
Multi-Paradigm Programming (Python): Integrated University Module
Uses OOP (Student class), functional-style operations, and pandas for analysis.
"""

from functools import reduce


class Student:
    """Student with name, id, courses and grades. Supports performance prediction."""

    def __init__(self, name: str, student_id: str, courses: list[str], grades: list[float]):
        if len(courses) != len(grades):
            raise ValueError("courses and grades must have the same length")
        self.name = name
        self.id = student_id
        self.courses = courses
        self.grades = grades

    def average_grade(self) -> float:
        """Return the student's average grade."""
        if not self.grades:
            return 0.0
        return sum(self.grades) / len(self.grades)

    def predict_performance(self) -> str:
        """
        Predict performance category based on the student's average grade.
        """
        avg = self.average_grade()
        if avg >= 90:
            return "Outstanding"
        if avg >= 80:
            return "Excellent"
        if avg >= 70:
            return "Good"
        if avg >= 60:
            return "Satisfactory"
        return "Needs improvement"

    def __repr__(self):
        return f"Student({self.name!r}, {self.id!r}, avg={self.average_grade():.1f})"


# --- Functional-style processing (lambda, map, filter, reduce) ---

def students_with_distinction(students: list[Student], threshold: float = 80.0) -> list[Student]:
    """Filter students whose average is above threshold."""
    return list(filter(lambda s: s.average_grade() > threshold, students))

def top_student(students: list[Student]) -> Student | None:
    """Reduce to the student with highest average grade."""
    if not students:
        return None
    return reduce(
        lambda a, b: a if a.average_grade() >= b.average_grade() else b,
        students
    )

def all_averages(students: list[Student]) -> list[tuple[str, float]]:
    """Map each student to (name, average_grade)."""
    return list(map(lambda s: (s.name, s.average_grade()), students))

def class_average(students: list[Student]) -> float:
    """Reduce to single class average (average of all student averages)."""
    if not students:
        return 0.0
    totals = list(map(lambda s: s.average_grade(), students))
    return reduce(lambda a, b: a + b, totals) / len(totals)


# --- Sample data and pandas analysis ---

def main():
    students_list = [
        Student("Alice Chen", "s001", ["Math", "Physics", "CS", "English"], [92, 88, 95, 85]),
        Student("Bob Smith", "s002", ["Math", "Physics", "CS", "English"], [78, 82, 80, 75]),
        Student("Carol Davis", "s003", ["Math", "Physics", "CS", "English"], [88, 90, 87, 91]),
        Student("David Lee", "s004", ["Math", "Physics", "CS", "English"], [65, 70, 72, 68]),
        Student("Eve Wilson", "s005", ["Math", "Physics", "CS", "English"], [95, 93, 97, 90]),
    ]

    print("=== Smart University - Integrated Module (Python) ===\n")

    print("1. Each student's average grade (map):")
    for name, avg in all_averages(students_list):
        print(f"   {name}: {avg:.1f}%")

    print("\n2. Students with distinction (filter, avg > 80):")
    for s in students_with_distinction(students_list):
        print(f"   {s.name}: {s.average_grade():.1f}%")

    print("\n3. Top-performing student (reduce):")
    top = top_student(students_list)
    if top:
        print(f"   {top.name} with average {top.average_grade():.1f}%")

    print("\n4. Class average (reduce):")
    print(f"   {class_average(students_list):.1f}%")

    print("\n5. Performance prediction (per student):")
    for s in students_list:
        print(f"   {s.name}: {s.predict_performance()}")

    # --- Pandas for data analysis ---
    try:
        import pandas as pd

        rows = []
        for s in students_list:
            for c, g in zip(s.courses, s.grades):
                rows.append({"student_id": s.id, "name": s.name, "course": c, "grade": g})
        df = pd.DataFrame(rows)

        print("\n6. Pandas analysis:")
        print("   DataFrame (first 6 rows):")
        print(df.head(6).to_string(index=False))
        print("\n   Course-wise mean grades:")
        print(df.groupby("course")["grade"].agg(["mean", "count"]).round(1).to_string())
        print("\n   Student-wise mean (pandas):")
        student_means = df.groupby("name")["grade"].mean()
        for name, mean in student_means.items():
            print(f"   {name}: {mean:.1f}%")
    except ImportError:
        print("\n6. Pandas not installed; skipping DataFrame analysis.")
        print("   Install with: pip install pandas")

    print("\n=== End of module ===")


if __name__ == "__main__":
    main()
