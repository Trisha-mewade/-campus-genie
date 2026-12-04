import streamlit as st
import json
from pathlib import Path
from datetime import datetime

from modules.knowledge import show_knowledge_page
from modules.study_groups import show_study_groups_page
from modules.resource_exchange import show_resource_exchange_page
from modules.opportunity_hub import show_opportunity_hub_page

from ai import understand_need
from matching import (
    match_resources,
    match_opportunities,
    match_students
)


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Campus Genie",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
ASSETS = ROOT / "assets"

LOGO_PATH = ASSETS / "Campus Genie logo.png"


# ==========================================
# 2. SESSION STATE
# ==========================================

if "current_page" not in st.session_state:
    st.session_state.current_page = "Home"

if "search_results" not in st.session_state:
    st.session_state.search_results = None


# ==========================================
# 3. LOAD JSON DATA
# ==========================================

def load_json(filename):

    file_path = DATA / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(filename, data):

    file_path = DATA / filename

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


students = load_json("students.json")
resources = load_json("resources.json")
opportunities = load_json("opportunities.json")


# ==========================================
# 4. HTML RENDERING HELPER
# ==========================================

def render_html(content):

    if hasattr(st, "html"):
        st.html(content)
    else:
        st.markdown(content, unsafe_allow_html=True)


# ==========================================
# 5. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* MAIN APPLICATION */

.stApp {
    background-color: #101827;
    color: #F4F7FB;
}

.block-container {
    max-width: 1250px;
    padding-top: 1.2rem;
    padding-bottom: 3rem;
}

/* TYPOGRAPHY */

h1, h2, h3, h4 {
    color: #F4F7FB !important;
}

p, label {
    color: #B8C4D6;
}

/* COLOUR PALETTE */

:root {
    --background: #101827;
    --card: #1B2738;
    --card-hover: #223449;
    --accent: #278B91;
    --accent-hover: #347F72;
    --green: #39A982;
    --text: #F4F7FB;
    --muted: #B8C4D6;
    --border: #344256;
}

/* NAVIGATION BUTTONS */

div[data-testid="stPopover"] {
    width: 100%;
}

div[data-testid="stPopover"] > button {
    width: 100%;
    min-height: 43px;
    background-color: #1B2738 !important;
    color: #F4F7FB !important;
    border: 1px solid #46566B !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    justify-content: center;
}

div[data-testid="stPopover"] > button:hover {
    background-color: #223449 !important;
    border-color: #278B91 !important;
    color: #FFFFFF !important;
}

/* BUTTONS */

.stButton > button {
    background-color: #278B91;
    color: #FFFFFF;
    border: 1px solid #278B91;
    border-radius: 9px;
    font-weight: 600;
    padding: 0.55rem 1rem;
    transition: 0.2s;
}

.stButton > button:hover {
    background-color: #347F72;
    color: #FFFFFF;
    border-color: #347F72;
}

/* INPUTS */

.stTextArea textarea,
.stTextInput input {
    background-color: #1B2738 !important;
    color: #FFFFFF !important;
    border: 1px solid #46566B !important;
    border-radius: 10px !important;
}

.stTextArea textarea::placeholder {
    color: #8999AD !important;
}

/* HERO */

.hero {
    background: linear-gradient(
        115deg,
        #172B42,
        #153448
    );
    border: 1px solid #28516A;
    border-radius: 22px;
    padding: 48px 35px;
    margin: 20px 0 30px 0;
    text-align: center;
}

.hero-tag {
    color: #55B99A;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 3px;
    margin-bottom: 12px;
}

.hero-heading {
    color: #FFFFFF;
    font-size: 42px;
    font-weight: 800;
    line-height: 1.3;
    margin-bottom: 15px;
}

.hero-highlight {
    color: #55B99A;
}

.hero-description {
    color: #C3D0DF;
    font-size: 15px;
    line-height: 1.8;
    max-width: 680px;
    margin: auto;
}

/* SEARCH */

.search-heading {
    color: #FFFFFF;
    font-size: 23px;
    font-weight: 750;
    margin-bottom: 6px;
}

.search-subheading {
    color: #AAB8CA;
    font-size: 14px;
    line-height: 1.7;
    margin-bottom: 15px;
}

/* MODULE CARDS */

.module-card {
    background: linear-gradient(
        145deg,
        #1D2A3D,
        #172235
    );
    border: 1px solid #344256;
    border-radius: 16px;
    padding: 25px;
    min-height: 180px;
    margin-bottom: 12px;
    transition: 0.2s;
}

.module-icon {
    font-size: 30px;
    margin-bottom: 12px;
}

.module-title {
    color: #FFFFFF;
    font-size: 18px;
    font-weight: 700;
    margin-bottom: 8px;
}

.module-description {
    color: #AAB8CA;
    font-size: 13px;
    line-height: 1.7;
}

/* STATISTICS */

.stat-card {
    background-color: #1B2738;
    border: 1px solid #344256;
    border-radius: 13px;
    padding: 20px;
    text-align: center;
}

.stat-number {
    color: #55B99A;
    font-size: 30px;
    font-weight: 750;
}

.stat-label {
    color: #AAB8CA;
    font-size: 13px;
}

/* SECTION HEADINGS */

.section-heading {
    font-size: 23px;
    font-weight: 750;
    color: #FFFFFF;
    margin-top: 28px;
    margin-bottom: 5px;
}

/* FOOTER */

footer {
    visibility: hidden;
}

hr {
    border-color: #344256;
}

/* MOBILE */

@media (max-width: 768px) {

    .hero {
        padding: 30px 18px;
    }

    .hero-heading {
        font-size: 29px;
    }

    .module-card {
        padding: 18px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 6. NAVIGATION FUNCTIONS
# ==========================================

def navigate(page):

    st.session_state.current_page = page
    st.session_state.search_results = None


# ==========================================
# 7. TOP NAVIGATION BAR
# ==========================================

logo_col, menu_col, profile_col = st.columns(
    [5, 1.5, 1.5],
    vertical_alignment="center"
)


# LOGO AND BRAND NAME

with logo_col:

    logo_icon_col, logo_text_col = st.columns(
        [1.5, 3.5],
        vertical_alignment="center"
    )

    with logo_icon_col:

        if LOGO_PATH.exists():

            st.image(
                str(LOGO_PATH),
                width=155
            )

        else:

            st.error("Campus Genie logo not found in assets folder.")

    with logo_text_col:

        render_html("""
        <div style="
            font-size:21px;
            font-weight:800;
            color:#F4F7FB;
            white-space:nowrap;
            padding-top:5px;
        ">
            CAMPUS <span style="color:#39A982;">GENIE</span>
        </div>
        """)


# MENU

with menu_col:

    with st.popover("☰ Menu", use_container_width=True):

        st.markdown("### Navigation")

        menu_pages = {
            "🏠 Home": "Home",
            "📦 Resource Exchange": "Resource Exchange",
            "🚀 Opportunity Hub": "Opportunity Hub",
            "🧠 Knowledge Network": "Knowledge Network",
            "👥 Study Groups": "Study Groups",
            "❓ Help & Support": "Help & Support"
        }

        for label, page_name in menu_pages.items():

            if st.button(
                label,
                key="menu_" + page_name,
                use_container_width=True
            ):

                navigate(page_name)
                st.rerun()


# PROFILE

with profile_col:

    with st.popover("👤 Profile", use_container_width=True):

        st.markdown("### Student Profile")

        student = next(
            (s for s in students if s["id"] == "S001"),
            students[0]
        )

        st.markdown(f"**{student['name']}**")

        st.caption(f"Student ID: {student['id']}")

        st.write(f"Branch: {student['branch']}")
        st.write(f"Year: {student['year']}")

        st.write(
            "Skills: " + ", ".join(student["skills"])
        )

        st.write(
            f"Availability: {student['availability']}"
        )


st.divider()


# ==========================================
# 8. HOME PAGE
# ==========================================

if st.session_state.current_page == "Home":

    # HERO

    render_html("""
    <div class="hero">

        <div class="hero-tag">
            THE STUDENT NETWORK
        </div>

        <div class="hero-heading">
            Your Campus.<br>
            Your Network. <span class="hero-highlight">Your Future.</span>
        </div>

        <div class="hero-description">
            Discover resources, connect with talented students,
            explore opportunities and learn together.
            Everything your campus has to offer, connected in one place.
        </div>

    </div>
    """)


    # AI SEARCH

    render_html("""
    <div class="search-heading">
        ✨ What do you need today?
    </div>

    <div class="search-subheading">
        Describe what you need in your own words.
        Campus Genie will help you discover relevant
        resources, students and opportunities.
    </div>
    """)

    user_query = st.text_area(
        "Your requirement",
        placeholder=(
            "Example: I need an Arduino kit for five days "
            "and a Python teammate for my project."
        ),
        height=100,
        label_visibility="collapsed"
    )

    if st.button(
        "✨ Find My Matches",
        use_container_width=True
    ):

        if not user_query.strip():

            st.warning("Please describe what you need.")

        else:

            need = understand_need(user_query)

            st.session_state.search_results = {
                "need": need,
                "resources": match_resources(need, resources),
                "students": match_students(need, students),
                "opportunities": match_opportunities(need, opportunities)
            }


    # SEARCH RESULTS

    if st.session_state.search_results:

        results = st.session_state.search_results
        need = results["need"]

        st.divider()

        st.subheader("Your Request Analysis")

        r1, r2, r3 = st.columns(3)

        with r1:
            st.metric(
                "Resource",
                need["resource"] or "Not identified"
            )

        with r2:
            st.metric(
                "Skill",
                need["skill"] or "Not identified"
            )

        with r3:
            st.metric(
                "Duration",
                need["duration"] or "Not specified"
            )

        if need["purpose"]:
            st.caption(f"Identified purpose: {need['purpose']}")

        # RESOURCE RESULTS

        st.subheader("📦 Matching Resources")

        if results["resources"]:

            for item in results["resources"]:

                with st.container(border=True):

                    st.markdown(f"**{item['name']}**")
                    st.write(item["description"])

                    st.caption(
                        f"{item['exchange_type']} · "
                        f"Owner: {item['owner_id']}"
                    )

                    st.success(item["status"])

        else:
            st.info("No matching available resources found.")

        # STUDENT RESULTS

        st.subheader("👥 Matching Students")

        if results["students"]:

            for student in results["students"]:

                with st.container(border=True):

                    st.markdown(f"**{student['name']}**")
                    st.write(student["branch"])

                    st.write(
                        "Skills: " + ", ".join(student["skills"])
                    )

                    st.caption(
                        f"Availability: {student['availability']}"
                    )

        else:
            st.info("No matching students found.")

        # OPPORTUNITY RESULTS

        st.subheader("🚀 Matching Opportunities")

        if results["opportunities"]:

            for opportunity in results["opportunities"]:

                with st.container(border=True):

                    st.markdown(f"**{opportunity['title']}**")
                    st.write(opportunity["description"])

                    st.write(
                        "Skills: " +
                        ", ".join(opportunity["required_skills"])
                    )

                    st.caption(f"Date: {opportunity['date']}")

        else:
            st.info("No matching opportunities found.")


    # FOUR MODULE CARDS

    render_html("""
    <div class="section-heading">
        Explore Campus Genie
    </div>
    """)

    st.caption(
        "Everything you need to make the most of your campus."
    )

    module_data = [
        (
            "📦",
            "Smart Resource Exchange",
            "Borrow, lend, buy, sell and reuse resources within your campus.",
            "Resource Exchange"
        ),
        (
            "🚀",
            "Opportunity & Project Hub",
            "Discover hackathons, competitions, workshops and projects.",
            "Opportunity Hub"
        ),
        (
            "🧠",
            "Student Knowledge Network",
            "Learn from students with relevant skills and project experience.",
            "Knowledge Network"
        ),
        (
            "👥",
            "AI Study Groups",
            "Find students with similar subjects, goals and availability.",
            "Study Groups"
        )
    ]

    col1, col2 = st.columns(2)

    for index, module in enumerate(module_data):

        icon, title, description, page = module

        target_col = col1 if index % 2 == 0 else col2

        with target_col:

            render_html(f"""
            <div class="module-card">

                <div class="module-icon">{icon}</div>

                <div class="module-title">
                    {title}
                </div>

                <div class="module-description">
                    {description}
                </div>

            </div>
            """)

            if st.button(
                "Explore Module →",
                key="module_" + page,
                use_container_width=True
            ):

                navigate(page)
                st.rerun()


    # STATISTICS

    render_html("""
    <div class="section-heading">
        Campus at a Glance
    </div>
    """)

    available_resources = [
        r for r in resources
        if r.get("status", "").lower() == "available"
    ]

    open_opportunities = [
        o for o in opportunities
        if o.get("status", "").lower() == "open"
    ]

    c1, c2, c3 = st.columns(3)

    statistics = [
        (len(students), "Students"),
        (len(available_resources), "Available Resources"),
        (len(open_opportunities), "Open Opportunities")
    ]

    for col, (number, label) in zip(
        [c1, c2, c3],
        statistics
    ):

        with col:

            render_html(f"""
            <div class="stat-card">

                <div class="stat-number">
                    {number}
                </div>

                <div class="stat-label">
                    {label}
                </div>

            </div>
            """)


# ==========================================
# 9. MODULE PAGES
# ==========================================

elif st.session_state.current_page == "Resource Exchange":

    show_resource_exchange_page(students)


elif st.session_state.current_page == "Opportunity Hub":

    show_opportunity_hub_page(students)


elif st.session_state.current_page == "Knowledge Network":

    show_knowledge_page(students)


elif st.session_state.current_page == "Study Groups":

    show_study_groups_page(students)


# ==========================================
# 10. HELP & SUPPORT
# ==========================================

elif st.session_state.current_page == "Help & Support":

    st.title("❓ Help & Support")

    st.write(
        "Need assistance using Campus Genie? "
        "Find answers to common questions or send us a message."
    )

    st.subheader("Frequently Asked Questions")

    with st.expander("What is Campus Genie?"):

        st.write(
            "Campus Genie is a student-focused platform "
            "that connects campus resources, opportunities, "
            "knowledge and study groups in one place."
        )

    with st.expander("How does Resource Exchange work?"):

        st.write(
            "Students can discover resources available "
            "within their campus and explore options to "
            "borrow, lend, buy, sell or pass on items."
        )

    with st.expander("How does AI Need Search work?"):

        st.write(
            "Describe what you need in natural language. "
            "Campus Genie analyses your request and searches "
            "for relevant resources, students and opportunities."
        )

    st.divider()

    st.subheader("Contact Support")

    with st.form("support_form"):

        support_name = st.text_input(
            "Your name",
            placeholder="Enter your name"
        )

        support_message = st.text_area(
            "Describe your issue",
            placeholder="Tell us how we can help...",
            height=120
        )

        submitted = st.form_submit_button(
            "Submit Support Message",
            use_container_width=True
        )

        if submitted:

            if not support_name.strip() or not support_message.strip():

                st.warning("Please fill in both fields.")

            else:

                support_file = DATA / "support_messages.json"

                if support_file.exists():

                    with open(support_file, "r", encoding="utf-8") as file:
                        support_messages = json.load(file)

                else:
                    support_messages = []

                new_message = {
                    "name": support_name.strip(),
                    "message": support_message.strip(),
                    "submitted_at": datetime.now().isoformat(
                        timespec="seconds"
                    )
                }

                support_messages.append(new_message)

                save_json(
                    "support_messages.json",
                    support_messages
                )

                st.success(
                    "Your message has been submitted successfully."
                )


# ==========================================
# 11. FOOTER
# ==========================================

st.divider()

render_html("""
<div style="
    text-align:center;
    color:#8999AD;
    font-size:12px;
    padding:12px;
    line-height:1.8;
">
    <strong style="color:#55B99A;">CAMPUS GENIE</strong>
    · YOUR CAMPUS, CONNECTED
    <br>
    Built for students, powered by collaboration.
</div>
""")