import re


def understand_need(user_text):

    text = user_text.lower()

    need = {
        "original_text": user_text,
        "resource": None,
        "skill": None,
        "duration": None,
        "purpose": None,
        "route": "general"
    }

    # 1. Identify resources
    resources = [
        "arduino",
        "raspberry pi",
        "calculator",
        "book",
        "laptop",
        "jumper wire"
    ]

    for resource in resources:
        if resource in text:
            need["resource"] = resource
            need["route"] = "resource"
            break

    # 2. Identify skills
    skills = [
        "python",
        "machine learning",
        "ml",
        "computer vision",
        "sql",
        "java",
        "web development",
        "iot",
        "dsa",
        "power bi"
    ]

    for skill in skills:
        if skill in text:
            need["skill"] = skill

            if need["route"] == "general":
                need["route"] = "student"

            break

    # 3. Identify duration
    number_words = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
        "eight": 8,
        "nine": 9,
        "ten": 10
    }

    duration_pattern = (
        r"\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten)"
        r"\s*(days?|weeks?|months?)\b"
    )

    match = re.search(duration_pattern, text)

    if match:
        number = match.group(1)
        unit = match.group(2)

        if number in number_words:
            number = number_words[number]

        need["duration"] = f"{number} {unit}"

    # 4. Identify purpose
    if any(word in text for word in [
        "hackathon",
        "competition",
        "workshop",
        "project"
    ]):
        need["purpose"] = "opportunity"
        need["route"] = "opportunity"

    elif any(word in text for word in [
        "learn",
        "study",
        "understand",
        "prepare"
    ]):
        need["purpose"] = "learning"
        need["route"] = "knowledge_or_study_group"

    elif any(word in text for word in [
        "teammate",
        "team member",
        "partner",
        "collaborate"
    ]):
        need["purpose"] = "find teammate"
        need["route"] = "student"

    return need