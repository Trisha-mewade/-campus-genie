def match_resources(need, resources):

    keyword = need.get("resource") or need.get("skill") or ""

    results = []

    for item in resources:

        searchable = (
            item.get("name", "") + " " +
            item.get("category", "") + " " +
            item.get("description", "")
        ).lower()

        if keyword.lower() in searchable:

            if item.get("status", "Available").lower() == "available":
                results.append(item)

    return results


def match_opportunities(need, opportunities):

    keyword = need.get("skill") or ""

    results = []

    for item in opportunities:

        skills = item.get("required_skills", [])

        searchable = (
            " ".join(skills) + " " +
            item.get("title", "")
        ).lower()

        if not keyword or keyword.lower() in searchable:
            results.append(item)

    return results


def match_students(need, students):

    keyword = need.get("skill") or ""

    results = []

    for student in students:

        skills = student.get("skills", [])

        for skill in skills:

            if (
                not keyword
                or keyword.lower() in skill.lower()
                or skill.lower() in keyword.lower()
            ):
                results.append(student)
                break

    return results