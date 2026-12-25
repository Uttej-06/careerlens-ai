"""Reproducible maintainer utility: curated aliases and learning topics, no network."""

import json
from pathlib import Path

GROUPS = {
    "Programming languages": {
        "Python": (["python3"], "collections, functions, exceptions, testing"),
        "Java": ([], "collections, generics, JVM, testing"),
        "JavaScript": (["JS", "ECMAScript"], "closures, promises, async/await, modules"),
        "TypeScript": (["TS"], "types, interfaces, generics, narrowing"),
        "C++": (["cpp"], "STL, RAII, pointers, complexity"),
        "C": ([], "pointers, memory management, compilation"),
        "C#": (["csharp"], "LINQ, collections, async, interfaces"),
        "Go": (["golang"], "goroutines, channels, interfaces"),
        "R": ([], "data frames, vectors, statistical modeling"),
    },
    "Frameworks": {
        "React": (["react.js", "reactjs"], "components, hooks, state, accessibility"),
        "Django": ([], "models, views, migrations, authentication"),
        "Flask": ([], "routes, request validation, application factories"),
        "FastAPI": (["fast api"], "schemas, dependency injection, async endpoints"),
        "Node.js": (["nodejs", "node.js"], "event loop, streams, package management"),
        "Spring Boot": (["springboot"], "dependency injection, controllers, persistence"),
        "Streamlit": ([], "widgets, session state, caching"),
    },
    "Databases": {
        "SQL": (["structured query language"], "SELECT, joins, aggregation, indexes"),
        "SQL joins": (["joins", "sql join"], "inner joins, left joins, null handling"),
        "PostgreSQL": (["postgres"], "schemas, transactions, indexes, query plans"),
        "MySQL": ([], "schema design, indexes, transactions"),
        "SQLite": (["sqlite3"], "constraints, transactions, local persistence"),
        "MongoDB": (["mongo"], "documents, aggregation, indexes"),
        "Redis": ([], "caching, expiry, data structures"),
    },
    "Core CS": {
        "Data structures": (
            ["DSA", "data structures and algorithms"],
            "arrays, linked lists, trees, complexity",
        ),
        "Algorithms": (["algorithm design"], "sorting, searching, complexity, recursion"),
        "Graph algorithms": (["graphs", "graph traversal"], "BFS, DFS, shortest paths, topological sorting"),
        "Operating Systems": (["OS", "operating system"], "processes, threads, scheduling, memory"),
        "Computer Networks": (["networking", "computer networking"], "TCP/IP, DNS, HTTP, routing"),
        "OOP": (
            ["object oriented programming", "object-oriented programming"],
            "encapsulation, inheritance, composition",
        ),
        "DBMS": (
            ["database management systems", "database management system"],
            "normalization, ACID, concurrency",
        ),
        "System design": ([], "capacity, caching, consistency, failure modes"),
    },
    "Engineering tools": {
        "Git": (["version control"], "branches, merge conflicts, review workflows"),
        "Docker": ([], "images, containers, volumes, networking"),
        "Linux": ([], "permissions, shell, processes, logs"),
        "REST APIs": (
            ["REST", "REST API", "RESTful", "RESTful APIs"],
            "HTTP methods, validation, pagination, status codes",
        ),
        "Testing": (
            ["unit testing", "pytest", "JUnit"],
            "unit tests, boundaries, fixtures, integration tests",
        ),
        "CI/CD": (
            ["continuous integration", "continuous delivery"],
            "pipelines, checks, artifacts, deployment",
        ),
        "AWS": (["amazon web services"], "compute, storage, IAM, cost controls"),
    },
    "Data and ML": {
        "Pandas": ([], "data cleaning, joins, groupby, missing values"),
        "NumPy": ([], "arrays, broadcasting, vectorization"),
        "Machine Learning": (["ML"], "splits, baselines, features, evaluation, leakage"),
        "Scikit-learn": (["sklearn", "scikit learn"], "pipelines, preprocessing, cross-validation"),
        "NLP": (["natural language processing"], "tokenization, TF-IDF, retrieval, evaluation"),
        "Statistics": (["statistical analysis"], "distributions, sampling, uncertainty, hypothesis tests"),
        "Excel": (["microsoft excel"], "formulas, pivot tables, data validation"),
        "Power BI": (["powerbi"], "data models, DAX, dashboards"),
        "Tableau": ([], "dimensions, measures, filters, dashboards"),
        "TensorFlow": ([], "tensors, training loops, regularization"),
        "PyTorch": ([], "tensors, autograd, datasets, training loops"),
    },
}

catalog = {
    name: {
        "category": group,
        "aliases": aliases,
        "topics": topics.split(", "),
        "exercise": f"Build a small {name} example covering {topics.split(', ')[0]}; add a boundary-case test and explain the result.",
    }
    for group, items in GROUPS.items()
    for name, (aliases, topics) in items.items()
}
target = Path(__file__).resolve().parents[1] / "data" / "skills_taxonomy.json"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
