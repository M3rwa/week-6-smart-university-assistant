# Smart University Assistant

A web app for a fictional university ("Demo University") that answers students' questions from the university documents, looks up student results with tools, analyses a CSV of student marks, and tracks the tokens and cost of every AI request.

**All students, marks and documents are fictional.** No real student data and no API key are in this repository.

## The idea

Students ask the administration the same questions again and again: exam dates, registration steps, grading rules and their results. This assistant answers those questions any time, from the university's own documents, and gives the administration a quick analysis of the marks.

## Features

| # | Requirement | How the app does it |
| --- | --- | --- |
| 1 | Student questions | Chat page: the student asks, `gpt-6-luna` answers |
| 2 | Document search | RAG: 5 university documents are split into 19 sections; BM25 search finds the 3 best sections for each question |
| 3 | Student data analysis | `data/students.csv` is read and checked; each student gets an average, a letter grade and pass/fail; the class gets statistics and charts |
| 4 | API usage tracking | Input and output tokens and cost for every answer, for the session, and in `usage_log.csv` across sessions |
| 5 | AI tools | The model can call `get_student_result` and `get_class_statistics` |

## Architecture

```mermaid
flowchart TD
    Q[Student question] --> R[rag.py<br/>BM25 search in docs/]
    R -->|top 3 sections| A[assistant.py<br/>prompt + sections + tool list]
    A --> M[gpt-6-luna]
    M -->|asks for a tool| T[tools.py<br/>get_student_result<br/>get_class_statistics]
    T --> G[grades.py<br/>reads data/students.csv]
    T -->|tool result| M
    M -->|final answer| U[usage.py<br/>tokens + cost + log]
    U --> S[app.py<br/>Streamlit page]
```

**One question, step by step:**
1. `rag.py` finds the 3 document sections that match the question best.
2. `assistant.py` sends the question, those sections and the list of tools to the model.
3. If the question is about a student's marks, the model asks for a tool, for example `get_student_result(student="Salma")`. The app runs it on the CSV data and sends the result back. The model then writes the answer.
4. `usage.py` adds up the tokens of every API call for that question and estimates the cost.
5. `app.py` shows the answer, the sections and tools used, and the cost.

## Files

| File | Purpose |
| --- | --- |
| `app.py` | Streamlit app with 3 pages: Ask the Assistant, Student Data, API Usage |
| `assistant.py` | System prompt and the tool-calling loop |
| `rag.py` | Loading documents, splitting them into sections, BM25 search |
| `grades.py` | Reading and checking the CSV, averages, grades, class statistics |
| `tools.py` | The tool functions and their JSON descriptions for the model |
| `usage.py` | Token counting, cost estimate and `usage_log.csv` |
| `check_offline.py` | Tests search, data and tools without calling the API |
| `docs/` | 5 fictional university documents |
| `data/students.csv` | 12 fictional students, with some problem rows on purpose |
| `TESTING.md` | Test questions, answers and limitations |

## Technologies

- **Python 3.11+**: `csv`, `json`, `dataclasses`, `pathlib`, file reading and writing
- **OpenAI Chat Completion API** with **tool calling**, model `gpt-6-luna`
- **Streamlit** for the web page
- **python-dotenv** to read the API key from `.env`

## How to run

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file (see `.env.example`) with your API key, then:

```
python check_offline.py
streamlit run app.py
```

`check_offline.py` costs nothing: it tests everything except the AI model.

## What was carried over from earlier weeks

- **Week 1:** API key in `.env`, virtual environment, GitHub
- **Week 3:** token counting and the cost formula: tokens / 1,000,000 × price
- **Week 4:** the grade bands, and fixes for the 5 problems I found when reviewing the AI-generated grades script:
  - Decimal marks (85.5) are read with `float()` instead of `int()`.
  - Files saved from Excel are read with `utf-8-sig`.
  - A student with no marks gets a warning instead of a division-by-zero crash.
  - Names are matched without caring about capital letters or extra spaces.
  - An invalid row no longer hides a valid row of the same student.
- **Week 5:** RAG with BM25 search, extended here with tool calling

## How AI coding tools were used

The code was built with the help of an AI coding assistant, then reviewed and tested: `check_offline.py` checks the document search, every rule for problem rows in the CSV, and both tools, and the tool-calling loop was tested with a fake API client before using the real one.

## Limitations

See `TESTING.md`. In short: keyword search can miss questions that use different words, Arabic-only questions do not match the English documents, there is no login so anyone can look up any student's marks, and each question is answered without memory of the previous one.
