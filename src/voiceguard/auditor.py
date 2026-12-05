
from .models import Conversation, AuditResult
from .detectors import detect_all
from .policy_engine import evaluate_policies
from .risk_engine import calculate_risk_score


def audit_conversation(conversation: Conversation) -> AuditResult:
    """
    Run all safety detectors, evaluate policy rules,
    calculate risk, and produce a structured audit result.
    """

    # 1. Detect potential safety violations
    violations = detect_all(conversation)

    # 2. Evaluate policy rules
    policy_decision = evaluate_policies(
        conversation.call_id,
        violations
    )

    # 3. Calculate risk score
    risk_score = calculate_risk_score(violations)

    # 4. Determine final audit status
    if not violations:
        status = "compliant"
    elif risk_score >= 75:
        status = "flagged"
    else:
        status = "review_required"

    # 5. Return structured audit result
    return AuditResult(
        call_id=conversation.call_id,
        status=status,
        risk_score=risk_score,
        violations=violations
    )
