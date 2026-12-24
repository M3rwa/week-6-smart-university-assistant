"""Tools (functions) the AI model can ask to run, and their descriptions
in the JSON format the Chat Completion API expects."""

from grades import PASS_MARK, class_statistics, find_students

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_student_result",
            "description": (
                "Get one student's marks, average, letter grade and whether they passed. "
                "Use it for any question about a specific student's marks or results."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "student": {
                        "type": "string",
                        "description": "The student's ID (for example S004) or name.",
                    }
                },
                "required": ["student"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_class_statistics",
            "description": (
                "Get statistics for the whole class: class average, number passed, "
                "failed students, grade counts, highest and lowest student, and the "
                "average of each subject. Use it for questions about the class as a whole."
            ),
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def get_student_result(students, student):
    matches = find_students(students, student)
    if not matches:
        return {"error": f"No student found for '{student}'."}
    if len(matches) > 1:
        return {
            "error": "More than one student matches. Ask which one.",
            "matches": [f"{s.student_id} {s.name}" for s in matches],
        }
    result = matches[0].to_dict()
    result["pass_mark"] = PASS_MARK
    return result


def run_tool(name, arguments, students):
    """Run the tool the model asked for and return a dict (sent back to the model as JSON)."""
    if name == "get_student_result":
        return get_student_result(students, arguments.get("student", ""))
    if name == "get_class_statistics":
        return class_statistics(students)
    return {"error": f"Unknown tool: {name}"}
