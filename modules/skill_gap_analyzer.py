from modules.skill_extractor import taxonomy


def analyze_gaps(result: dict, job: dict) -> list[dict]:
    rows = []
    for status, skills, priority in [
        ("Demonstrated", result["demonstrated"], "Maintain"),
        ("Mentioned only", result["partial"], "Add evidence"),
        ("Missing required evidence", result["required_missing"], "High"),
        ("Missing preferred evidence", result["preferred_missing"], "Medium"),
    ]:
        for skill in skills:
            info = taxonomy()[skill]
            rows.append(
                {
                    "skill": skill,
                    "status": status,
                    "priority": priority,
                    "why": f"{job['title']} lists {skill} as {'required' if skill in job['required'] else 'preferred'}.",
                    "evidence": result["evidence"].get(skill, []),
                    "topics": info["topics"],
                    "exercise": info["exercise"],
                }
            )
    return rows
