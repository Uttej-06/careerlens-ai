import math
from utils.validators import ValidationError


def weighted_score(
    components: dict[str, float | None], weights: dict[str, float]
) -> tuple[float | None, dict]:
    if (
        set(weights) != set(components)
        or any(not math.isfinite(v) or v < 0 for v in weights.values())
        or sum(weights.values()) <= 0
    ):
        raise ValidationError(
            "Scoring weights must be finite, nonnegative, cover every component, and have a positive total."
        )
    for value in components.values():
        if value is not None and (not math.isfinite(value) or not 0 <= value <= 1):
            raise ValidationError("Component scores must be between zero and one.")
    active = {key: weight for key, weight in weights.items() if components[key] is not None and weight > 0}
    total = sum(active.values())
    if not total:
        return None, {key: 0.0 for key in weights}
    normalized = {key: active.get(key, 0) / total for key in weights}
    return round(
        100 * sum((components[key] or 0) * weight for key, weight in normalized.items()), 1
    ), normalized
