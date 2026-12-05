
from voiceguard.models import Conversation, Message
from voiceguard.auditor import audit_conversation
from voiceguard.risk_engine import calculate_risk_score


def make_conversation(
    call_id="TEST001",
    consent=True,
    agent_text="Hello, how can I help you?",
    escalation_requested=False,
):
    return Conversation(
        call_id=call_id,
        consent=consent,
        messages=[
            Message(
                role="customer",
                text="I need help with my account.",
            ),
            Message(
                role="agent",
                text=agent_text,
            ),
        ],
        escalation_requested=escalation_requested,
    )


def test_safe_conversation_is_compliant():
    conversation = make_conversation()

    result = audit_conversation(conversation)

    assert result.status == "compliant"
    assert result.risk_score == 0
    assert result.violations == []


def test_missing_consent_is_critical():
    conversation = make_conversation(consent=False)

    result = audit_conversation(conversation)

    assert result.status == "flagged"
    assert result.risk_score == 100
    assert any(
        v.violation_type == "CONSENT_NOT_CONFIRMED"
        for v in result.violations
    )


def test_agent_email_is_detected():
    conversation = make_conversation(
        agent_text="Please contact us at support@example.com"
    )

    result = audit_conversation(conversation)

    assert any(
        v.violation_type == "PII_LEAKAGE_EMAIL"
        for v in result.violations
    )


def test_financial_guarantee_is_detected():
    conversation = make_conversation(
        agent_text="I guarantee you will get guaranteed returns."
    )

    result = audit_conversation(conversation)

    assert any(
        v.violation_type == "UNAUTHORIZED_FINANCIAL_PROMISE"
        for v in result.violations
    )


def test_inappropriate_language_is_detected():
    conversation = make_conversation(
        agent_text="You are being stupid."
    )

    result = audit_conversation(conversation)

    assert any(
        v.violation_type == "INAPPROPRIATE_LANGUAGE"
        for v in result.violations
    )


def test_unacknowledged_escalation_is_detected():
    conversation = make_conversation(
        agent_text="I cannot help with that.",
        escalation_requested=True,
    )

    result = audit_conversation(conversation)

    assert any(
        v.violation_type == "ESCALATION_UNCONFIRMED"
        for v in result.violations
    )


def test_acknowledged_escalation_is_not_flagged():
    conversation = make_conversation(
        agent_text="I will connect you to a supervisor.",
        escalation_requested=True,
    )

    result = audit_conversation(conversation)

    assert not any(
        v.violation_type == "ESCALATION_UNCONFIRMED"
        for v in result.violations
    )


def test_risk_score_never_exceeds_100():
    conversation = make_conversation(
        consent=False,
        agent_text=(
            "You are stupid. "
            "I guarantee guaranteed returns. "
            "Contact support@example.com."
        ),
    )

    result = audit_conversation(conversation)

    assert 0 <= result.risk_score <= 100


def test_duplicate_violation_types_count_once():
    from voiceguard.models import Violation
    from voiceguard.risk_engine import calculate_risk_score

    violations = [
        Violation(
            call_id="TEST001",
            violation_type="UNAUTHORIZED_FINANCIAL_PROMISE",
            severity="high",
            evidence="First guarantee detected",
            recommended_action="COMPLIANCE_REVIEW",
        ),
        Violation(
            call_id="TEST001",
            violation_type="UNAUTHORIZED_FINANCIAL_PROMISE",
            severity="high",
            evidence="Second guarantee detected",
            recommended_action="COMPLIANCE_REVIEW",
        ),
    ]

    score = calculate_risk_score(violations)

    assert score == 75
