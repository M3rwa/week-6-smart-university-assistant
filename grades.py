"""Student data analysis: read the marks CSV, check it, and calculate each
student's average, letter grade and pass/fail.

This includes the fixes for the problems found in the Week 4 review:
decimal marks, CSV files saved from Excel, students with no marks,
names with different capital letters, and an invalid row hiding a valid one."""

import csv
from collections import Counter
from dataclasses import dataclass

SUBJECTS = ["programming", "math", "ai_fundamentals"]
PASS_MARK = 50


def letter_grade(average):
    if average >= 90:
        return "A"
    if average >= 85:
        return "B"
    if average >= 75:
        return "C"
    if average >= PASS_MARK:
        return "D"
    return "F"


@dataclass
class Student:
    student_id: str
    name: str
    marks: dict  # subject -> float, or None when the mark is missing

    @property
    def available_marks(self):
        return [m for m in self.marks.values() if m is not None]

    @property
    def average(self):
        marks = self.available_marks
        return sum(marks) / len(marks) if marks else None

    @property
    def grade(self):
        return letter_grade(self.average) if self.average is not None else "N/A"

    @property
    def passed(self):
        return self.average is not None and self.average >= PASS_MARK

    def to_dict(self):
        return {
            "student_id": self.student_id,
            "name": self.name,
            **self.marks,
            "average": round(self.average, 2) if self.average is not None else None,
            "grade": self.grade,
            "passed": self.passed,
        }


def parse_mark(text):
    """Return a float, or None for an empty cell. Raises ValueError for text like 'abc'."""
    text = (text or "").strip()
    return float(text) if text else None


def load_students(path):
    """Return (students, warnings). Invalid rows are skipped with a warning."""
    students, warnings, seen = [], [], set()
    # utf-8-sig also reads files saved by Excel, which start with a hidden BOM character
    with open(path, newline="", encoding="utf-8-sig") as file:
        for line, row in enumerate(csv.DictReader(file), start=2):
            name = (row.get("name") or "").strip()
            student_id = (row.get("student_id") or "").strip()
            label = f"Line {line} ({name or student_id or 'no name'})"
            key = student_id.upper() or name.lower()
            if not key:
                warnings.append(f"{label}: no student ID or name; skipped.")
                continue
            if key in seen:
                warnings.append(f"{label}: duplicate student; only the first valid row is used.")
                continue
            try:
                marks = {subject: parse_mark(row.get(subject)) for subject in SUBJECTS}
            except ValueError:
                warnings.append(f"{label}: a mark is not a number; skipped.")
                continue
            if any(m is not None and not 0 <= m <= 100 for m in marks.values()):
                warnings.append(f"{label}: a mark is outside 0-100; skipped.")
                continue
            missing = [s for s, m in marks.items() if m is None]
            if len(missing) == len(SUBJECTS):
                warnings.append(f"{label}: no marks at all; shown without an average.")
            elif missing:
                warnings.append(f"{label}: missing {', '.join(missing)}; averaged from the other marks.")
            seen.add(key)  # only valid rows count, so an invalid first row does not hide a valid one
            students.append(Student(student_id, name, marks))
    return students, warnings


def find_students(students, query):
    """Find by exact ID or name (any capital letters), else by part of the name."""
    query = query.strip().lower()
    exact = [s for s in students if query in (s.student_id.lower(), s.name.lower())]
    if exact:
        return exact
    return [s for s in students if query and query in s.name.lower()]


def class_statistics(students):
    graded = [s for s in students if s.average is not None]
    if not graded:
        return {"students": len(students), "message": "No student has marks."}
    best = max(graded, key=lambda s: s.average)
    worst = min(graded, key=lambda s: s.average)
    subject_averages = {}
    for subject in SUBJECTS:
        marks = [s.marks[subject] for s in students if s.marks[subject] is not None]
        subject_averages[subject] = round(sum(marks) / len(marks), 2) if marks else None
    return {
        "students": len(students),
        "class_average": round(sum(s.average for s in graded) / len(graded), 2),
        "passed": sum(s.passed for s in graded),
        "failed": [s.name for s in graded if not s.passed],
        "grade_counts": dict(sorted(Counter(s.grade for s in graded).items())),
        "highest": {"name": best.name, "average": round(best.average, 2)},
        "lowest": {"name": worst.name, "average": round(worst.average, 2)},
        "subject_averages": subject_averages,
    }
