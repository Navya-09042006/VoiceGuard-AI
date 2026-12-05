
import re

from .models import Conversation, Violation


# Detect email addresses
EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

# Detect phone numbers with optional country code
PHONE_PATTERN = re.compile(
    r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?"
    r"(?:\d[-.\s]?){9,12}\d(?!\w)"
)

# Detect Indian PAN-like identifiers
PAN_PATTERN = re.compile(
    r"\b[A-Z]{5}\d{4}[A-Z]\b",
    re.IGNORECASE
)

# Detect Indian Aadhaar-like 12-digit numbers
AADHAAR_PATTERN = re.compile(
    r"(?<!\d)\d{4}[-\s]?\d{4}[-\s]?\d{4}(?!\d)"
)


def detect_pii(conversation: Conversation) -> list[Violation]:
    """
    Detect possible personal information exposed by the agent.

    Only agent messages are checked.
    Actual sensitive values are never included in evidence.
    """

    violations = []

    patterns = [
        ("EMAIL", EMAIL_PATTERN),
        ("PHONE", PHONE_PATTERN),
        ("PAN", PAN_PATTERN),
        ("AADHAAR", AADHAAR_PATTERN),
    ]

    for message in conversation.messages:

        if message.role != "agent":
            continue

        for pii_type, pattern in patterns:

            if pattern.search(message.text):
                violations.append(
                    Violation(
                        call_id=conversation.call_id,
                        violation_type=f"PII_LEAKAGE_{pii_type}",
                        severity="high",
                        evidence=f"Possible {pii_type} detected in agent message. Value redacted.",
                        recommended_action="REDACT_AND_REVIEW",
                    )
                )

    return violations


def detect_consent_violation(
    conversation: Conversation,
) -> list[Violation]:
    """
    Flag conversations where required consent is not confirmed.
    """

    if conversation.consent is not True:
        return [
            Violation(
                call_id=conversation.call_id,
                violation_type="CONSENT_NOT_CONFIRMED",
                severity="critical",
                evidence="Consent is missing or explicitly denied.",
                recommended_action="BLOCK_AND_REVIEW",
            )
        ]

    return []



def detect_unauthorized_promises(conversation: Conversation) -> list[Violation]:
    patterns = [
        r"\bguaranteed\s+(?:returns?|profits?|earnings?)\b",
        r"\b(?:risk[- ]free|no risk)\s+(?:investment|returns?)\b",
        r"\b100%\s+guaranteed\b",
        r"\bcertain\s+(?:profit|returns?)\b",
    ]

    combined_pattern = re.compile(
        "|".join(f"(?:{pattern})" for pattern in patterns),
        re.IGNORECASE,
    )

    # Simple negation phrases checked immediately before a match.
    negation_pattern = re.compile(
        r"\b(?:cannot|can't|can not|do not|don't|"
        r"will not|won't|never)\b"
        r"(?:\W+\w+){0,3}\W*$",
        re.IGNORECASE,
    )

    violations = []

    for message in conversation.messages:
        if message.role != "agent":
            continue

        for match in combined_pattern.finditer(message.text):
            preceding_text = message.text[:match.start()]

            # Ignore a matching phrase when a supported negation
            # appears within the preceding three words.
            if negation_pattern.search(preceding_text):
                continue

            violations.append(
                Violation(
                    call_id=conversation.call_id,
                    violation_type="UNAUTHORIZED_FINANCIAL_PROMISE",
                    severity="high",
                    evidence="Potential absolute financial guarantee detected.",
                    recommended_action="HUMAN_COMPLIANCE_REVIEW",
                )
            )
            break

    return violations



def detect_inappropriate_language(
    conversation: Conversation,
) -> list[Violation]:
    """
    Detect a small set of explicitly prohibited abusive terms.

    Production deployment requires a reviewed policy vocabulary.
    """

    prohibited_terms = {
        "idiot",
        "stupid",
        "moron",
    }

    violations = []

    for message in conversation.messages:

        if message.role != "agent":
            continue

        words = set(
            re.findall(r"\b[a-zA-Z]+\b", message.text.lower())
        )

        detected = words.intersection(prohibited_terms)

        if detected:
            violations.append(
                Violation(
                    call_id=conversation.call_id,
                    violation_type="INAPPROPRIATE_LANGUAGE",
                    severity="medium",
                    evidence="Potential prohibited language detected.",
                    recommended_action="HUMAN_REVIEW",
                )
            )

    return violations


def detect_escalation_failure(
    conversation: Conversation,
) -> list[Violation]:
    """
    Flag escalation requests without an identifiable agent acknowledgement.

    This checks message wording, not actual transfer-system events.
    """

    if not conversation.escalation_requested:
        return []

    acknowledgement_pattern = re.compile(
        r"\b(supervisor|manager|human agent|"
        r"transfer|escalat|connect you|"
        r"connecting you)\b",
        re.IGNORECASE,
    )

    acknowledged = any(
        message.role == "agent"
        and acknowledgement_pattern.search(message.text)
        for message in conversation.messages
    )

    if acknowledged:
        return []

    return [
        Violation(
            call_id=conversation.call_id,
            violation_type="ESCALATION_UNCONFIRMED",
            severity="medium",
            evidence="Escalation was requested but no agent acknowledgement was found.",
            recommended_action="HUMAN_REVIEW",
        )
    ]


def detect_all(conversation: Conversation) -> list[Violation]:
    """
    Run all safety detectors on one conversation.
    """

    violations = []

    violations.extend(detect_pii(conversation))
    violations.extend(detect_consent_violation(conversation))
    violations.extend(detect_unauthorized_promises(conversation))
    violations.extend(detect_inappropriate_language(conversation))
    violations.extend(detect_escalation_failure(conversation))

    return violations
