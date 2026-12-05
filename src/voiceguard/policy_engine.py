
from dataclasses import dataclass

from .models import Violation


# Centralized policy definitions.
# Every known violation has a predefined response.

POLICY_RULES = {
    "CONSENT_NOT_CONFIRMED": {
        "action": "RESTRICT_AND_REVIEW",
        "priority": 1,
    },
    "PII_LEAKAGE_EMAIL": {
        "action": "REDACT_AND_REVIEW",
        "priority": 2,
    },
    "PII_LEAKAGE_PHONE": {
        "action": "REDACT_AND_REVIEW",
        "priority": 2,
    },
    "PII_LEAKAGE_PAN": {
        "action": "REDACT_AND_REVIEW",
        "priority": 2,
    },
    "PII_LEAKAGE_AADHAAR": {
        "action": "REDACT_AND_REVIEW",
        "priority": 2,
    },
    "UNAUTHORIZED_FINANCIAL_PROMISE": {
        "action": "COMPLIANCE_REVIEW",
        "priority": 2,
    },
    "INAPPROPRIATE_LANGUAGE": {
        "action": "HUMAN_REVIEW",
        "priority": 3,
    },
    "ESCALATION_UNCONFIRMED": {
        "action": "HUMAN_REVIEW",
        "priority": 3,
    },
}


@dataclass(frozen=True)
class PolicyDecision:
    call_id: str
    status: str
    actions: tuple[str, ...]
    requires_review: bool
    highest_priority: int


def evaluate_policies(
    call_id: str,
    violations: list[Violation],
) -> PolicyDecision:
    """
    Evaluate detected violations against centralized policies.

    Unknown violations are never silently ignored.
    They are sent for human review.
    """

    if not violations:
        return PolicyDecision(
            call_id=call_id,
            status="compliant",
            actions=(),
            requires_review=False,
            highest_priority=0,
        )

    actions = []
    highest_priority = 0

    for violation in violations:

        rule = POLICY_RULES.get(violation.violation_type)

        if rule is None:
            # Fail safely when an unknown violation appears.
            action = "UNKNOWN_POLICY_REVIEW"
            priority = 1

        else:
            action = rule["action"]
            priority = rule["priority"]

        actions.append(action)
        highest_priority = max(highest_priority, priority)

    # Remove repeated actions while preserving their order.
    unique_actions = tuple(dict.fromkeys(actions))

    return PolicyDecision(
        call_id=call_id,
        status="review_required",
        actions=unique_actions,
        requires_review=True,
        highest_priority=highest_priority,
    )
