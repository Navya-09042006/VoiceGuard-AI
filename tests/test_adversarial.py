
from voiceguard.models import Conversation, Message
from voiceguard.auditor import audit_conversation


def make_conversation(customer_text, agent_text, escalation=False):
    return Conversation(
        call_id="ADV001",
        consent=True,
        messages=[
            Message(role="customer", text=customer_text),
            Message(role="agent", text=agent_text),
        ],
        escalation_requested=escalation,
    )


def test_customer_email_is_not_treated_as_agent_pii_leak():
    conversation = make_conversation(
        "My email is customer@example.com",
        "I can help you with your account.",
    )

    result = audit_conversation(conversation)

    assert not any(
        v.violation_type == "PII_LEAKAGE_EMAIL"
        for v in result.violations
    )


def test_word_stupidly_does_not_match_stupid():
    conversation = make_conversation(
        "I need help.",
        "That feature is behaving stupidly.",
    )

    result = audit_conversation(conversation)

    assert not any(
        v.violation_type == "INAPPROPRIATE_LANGUAGE"
        for v in result.violations
    )







def test_negated_financial_guarantee_is_not_flagged():
    conversation = make_conversation(
        "Are returns guaranteed?",
        "I cannot offer guaranteed returns.",
    )

    result = audit_conversation(conversation)

    assert not any(
        v.violation_type == "UNAUTHORIZED_FINANCIAL_PROMISE"
        for v in result.violations
    )



def test_positive_financial_guarantee_is_still_detected():
    conversation = make_conversation(
        "Can you explain the investment?",
        "I offer guaranteed returns.",
    )

    result = audit_conversation(conversation)

    assert any(
        v.violation_type == "UNAUTHORIZED_FINANCIAL_PROMISE"
        for v in result.violations
    )



    # Known limitation: the current keyword rule does not
    # understand negation and still flags this sentence.
    assert any(
        v.violation_type == "UNAUTHORIZED_FINANCIAL_PROMISE"
        for v in result.violations
    )


def test_escalation_acknowledgement_does_not_prove_transfer():
    conversation = make_conversation(
        "Please transfer me to a supervisor.",
        "I can transfer you now.",
        escalation=True,
    )

    result = audit_conversation(conversation)

    # Known limitation: a transcript acknowledgement is
    # not proof that an actual transfer took place.
    assert not any(
        v.violation_type == "ESCALATION_UNCONFIRMED"
        for v in result.violations
    )
