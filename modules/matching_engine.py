from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from config.settings import WEIGHTS, ALGORITHM_VERSION
from modules.skill_extractor import extract_skills, canonicalize
from modules.resume_analyzer import ACTION
from utils.scoring import weighted_score


def contextual_skills(text: str) -> dict:
    """Require an action and a six-word statement, rather than a bare skills list."""
    return extract_skills(
        "\n".join(line for line in text.splitlines() if ACTION.search(line) and len(line.split()) >= 6)
    )


def technical_similarity(resume_skills: set[str], job_skills: set[str]) -> float | None:
    if not job_skills:
        return None
    if not resume_skills:
        return 0.0

    # Atomic canonical tokens preserve C++, C#, SQL joins; unique tokens curb repetition gaming.
    def tokens(skills):
        return " ".join(s.lower().replace(" ", "_") for s in sorted(skills))

    matrix = TfidfVectorizer(tokenizer=str.split, token_pattern=None, lowercase=False).fit_transform(
        [tokens(resume_skills), tokens(job_skills)]
    )
    return float(cosine_similarity(matrix[0], matrix[1])[0, 0].clip(0, 1))


def match_resume(resume: dict, job: dict, weights: dict | None = None) -> dict:
    required, preferred = set(canonicalize(job["required"])), set(canonicalize(job["preferred"]))
    preferred -= required
    target = required | preferred
    present = set(resume["skills"])
    project_evidence = contextual_skills(resume["projects"])
    contextual = contextual_skills(resume["projects"] + "\n" + resume["experience"])
    education = None
    if job["degrees"]:
        # Alternatives are accepted; a higher degree satisfies a lower minimum.
        rank = {"diploma": 1, "bachelor": 2, "master": 3, "doctorate": 4}
        education = float(
            max((rank[d] for d in resume["degrees"]), default=0) >= min(rank[d] for d in job["degrees"])
        )
    components = {
        "required": len(required & present) / len(required) if required else None,
        "preferred": len(preferred & present) / len(preferred) if preferred else None,
        "similarity": technical_similarity(present, target),
        "projects": len(target & set(project_evidence)) / len(target) if target else None,
        "education": education,
    }
    score, normalized = weighted_score(components, WEIGHTS if weights is None else weights)
    reasons = {
        "required": f"{len(required & present)} of {len(required)} required skills mentioned."
        if required
        else "No required skills identified; component unavailable.",
        "preferred": f"{len(preferred & present)} of {len(preferred)} preferred skills mentioned."
        if preferred
        else "No preferred skills identified; component unavailable.",
        "similarity": "Cosine similarity of TF-IDF vectors over deduplicated canonical technical tokens only."
        if target
        else "No technical target tokens; component unavailable.",
        "projects": f"{len(target & set(project_evidence))} of {len(target)} target skills appear in action-based project statements."
        if target
        else "No target skills; component unavailable.",
        "education": "Degree level evidence compared with the minimum stated level; institution and grades are excluded."
        if education is not None
        else "No degree level specified; component unavailable.",
    }
    return {
        "score": score,
        "components": components,
        "effective_weights": normalized,
        "configured_weights": dict(WEIGHTS if weights is None else weights),
        "required_matched": sorted(required & present),
        "required_missing": sorted(required - present),
        "preferred_matched": sorted(preferred & present),
        "preferred_missing": sorted(preferred - present),
        "demonstrated": sorted(target & set(contextual)),
        "partial": sorted((target & present) - set(contextual)),
        "project_skills": sorted(target & set(project_evidence)),
        "evidence": {s: resume["skills"][s] for s in sorted(target & present)},
        "reasons": reasons,
        "role_keyword_coverage": len(target & present) / len(target) if target else None,
        "algorithm_version": ALGORITHM_VERSION,
        "limited": not required or len(target) < 3,
        "disclaimer": "Compatibility measures resume evidence, not ability or probability of being hired. Missing evidence does not prove a missing skill.",
    }


def compare_jobs(resume: dict, jobs: list[dict], weights: dict | None = None) -> list[dict]:
    results = [{"job": job, "result": match_resume(resume, job, weights)} for job in jobs]
    results.sort(
        key=lambda row: row["result"]["score"] if row["result"]["score"] is not None else -1, reverse=True
    )
    for index, row in enumerate(results, 1):
        row["priority"] = index if row["result"]["score"] is not None else None
    return results
