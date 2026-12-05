import streamlit as st
import json
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "resources.json"
REQUEST_FILE = ROOT / "data" / "resource_requests.json"

CATEGORIES = [
    "Stationery",
    "Electronics",
    "Lab Equipment",
    "Books",
    "Clothing & Coats",
    "Other Campus Supplies"
]

EXCHANGE_OPTIONS = [
    "Buy",
    "Sell",
    "Borrow",
    "Lend",
    "Pass On"
]


def load_json(path):
    if not path.exists():
        return []

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def infer_category(name):
    name = name.lower()

    if any(word in name for word in ["book", "textbook"]):
        return "Books"

    if any(word in name for word in [
        "arduino", "raspberry", "sensor", "circuit", "lab"
    ]):
        return "Lab Equipment"

    if any(word in name for word in ["coat", "uniform", "apron"]):
        return "Clothing & Coats"

    if any(word in name for word in [
        "laptop", "charger", "headphone", "keyboard", "mouse"
    ]):
        return "Electronics"

    if any(word in name for word in [
        "pen", "pencil", "calculator", "stationery", "notebook"
    ]):
        return "Stationery"

    return "Other Campus Supplies"


def load_resources():
    resources = load_json(DATA_FILE)

    for resource in resources:
        if not resource.get("category"):
            resource["category"] = infer_category(
                resource.get("name", "")
            )

    return resources


def show_resource_exchange_page(students):

    st.title("📦 Smart Resource Exchange")

    st.write(
        "Discover and exchange useful resources with students "
        "across your campus."
    )

    resources = load_resources()
    requests = load_json(REQUEST_FILE)

    student_map = {
        student["id"]: student for student in students
    }

    current_student = next(
        (s for s in students if s["id"] == "S001"),
        students[0] if students else None
    )

    if not current_student:
        st.error("No student profiles available.")
        return

    current_id = current_student["id"]

    # =====================================
    # EXPLORE RESOURCES
    # =====================================

    st.subheader("Explore Campus Resources")

    col1, col2, col3 = st.columns(3)

    with col1:
        search = st.text_input(
            "Search Resources",
            placeholder="Search books, Arduino, coats..."
        )

    with col2:
        selected_category = st.selectbox(
            "Category",
            ["All Categories"] + CATEGORIES
        )

    with col3:
        selected_option = st.selectbox(
            "Exchange Option",
            ["All Options"] + EXCHANGE_OPTIONS
        )

    filtered = resources

    if search.strip():
        filtered = [
            r for r in filtered
            if search.lower() in (
                r.get("name", "") + " " +
                r.get("description", "")
            ).lower()
        ]

    if selected_category != "All Categories":
        filtered = [
            r for r in filtered
            if r.get("category") == selected_category
        ]

    if selected_option != "All Options":
        filtered = [
            r for r in filtered
            if r.get("exchange_type") == selected_option
        ]

    available_only = st.checkbox(
        "Show available resources only",
        value=True
    )

    if available_only:
        filtered = [
            r for r in filtered
            if r.get("status", "").lower() == "available"
        ]

    st.caption(f"{len(filtered)} resources found")

    # =====================================
    # RESOURCE CARDS
    # =====================================

    if not filtered:
        st.info("No resources match your filters.")

    for resource in filtered:

        owner = student_map.get(
            resource.get("owner_id"), {}
        )

        status = resource.get("status", "Available")

        with st.container(border=True):

            st.markdown(f"### 📦 {resource['name']}")
            st.write(resource.get("description", ""))

            col1, col2 = st.columns(2)

            with col1:
                st.caption(
                    f"Category: {resource.get('category')}"
                )
                st.caption(
                    f"Exchange: {resource.get('exchange_type')}"
                )
                st.caption(
                    f"Owner: {owner.get('name', 'Campus Student')}"
                )

            with col2:
                if status.lower() == "available":
                    st.success(status)
                else:
                    st.warning(status)

            if resource.get("owner_id") == current_id:
                st.caption("Listed by you.")

            elif status.lower() == "available":

                existing_request = next(
                    (
                        req for req in requests
                        if req["resource_id"] == resource["id"]
                        and req["requester_id"] == current_id
                        and req["status"] == "Pending"
                    ),
                    None
                )

                if existing_request:
                    st.info("Your request is awaiting the owner's response.")

                elif st.button(
                    "Request Resource",
                    key=f"request_{resource['id']}",
                    use_container_width=True
                ):

                    existing_ids = [
                        int(req["id"][1:])
                        for req in requests
                        if req.get("id", "").startswith("Q")
                        and req["id"][1:].isdigit()
                    ]

                    next_id = max(existing_ids, default=0) + 1

                    new_request = {
                        "id": f"Q{next_id:03d}",
                        "resource_id": resource["id"],
                        "requester_id": current_id,
                        "owner_id": resource["owner_id"],
                        "status": "Pending",
                        "requested_at": datetime.now().isoformat(
                            timespec="seconds"
                        )
                    }

                    requests.append(new_request)
                    save_json(REQUEST_FILE, requests)

                    st.success("Your request has been sent to the owner.")
                    st.rerun()

    # =====================================
    # MY REQUESTS
    # =====================================

    st.divider()
    st.subheader("📋 My Resource Requests")

    my_requests = [
        req for req in requests
        if req["requester_id"] == current_id
    ]

    if not my_requests:
        st.info("You haven't requested any resources yet.")

    for req in reversed(my_requests):

        resource = next(
            (r for r in resources if r["id"] == req["resource_id"]),
            {}
        )

        with st.container(border=True):

            st.markdown(
                f"**{resource.get('name', 'Resource unavailable')}**"
            )

            st.caption(
                f"Request ID: {req['id']}"
            )

            if req["status"] == "Pending":
                st.warning("Awaiting owner's response")

            elif req["status"] == "Accepted":
                st.success("Request accepted")

            else:
                st.error("Request declined or closed")

    # =====================================
    # OWNER REQUEST MANAGEMENT
    # =====================================

    st.divider()
    st.subheader("📨 Requests for Your Resources")

    owner_requests = [
        req for req in requests
        if req["owner_id"] == current_id
        and req["status"] == "Pending"
    ]

    if not owner_requests:
        st.info("You have no pending resource requests.")

    for req in owner_requests:

        resource = next(
            (r for r in resources if r["id"] == req["resource_id"]),
            {}
        )

        requester = student_map.get(
            req["requester_id"], {}
        )

        with st.container(border=True):

            st.markdown(
                f"### {resource.get('name', 'Resource')}"
            )

            st.write(
                f"Requested by: **{requester.get('name', 'Student')}**"
            )

            st.caption(
                f"Request ID: {req['id']}"
            )

            col1, col2 = st.columns(2)

            with col1:
                if st.button(
                    "Accept Request",
                    key=f"accept_{req['id']}",
                    use_container_width=True
                ):

                    req["status"] = "Accepted"

                    for item in resources:
                        if item["id"] == req["resource_id"]:
                            item["status"] = "Reserved"

                    # Close other pending requests for this resource.
                    for other in requests:
                        if (
                            other["resource_id"] == req["resource_id"]
                            and other["id"] != req["id"]
                            and other["status"] == "Pending"
                        ):
                            other["status"] = "Closed"

                    save_json(REQUEST_FILE, requests)
                    save_json(DATA_FILE, resources)

                    st.success("Request accepted.")
                    st.rerun()

            with col2:
                if st.button(
                    "Decline Request",
                    key=f"decline_{req['id']}",
                    use_container_width=True
                ):

                    req["status"] = "Declined"

                    save_json(REQUEST_FILE, requests)

                    st.success("Request declined.")
                    st.rerun()

    # =====================================
    # LIST A RESOURCE
    # =====================================

    st.divider()
    st.subheader("➕ List a Resource")

    with st.form("add_resource_form"):

        resource_name = st.text_input(
            "Resource Name",
            placeholder="Example: Arduino Uno Kit"
        )

        category = st.selectbox(
            "Resource Category",
            CATEGORIES
        )

        description = st.text_area(
            "Description",
            placeholder="Describe the resource and its condition."
        )

        exchange_type = st.selectbox(
            "What would you like to do?",
            EXCHANGE_OPTIONS
        )

        submitted = st.form_submit_button(
            "List Resource",
            use_container_width=True
        )

        if submitted:

            if not resource_name.strip():
                st.warning("Please enter a resource name.")

            elif not description.strip():
                st.warning("Please enter a description.")

            else:

                existing_ids = [
                    int(r["id"][1:])
                    for r in resources
                    if r.get("id", "").startswith("R")
                    and r["id"][1:].isdigit()
                ]

                next_id = max(existing_ids, default=0) + 1

                new_resource = {
                    "id": f"R{next_id:03d}",
                    "name": resource_name.strip(),
                    "category": category,
                    "description": description.strip(),
                    "owner_id": current_id,
                    "exchange_type": exchange_type,
                    "status": "Available"
                }

                resources.append(new_resource)

                save_json(DATA_FILE, resources)

                st.success("Your resource has been listed successfully.")
                st.rerun()