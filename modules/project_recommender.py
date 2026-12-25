from modules.skill_extractor import extract_skills, taxonomy

CATALOG = [
    {
        "title": "Campus service request API",
        "skills": {"REST APIs", "FastAPI", "Flask", "Django", "Testing", "Python", "Spring Boot", "Java"},
        "problem": "Let students submit and track campus maintenance requests.",
        "stack": ["Python", "FastAPI", "SQLite", "pytest"],
        "features": [
            "Validated request endpoints",
            "Status transitions and pagination",
            "Integration tests and API documentation",
        ],
        "difficulty": "Intermediate",
    },
    {
        "title": "Library lending analytics",
        "skills": {
            "SQL",
            "SQL joins",
            "DBMS",
            "PostgreSQL",
            "MySQL",
            "SQLite",
            "Pandas",
            "Excel",
            "Power BI",
            "Tableau",
            "Statistics",
        },
        "problem": "Identify overdue loans and popular categories using synthetic library records.",
        "stack": ["SQL", "SQLite", "Pandas", "Streamlit"],
        "features": [
            "Normalized relational schema",
            "Joins and aggregation queries",
            "Explain query plans and data-quality checks",
        ],
        "difficulty": "Beginner–Intermediate",
    },
    {
        "title": "Process scheduling simulator",
        "skills": {"Operating Systems", "C", "C++", "Linux", "Algorithms"},
        "problem": "Compare how scheduling policies affect wait time for synthetic processes.",
        "stack": ["C++", "Python", "pytest"],
        "features": [
            "FCFS, round robin and shortest job first",
            "Deterministic workload fixtures",
            "Waiting-time and fairness comparison",
        ],
        "difficulty": "Intermediate",
    },
    {
        "title": "Campus route explorer",
        "skills": {"Graph algorithms", "Data structures", "Algorithms", "JavaScript", "React", "TypeScript"},
        "problem": "Find accessible routes through a fictional campus graph.",
        "stack": ["Python", "Streamlit"],
        "features": [
            "BFS and Dijkstra implementations",
            "Disconnected graph handling",
            "Algorithm complexity discussion",
        ],
        "difficulty": "Intermediate",
    },
    {
        "title": "Support ticket topic classifier",
        "skills": {"Machine Learning", "NLP", "Scikit-learn", "NumPy", "TensorFlow", "PyTorch", "R"},
        "problem": "Route synthetic support tickets into topics and measure baseline errors.",
        "stack": ["Python", "Scikit-learn", "Pandas"],
        "features": [
            "Train/validation/test split",
            "TF-IDF baseline and confusion matrix",
            "Leakage checks and error analysis",
        ],
        "difficulty": "Intermediate",
    },
    {
        "title": "Reliable deployment lab",
        "skills": {
            "Docker",
            "Git",
            "CI/CD",
            "AWS",
            "Computer Networks",
            "System design",
            "Redis",
            "Go",
            "Node.js",
            "MongoDB",
            "C#",
            "OOP",
            "Streamlit",
        },
        "problem": "Package a small service and demonstrate safe repeatable releases locally.",
        "stack": ["Docker", "Git", "Python"],
        "features": ["Health checks", "Automated checks in CI", "Failure simulation and recovery notes"],
        "difficulty": "Intermediate",
    },
]


def recommend_projects(gaps: list[dict], existing_projects: str) -> list[dict]:
    missing = {g["skill"] for g in gaps if g["priority"] in {"High", "Medium", "Add evidence"}}
    existing = set(extract_skills(existing_projects))
    results = []
    for template in CATALOG:
        targets = missing & template["skills"]
        if not targets:
            continue
        extend = template["title"].casefold() in existing_projects.casefold() or bool(
            existing & template["skills"]
        )
        target_stack = sorted(
            s
            for s in targets
            if taxonomy()[s]["category"]
            in {"Programming languages", "Frameworks", "Databases", "Engineering tools", "Data and ML"}
        )
        results.append(
            {
                **template,
                "skills": sorted(template["skills"]),
                "addresses": sorted(targets),
                "stack": list(dict.fromkeys(target_stack + template["stack"])),
                "concepts": sorted({topic for skill in targets for topic in taxonomy()[skill]["topics"][:2]}),
                "mode": "Extend an existing related project" if extend else "New project option",
                "guidance": "Reuse your related project and add the missing concepts; check for overlap before starting."
                if extend
                else "Use synthetic data and document tests, tradeoffs, and limitations.",
            }
        )
    return sorted(results, key=lambda p: (-len(p["addresses"]), p["title"]))[:3]
