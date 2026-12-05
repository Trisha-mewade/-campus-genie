import streamlit as st
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "opportunities.json"


def load_opportunities():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_opportunities(opportunities):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(opportunities, file, indent=4)


def show_opportunity_hub_page(students):

    st.title("🚀 Opportunity & Project Hub")

    st.write(
        "Discover hackathons, competitions, workshops and projects. "
        "Find opportunities that match your skills and interests."
    )

    opportunities = load_opportunities()

    # Search and filters
    st.subheader("Explore Opportunities")

    col1, col2 = st.columns(2)

    with col1:
        search = st.text_input(
            "Search Opportunities",
            placeholder="Search hackathons, AI, Python..."
        )

    with col2:
        categories = sorted(set(
            o.get("category", "Other")
            for o in opportunities
        ))

        selected_category = st.selectbox(
            "Category",
            ["All Categories"] + categories
        )

    filtered = opportunities

    if search.strip():
        filtered = [
            o for o in filtered
            if search.lower() in (
                o.get("title", "") + " " +
                o.get("description", "") + " " +
                " ".join(o.get("required_skills", []))
            ).lower()
        ]

    if selected_category != "All Categories":
        filtered = [
            o for o in filtered
            if o.get("category", "Other") == selected_category
        ]

    st.caption(f"{len(filtered)} opportunities found")

    if not filtered:
        st.info("No matching opportunities found.")

    for opportunity in filtered:

        with st.container(border=True):

            st.markdown(
                f"### 🚀 {opportunity.get('title', 'Untitled Opportunity')}"
            )

            st.write(
                opportunity.get("description", "")
            )

            st.write(
                "**Required Skills:** " +
                ", ".join(opportunity.get("required_skills", []))
            )

            col1, col2 = st.columns(2)

            with col1:
                st.caption(
                    f"📅 Date: {opportunity.get('date', 'Not specified')}"
                )

            with col2:
                status = opportunity.get("status", "Open")

                if status.lower() == "open":
                    st.success(status)
                else:
                    st.warning(status)

            if status.lower() == "open":

                if st.button(
                    "I'm Interested",
                    key=f"interest_{opportunity['id']}",
                    use_container_width=True
                ):
                    st.success(
                        "Interest recorded for this demo. "
                        "Registration is not connected yet."
                    )

    # Project skill gap identification
    st.divider()

    st.subheader("🎯 Project Skill Gap Finder")

    st.write(
        "Enter the skills required for your project. "
        "Campus Genie will identify students whose skills "
        "match your requirements."
    )

    project_skills = st.multiselect(
        "Required Skills",
        sorted(set(
            skill
            for student in students
            for skill in student.get("skills", [])
        ))
    )

    if st.button(
        "Find Matching Students",
        use_container_width=True
    ):

        if not project_skills:
            st.warning("Select at least one skill.")

        else:
            matches = []

            for student in students:

                matched_skills = [
                    skill for skill in project_skills
                    if skill.lower() in [
                        s.lower() for s in student.get("skills", [])
                    ]
                ]

                if matched_skills:
                    matches.append((student, matched_skills))

            if matches:

                st.success(f"{len(matches)} matching students found.")

                for student, matched_skills in matches:

                    with st.container(border=True):

                        st.markdown(f"**{student['name']}**")
                        st.write(student["branch"])

                        st.caption(
                            "Matching Skills: " +
                            ", ".join(matched_skills)
                        )

                        st.caption(
                            f"Availability: {student['availability']}"
                        )

            else:
                st.info("No students matched the selected skills.")

    # Add an opportunity
    st.divider()

    st.subheader("➕ Add an Opportunity")

    with st.form("add_opportunity_form"):

        title = st.text_input(
            "Opportunity Title",
            placeholder="Example: AI Innovation Hackathon"
        )

        description = st.text_area(
            "Description",
            placeholder="Describe the opportunity."
        )

        category = st.selectbox(
            "Category",
            [
                "Hackathon",
                "Competition",
                "Workshop",
                "Project",
                "Other"
            ]
        )

        required_skills = st.multiselect(
            "Required Skills",
            sorted(set(
                skill
                for student in students
                for skill in student.get("skills", [])
            ))
        )

        date = st.text_input(
            "Date",
            placeholder="Example: 20 December 2026"
        )

        submitted = st.form_submit_button(
            "Add Opportunity",
            use_container_width=True
        )

        if submitted:

            if not title.strip() or not description.strip() or not date.strip():
                st.warning("Please fill in the title, description and date.")

            else:

                existing_ids = [
                    int(o["id"][1:])
                    for o in opportunities
                    if o.get("id", "").startswith("O")
                    and o["id"][1:].isdigit()
                ]

                next_id = max(existing_ids, default=0) + 1

                new_opportunity = {
                    "id": f"O{next_id:03d}",
                    "title": title.strip(),
                    "description": description.strip(),
                    "category": category,
                    "required_skills": required_skills,
                    "date": date.strip(),
                    "status": "Open"
                }

                opportunities.append(new_opportunity)
                save_opportunities(opportunities)

                st.success("Opportunity added successfully!")
                st.rerun()