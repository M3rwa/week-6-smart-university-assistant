"""Test everything that does not need the API: document search,
student data and the tools. Run with:  python check_offline.py"""

import json

from grades import load_students
from rag import Retriever, load_sections
from tools import run_tool

QUESTIONS = [
    "When is the AI Fundamentals final exam?",
    "How many credit hours can I register?",
    "What happens if I miss more than 25% of the classes?",
    "How can I appeal my final exam grade?",
    "What is the pass mark?",
    "What are the prerequisites for AI Fundamentals?",
    "What is the weather in Cairo today?",
]

print("=== Document search ===")
retriever = Retriever(load_sections("docs"))
print(f"{len(retriever.sections)} sections loaded\n")
for question in QUESTIONS:
    print("Q:", question)
    results = retriever.search(question, k=3)
    if not results:
        print("   (no matching section)")
    for score, section in results:
        print(f"   {score:5.2f}  {section.source} › {section.title}")
    print()

print("=== Student data ===")
students, warnings = load_students("data/students.csv")
print(f"{len(students)} valid students")
for warning in warnings:
    print("  Warning:", warning)
print()
for s in students:
    avg = f"{s.average:.2f}" if s.average is not None else "  -  "
    print(f"  {s.student_id}  {s.name:<15} {avg:>6}  {s.grade}  {'pass' if s.passed else 'FAIL'}")

print("\n=== Tools ===")
for name, args in [
    ("get_student_result", {"student": "S004"}),
    ("get_student_result", {"student": "laila"}),
    ("get_student_result", {"student": "Tamer Fouad"}),
    ("get_class_statistics", {}),
]:
    print(f"{name}({args})")
    print(json.dumps(run_tool(name, args, students), indent=2))
    print()
