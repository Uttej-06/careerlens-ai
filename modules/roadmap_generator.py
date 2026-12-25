def generate_roadmap(gaps: list[dict], days: int = 7) -> list[dict]:
    if days not in (7, 30):
        raise ValueError("Choose a 7-day or 30-day roadmap.")
    priority = {"High": 0, "Add evidence": 1, "Medium": 2}
    ordered = sorted(
        (g for g in gaps if g["priority"] in priority), key=lambda g: (priority[g["priority"]], g["skill"])
    )
    if not ordered:
        return []
    # One focus per day; distribute days fairly, and explicitly expose an unselected backlog in UI.
    selected = ordered[:days]
    plan = []
    for day in range(days):
        gap = selected[day % len(selected)]
        cycle = day // len(selected)
        task = (
            f"Review {', '.join(gap['topics'][:2])}; assess what you already know."
            if cycle == 0 and gap["priority"] != "Add evidence"
            else f"{gap['exercise']} Record an honest project bullet and a reproducible example."
        )
        plan.append(
            {
                "day": day + 1,
                "skill": gap["skill"],
                "priority": gap["priority"],
                "task": task,
                "deliverable": "A short explanation, working example, and self-check notes",
                "timebox": "45–90 minutes; adjust to your schedule",
            }
        )
    return plan
