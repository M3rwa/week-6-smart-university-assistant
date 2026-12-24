"""The assistant: sends the question, the matching document sections and the
tool list to the model, runs any tools it asks for, and returns the answer."""

import json
from dataclasses import dataclass, field

from tools import TOOLS, run_tool
from usage import UsageTracker

MAX_TOOL_ROUNDS = 3
NOT_FOUND = "I couldn't find this in the university information."

SYSTEM_PROMPT = f"""You are the Smart University Assistant of Demo University, a fictional university.
You help students and the administration.

Rules:
- For questions about rules, registration, exams, courses or grading, answer ONLY from the university documents in the message, and end with the source, for example: (Source: exam_regulations.md - Grade Appeals).
- For questions about a student's marks, or about the class results, use the tools. Never guess marks.
- If the documents and the tools do not contain the answer, reply exactly: "{NOT_FOUND}"
- Keep answers short and clear. Answer in the same language as the question."""


@dataclass
class Reply:
    text: str
    tool_calls: list = field(default_factory=list)  # {"name", "arguments", "result"}
    usage: UsageTracker = field(default_factory=UsageTracker)


def build_context(results):
    if not results:
        return "(No matching section was found in the university documents.)"
    return "\n\n".join(f"[Source: {s.source} - {s.title}]\n{s.text}" for _, s in results)


def answer(client, model, question, results, students):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"University documents:\n{build_context(results)}\n\nQuestion: {question}",
        },
    ]
    reply = Reply(text="")

    for _ in range(MAX_TOOL_ROUNDS + 1):
        response = client.chat.completions.create(model=model, messages=messages, tools=TOOLS)
        reply.usage.add(response.usage.prompt_tokens, response.usage.completion_tokens)
        message = response.choices[0].message

        if not message.tool_calls:  # the model gave its final answer
            reply.text = message.content or NOT_FOUND
            return reply

        # The model asked for tools: run them and send the results back
        messages.append({
            "role": "assistant",
            "content": message.content or "",
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {"name": call.function.name, "arguments": call.function.arguments},
                }
                for call in message.tool_calls
            ],
        })
        for call in message.tool_calls:
            try:
                arguments = json.loads(call.function.arguments or "{}")
            except json.JSONDecodeError:
                arguments = {}
            result = run_tool(call.function.name, arguments, students)
            reply.tool_calls.append({"name": call.function.name, "arguments": arguments, "result": result})
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})

    reply.text = "Sorry, I could not finish this answer. Please ask in a simpler way."
    return reply
