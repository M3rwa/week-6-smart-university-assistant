"""Smart University Assistant: Streamlit web app.
Run with:  streamlit run app.py"""

import os

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

from assistant import answer
from grades import SUBJECTS, class_statistics, load_students
from rag import Retriever, load_sections
from usage import UsageTracker, estimate_cost, log_usage, read_log

load_dotenv()
MODEL = os.getenv("MODEL", "gpt-6-luna")
STUDENTS_FILE = "data/students.csv"

st.set_page_config(page_title="Smart University Assistant", page_icon="🎓", layout="wide")


@st.cache_resource
def get_retriever():
    return Retriever(load_sections("docs"))


@st.cache_resource
def get_client():
    return OpenAI(api_key=os.getenv("API_KEY"), base_url=os.getenv("BASE_URL") or None)


def money(value):
    return f"${value:.6f}" if value is not None else "n/a"


def show_details(details):
    with st.expander("Sources, tools and cost"):
        if details["sources"]:
            st.markdown("**Document sections used**")
            for s in details["sources"]:
                st.write(f"- {s['file']} › {s['title']} (score {s['score']:.2f})")
        if details["tools"]:
            st.markdown("**Tools called**")
            for call in details["tools"]:
                st.write(f"- `{call['name']}({call['arguments']})`")
                st.json(call["result"], expanded=False)
        st.write(
            f"API calls: {details['api_calls']} · Tokens: {details['input_tokens']} in, "
            f"{details['output_tokens']} out · Cost: {money(details['cost'])}"
        )


students, warnings = load_students(STUDENTS_FILE)
retriever = get_retriever()

if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.session_usage = UsageTracker()

with st.sidebar:
    st.title("🎓 Smart University")
    page = st.radio("Page", ["Ask the Assistant", "Student Data", "API Usage"])
    st.divider()
    usage = st.session_state.session_usage
    st.caption(f"Model: {MODEL}")
    st.metric("Cost this session", money(usage.cost(MODEL)))
    st.caption(f"{usage.api_calls} API calls · {usage.input_tokens} in · {usage.output_tokens} out")

# ---------------- Page 1: chat ----------------
if page == "Ask the Assistant":
    st.header("Ask the Assistant")
    st.caption(
        "Ask about registration, exams, courses and grading rules, or about a student's results. "
        "All data is fictional."
    )
    if not os.getenv("API_KEY"):
        st.error("API_KEY is missing. Add it to your .env file.")
        st.stop()

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("details"):
                show_details(message["details"])

    question = st.chat_input("For example: When is the AI Fundamentals final exam?")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        results = retriever.search(question, k=3)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    reply = answer(get_client(), MODEL, question, results, students)
                except OpenAIError as error:
                    st.error(f"API error: {error}")
                    st.stop()
            details = {
                "sources": [{"file": s.source, "title": s.title, "score": sc} for sc, s in results],
                "tools": reply.tool_calls,
                "api_calls": reply.usage.api_calls,
                "input_tokens": reply.usage.input_tokens,
                "output_tokens": reply.usage.output_tokens,
                "cost": reply.usage.cost(MODEL),
            }
            st.markdown(reply.text)
            show_details(details)

        session = st.session_state.session_usage
        session.api_calls += reply.usage.api_calls
        session.input_tokens += reply.usage.input_tokens
        session.output_tokens += reply.usage.output_tokens
        log_usage(question, reply.usage, MODEL)
        st.session_state.messages.append({"role": "assistant", "content": reply.text, "details": details})
        st.rerun()

# ---------------- Page 2: student data ----------------
elif page == "Student Data":
    st.header("Student Data Analysis")
    st.caption(f"From `{STUDENTS_FILE}` (fictional students). No AI is used on this page, so it costs nothing.")

    stats = class_statistics(students)
    if "class_average" in stats:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Students", stats["students"])
        col2.metric("Class average", stats["class_average"])
        col3.metric("Passed", f"{stats['passed']} / {stats['students']}")
        col4.metric("Top student", stats["highest"]["name"], f"{stats['highest']['average']}")

    st.subheader("Results")
    st.dataframe([s.to_dict() for s in students], use_container_width=True, hide_index=True)

    left, right = st.columns(2)
    with left:
        st.subheader("Grade counts")
        st.bar_chart(stats.get("grade_counts", {}))
    with right:
        st.subheader("Subject averages")
        st.bar_chart({s: v for s, v in stats.get("subject_averages", {}).items() if v is not None})

    if warnings:
        st.subheader("Data warnings")
        for warning in warnings:
            st.warning(warning)

# ---------------- Page 3: usage ----------------
else:
    st.header("API Usage")
    rows = read_log()
    if not rows:
        st.info("No questions asked yet. The log is saved in usage_log.csv.")
    else:
        input_tokens = sum(int(r["input_tokens"]) for r in rows)
        output_tokens = sum(int(r["output_tokens"]) for r in rows)
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Questions", len(rows))
        col2.metric("Input tokens", input_tokens)
        col3.metric("Output tokens", output_tokens)
        col4.metric("Estimated cost", money(estimate_cost(MODEL, input_tokens, output_tokens)))
        st.caption("All questions in usage_log.csv, including earlier sessions.")
        st.dataframe(rows, use_container_width=True, hide_index=True)
