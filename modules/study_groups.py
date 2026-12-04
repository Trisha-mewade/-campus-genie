import streamlit as st
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "study_groups.json"


def load_groups():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_groups(groups):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(groups, file, indent=4)


def show_study_groups_page(students):

    st.title("📚 AI-Personalized Study Groups")
    st.write(
        "Find students with similar learning goals, "
        "create study groups and learn together."
    )

    groups = load_groups()
    student_map = {student["id"]: student for student in students}

    # Demo profile
    current_student = next(
        (s for s in students if s["id"] == "S001"),
        students[0] if students else None
    )

    if not current_student:
        st.error("No student profiles available.")
        return

    st.subheader("Explore Study Groups")

    col1, col2, col3 = st.columns(3)

    with col1:
        subjects = sorted(set(g.get("subject", "General") for g in groups))
        selected_subject = st.selectbox(
            "Subject",
            ["All Subjects"] + subjects
        )

    with col2:
        levels = sorted(set(g.get("level", "Beginner") for g in groups))
        selected_level = st.selectbox(
            "Difficulty Level",
            ["All Levels"] + levels
        )

    with col3:
        availability_options = sorted(
            set(g.get("availability", "Flexible") for g in groups)
        )
        selected_availability = st.selectbox(
            "Availability",
            ["Any Time"] + availability_options
        )

    filtered_groups = groups

    if selected_subject != "All Subjects":
        filtered_groups = [
            g for g in filtered_groups
            if g.get("subject") == selected_subject
        ]

    if selected_level != "All Levels":
        filtered_groups = [
            g for g in filtered_groups
            if g.get("level") == selected_level
        ]

    if selected_availability != "Any Time":
        filtered_groups = [
            g for g in filtered_groups
            if g.get("availability") == selected_availability
        ]

    st.caption(f"{len(filtered_groups)} study groups found")

    if not filtered_groups:
        st.info("No groups match these filters. Try changing your selection.")

    for group in filtered_groups:

        members = group.get("members", [])
        max_members = group.get("max_members", 5)
        is_member = current_student["id"] in members
        is_full = len(members) >= max_members

        with st.container(border=True):

            st.markdown(f"### 📖 {group.get('name', 'Study Group')}")

            st.write(group.get("description", "Learn together with other students."))

            col1, col2, col3 = st.columns(3)

            col1.write(f"**Subject:** {group.get('subject', 'General')}")
            col2.write(f"**Level:** {group.get('level', 'Beginner')}")
            col3.write(f"**Time:** {group.get('availability', 'Flexible')}")

            st.progress(
                min(len(members) / max_members, 1.0)
                if max_members > 0 else 0
            )

            st.caption(
                f"👥 {len(members)} / {max_members} members"
            )

            if members:
                member_names = [
                    student_map[mid]["name"]
                    for mid in members
                    if mid in student_map
                ]
                st.caption("Members: " + ", ".join(member_names))

            if is_member:
                st.success("You are already a member of this group.")

            elif is_full:
                st.warning("This group is full.")

            else:
                if st.button(
                    "Join Group",
                    key=f"join_{group['id']}",
                    use_container_width=True
                ):
                    for item in groups:
                        if item["id"] == group["id"]:
                            if current_student["id"] not in item["members"]:
                                if len(item["members"]) < item["max_members"]:
                                    item["members"].append(current_student["id"])

                    save_groups(groups)
                    st.success("You joined the study group!")
                    st.rerun()

    st.divider()

    # Create a new study group
    st.subheader("➕ Create a Study Group")

    st.write("Start a group and invite other students to learn together.")

    with st.form("create_study_group_form"):

        group_name = st.text_input(
            "Group Name",
            placeholder="Example: Python Weekend Learners"
        )

        description = st.text_area(
            "Description",
            placeholder="What will your group focus on?"
        )

        col1, col2 = st.columns(2)

        with col1:
            subject = st.selectbox(
                "Subject",
                [
                    "Python",
                    "Data Structures",
                    "Machine Learning",
                    "Artificial Intelligence",
                    "Database",
                    "Computer Vision",
                    "Web Development",
                    "Other"
                ]
            )

            level = st.selectbox(
                "Difficulty Level",
                ["Beginner", "Intermediate", "Advanced"]
            )

        with col2:
            availability = st.selectbox(
                "Availability",
                ["Weekends", "Evenings", "Mornings", "Flexible"]
            )

            max_members = st.number_input(
                "Maximum Members",
                min_value=2,
                max_value=20,
                value=5
            )

        submitted = st.form_submit_button(
            "Create Study Group",
            use_container_width=True
        )

        if submitted:

            if not group_name.strip():
                st.warning("Please enter a group name.")

            elif not description.strip():
                st.warning("Please enter a group description.")

            else:

                existing_ids = [
                    int(g["id"][1:])
                    for g in groups
                    if g.get("id", "").startswith("G")
                    and g["id"][1:].isdigit()
                ]

                next_id = max(existing_ids, default=0) + 1

                new_group = {
                    "id": f"G{next_id:03d}",
                    "name": group_name.strip(),
                    "description": description.strip(),
                    "subject": subject,
                    "level": level,
                    "availability": availability,
                    "max_members": int(max_members),
                    "members": [current_student["id"]]
                }

                groups.append(new_group)
                save_groups(groups)

                st.success("Your study group has been created!")
                st.rerun()