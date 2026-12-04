import streamlit as st
import json
from pathlib import Path


# ==========================================
# DATA MANAGEMENT
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "knowledge.json"


def load_knowledge():

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_knowledge(questions):

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(questions, file, indent=4)


# ==========================================
# KNOWLEDGE NETWORK PAGE
# ==========================================

def show_knowledge_page(students):

    st.title("🧠 Student Knowledge Network")

    st.write(
        "Ask questions, share knowledge and learn "
        "from students across your campus."
    )

    questions = load_knowledge()

    student_map = {
        student["id"]: student
        for student in students
    }

    # --------------------------------------
    # SEARCH AND FILTER
    # --------------------------------------

    st.subheader("Explore Questions")

    col1, col2 = st.columns([2, 1])

    with col1:

        search = st.text_input(
            "Search questions",
            placeholder="Search Python, machine learning, DSA..."
        )

    with col2:

        topics = sorted(set(
            q.get("topic", "General")
            for q in questions
        ))

        selected_topic = st.selectbox(
            "Filter by topic",
            ["All Topics"] + topics
        )

    filtered_questions = questions

    if search.strip():

        filtered_questions = [
            q for q in filtered_questions
            if search.lower() in (
                q.get("question", "") + " " +
                q.get("topic", "") + " " +
                q.get("answer", "")
            ).lower()
        ]

    if selected_topic != "All Topics":

        filtered_questions = [
            q for q in filtered_questions
            if q.get("topic") == selected_topic
        ]

    st.caption(
        f"{len(filtered_questions)} questions found"
    )

    # --------------------------------------
    # DISPLAY QUESTIONS
    # --------------------------------------

    if not filtered_questions:

        st.info(
            "No questions found. Try another search "
            "or post a new question."
        )

    for question in reversed(filtered_questions):

        student = student_map.get(
            question.get("student_id"),
            {}
        )

        with st.container(border=True):

            st.markdown(
                f"### {question.get('question', 'Untitled question')}"
            )

            st.caption(
                f"📚 {question.get('topic', 'General')}  ·  "
                f"👤 {student.get('name', 'Campus Student')}"
            )

            if student:

                st.caption(student.get("branch", ""))

            st.markdown("**Answer**")

            answer = question.get("answer", "")

            if answer:

                st.write(answer)

            else:

                st.info("This question has not been answered yet.")

            # ----------------------------------
            # ADD ANSWER
            # ----------------------------------

            with st.expander("Write an answer"):

                answer_text = st.text_area(
                    "Your answer",
                    key=f"answer_{question['id']}",
                    placeholder="Share your knowledge..."
                )

                if st.button(
                    "Submit Answer",
                    key=f"submit_answer_{question['id']}"
                ):

                    if not answer_text.strip():

                        st.warning("Please enter an answer.")

                    else:

                        for item in questions:

                            if item["id"] == question["id"]:

                                if item.get("answer"):

                                    item["answer"] += (
                                        "\n\nAdditional answer: "
                                        + answer_text.strip()
                                    )

                                else:

                                    item["answer"] = answer_text.strip()

                        save_knowledge(questions)

                        st.success("Your answer has been saved!")

                        st.rerun()

    st.divider()

    # --------------------------------------
    # POST A QUESTION
    # --------------------------------------

    st.subheader("Ask the Campus")

    st.write(
        "Have a doubt or need help with a technical topic? "
        "Post your question for other students."
    )

    current_student = next(
        (s for s in students if s["id"] == "S001"),
        students[0]
    )

    with st.form("post_question_form"):

        new_question = st.text_area(
            "Your question",
            placeholder="What would you like to know?",
            height=100
        )

        new_topic = st.selectbox(
            "Choose a topic",
            [
                "Python",
                "Data Structures",
                "Machine Learning",
                "Artificial Intelligence",
                "Web Development",
                "Database",
                "Computer Vision",
                "Other"
            ]
        )

        submitted = st.form_submit_button(
            "Post Question",
            use_container_width=True
        )

        if submitted:

            if not new_question.strip():

                st.warning("Please enter your question.")

            else:

                existing_ids = [
                    int(q["id"][1:])
                    for q in questions
                    if q.get("id", "").startswith("K")
                    and q["id"][1:].isdigit()
                ]

                next_id = max(existing_ids, default=0) + 1

                question_record = {
                    "id": f"K{next_id:03d}",
                    "question": new_question.strip(),
                    "topic": new_topic,
                    "student_id": current_student["id"],
                    "answer": ""
                }

                questions.append(question_record)

                save_knowledge(questions)

                st.success("Your question has been posted!")

                st.rerun()