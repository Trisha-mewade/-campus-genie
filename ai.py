
import json
import os
import re

import streamlit as st
from google import genai


MODEL_NAME = "gemini-3.8-flash"


def get_api_key():
    """Read the API key securely from Streamlit Secrets or environment."""
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return os.getenv("GEMINI_API_KEY")


def rule_based_understanding(user_text):
    """Fallback if the Gemini API is unavailable."""

    text = user_text.lower()

    duration_pattern = (
        r"\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten)"
        r"\s*(days?|weeks?|months?)\b"
    )

    duration_match = re.search(duration_pattern, text)

    number_words = {
        "one": "1", "two": "2", "three": "3",
        "four": "4", "five": "5", "six": "6",
        "seven": "7", "eight": "8", "nine": "9",
        "ten": "10"
    }

    duration = None

    if duration_match:
        number = duration_match.group(1)
        unit = duration_match.group(2)
        number = number_words.get(number, number)
        duration = f"{number} {unit}"

    resource_keywords = [
        "arduino", "raspberry pi", "calculator",
        "book", "laptop", "jumper wire"
    ]

    skill_keywords = [
        "python", "machine learning", "ml",
        "computer vision", "sql", "java",
        "web development", "iot", "dsa", "power bi",
        "object detection", "tensorflow"
    ]

    resource = next(
        (word for word in resource_keywords if word in text), None
    )

    skill = next(
        (word for word in skill_keywords if word in text), None
    )

    if any(word in text for word in [
        "hackathon", "competition", "workshop", "opportunity"
    ]):
        purpose = "opportunity"
        route = "opportunity"

    elif any(word in text for word in [
        "teammate", "team member", "partner", "collaborate"
    ]):
        purpose = "teammate"
        route = "student"

    elif any(word in text for word in [
        "study group", "study partner", "group study"
    ]):
        purpose = "study"
        route = "study_group"

    elif any(word in text for word in [
        "question", "answer", "doubt", "knowledge"
    ]):
        purpose = "learning"
        route = "knowledge"

    elif resource:
        purpose = "resource"
        route = "resource"

    elif skill:
        purpose = "learning"
        route = "student"

    else:
        purpose = "general"
        route = "general"

    return {
        "original_text": user_text,
        "resource": resource,
        "skill": skill,
        "duration": duration,
        "purpose": purpose,
        "route": route
    }


def understand_need(user_text):
    """Use Gemini to understand a student's request."""

    fallback = rule_based_understanding(user_text)
    api_key = get_api_key()

    if not api_key:
        return fallback

    try:
        client = genai.Client(api_key=api_key)

        prompt = f"""
You are the AI Student Need Intelligence system for Campus Genie,
a student resource and collaboration platform.

Understand the student's request and extract:

1. resource: A specific item or equipment needed, or null.
2. skill: The main skill or domain involved, or null.
3. duration: Requested duration such as 5 days or 2 weeks, or null.
4. purpose: One of resource, opportunity, teammate, study,
   learning, or general.
5. route: One of resource, opportunity, student, study_group,
   knowledge, or general.

Rules:
- Understand natural language and synonyms.
- Do not invent resources, skills or durations.
- If the student wants a teammate, use route student.
- If the student wants a hackathon or competition, use route opportunity.
- If the student needs equipment, use route resource.
- Return only structured JSON.

Student request: {user_text}
"""

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "temperature": 0.1
            }
        )

        result = json.loads(response.text)

        valid_routes = {
            "resource", "opportunity", "student",
            "study_group", "knowledge", "general"
        }

        valid_purposes = {
            "resource", "opportunity", "teammate",
            "study", "learning", "general"
        }

        return {
            "original_text": user_text,
            "resource": result.get("resource"),
            "skill": result.get("skill"),
            "duration": result.get("duration"),
            "purpose": (
                result.get("purpose")
                if result.get("purpose") in valid_purposes
                else "general"
            ),
            "route": (
                result.get("route")
                if result.get("route") in valid_routes
                else "general"
            )
        }

    except Exception:
        return fallback
