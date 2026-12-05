
from .models import Violation


SEVERITY_WEIGHTS = {
    "critical": 100,
    "high": 75,
    "medium": 40,
    "low": 15,
}


def calculate_risk_score(violations: list[Violation]) -> int:
    """
    Calculate a risk score between 0 and 100.

    Each distinct violation type is counted once.
    If the same type appears with different severities,
    its highest severity is used.
    """

    if not violations:
        return 0

    highest_weight_by_type = {}

    for violation in violations:
        weight = SEVERITY_WEIGHTS[violation.severity]

        current_weight = highest_weight_by_type.get(
            violation.violation_type, 0
        )

        highest_weight_by_type[violation.violation_type] = max(
            current_weight, weight
        )

    total_score = sum(highest_weight_by_type.values())

    return min(total_score, 100)
