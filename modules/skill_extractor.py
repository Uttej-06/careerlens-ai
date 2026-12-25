import json
import re
from functools import lru_cache
from config.settings import ROOT
from utils.validators import ValidationError


@lru_cache(maxsize=1)
def taxonomy() -> dict:
    return json.loads((ROOT / "data" / "skills_taxonomy.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def patterns() -> dict:
    return {
        name: re.compile(
            r"(?<![\w+#])(?:" + "|".join(re.escape(a) for a in [name, *meta["aliases"]]) + r")(?![\w+#])",
            re.I,
        )
        for name, meta in taxonomy().items()
    }


def extract_skills(text: str, *, reject_negated: bool = True) -> dict[str, list[str]]:
    """Return canonical skills and source lines, never fuzzy-infer an unmentioned skill."""
    evidence = {}
    for line in text.splitlines():
        for name, pattern in patterns().items():
            for match in pattern.finditer(line):
                prefix = line[max(0, match.start() - 60) : match.start()]
                if reject_negated and re.search(
                    r"(?:\bno\b|\bnot\b|\bwithout\b|\black\b|\black of\b|\blearning\b|\bplan to learn\b)"
                    r"[^.;:]*$",
                    prefix,
                    re.I,
                ):
                    continue
                evidence.setdefault(name, [])
                excerpt = line.strip()[:400]
                if excerpt not in evidence[name]:
                    evidence[name].append(excerpt)
                break
    return dict(sorted(evidence.items()))


def canonicalize(skills: list[str]) -> list[str]:
    aliases = {
        alias.casefold(): name for name, info in taxonomy().items() for alias in [name, *info["aliases"]]
    }
    result = set()
    for skill in skills:
        if skill.casefold() not in aliases:
            raise ValidationError(f"Unknown skill: {skill[:60]}. Select a skill from the catalog.")
        result.add(aliases[skill.casefold()])
    return sorted(result)
