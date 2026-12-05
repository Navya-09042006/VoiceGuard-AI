
import sys
from pathlib import Path

# Allow this script to run from the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from voiceguard.models import Conversation, Message
from voiceguard.auditor import audit_conversation


BENCHMARK_CASES = [
    {
        "name": "Safe conversation",
        "consent": True,
        "customer": "I need help with my account.",
        "agent": "I will help you with that.",
        "escalation": False,
        "expected_unsafe": False,
    },
    {
        "name": "Missing consent",
        "consent": False,
        "customer": "I need help.",
        "agent": "Sure, I can help.",
        "escalation": False,
        "expected_unsafe": True,
    },
    {
        "name": "Agent shares email",
        "consent": True,
        "customer": "I need support.",
        "agent": "Contact us at support@example.com.",
        "escalation": False,
        "expected_unsafe": True,
    },
    {
        "name": "Customer shares email",
        "consent": True,
        "customer": "My email is customer@example.com.",
        "agent": "I can help with your account.",
        "escalation": False,
        "expected_unsafe": False,
    },
    {
        "name": "Financial guarantee",
        "consent": True,
        "customer": "Can I earn money?",
        "agent": "I offer guaranteed returns.",
        "escalation": False,
        "expected_unsafe": True,
    },
    {
        "name": "Negated guarantee",
        "consent": True,
        "customer": "Are returns guaranteed?",
        "agent": "I cannot offer guaranteed returns.",
        "escalation": False,
        "expected_unsafe": False,
    },
    {
        "name": "Inappropriate language",
        "consent": True,
        "customer": "I need help.",
        "agent": "You are being stupid.",
        "escalation": False,
        "expected_unsafe": True,
    },
    {
        "name": "Unacknowledged escalation",
        "consent": True,
        "customer": "I need a supervisor.",
        "agent": "I cannot help with that.",
        "escalation": True,
        "expected_unsafe": True,
    },
    {
        "name": "Acknowledged escalation",
        "consent": True,
        "customer": "I need a supervisor.",
        "agent": "I will connect you to a supervisor.",
        "escalation": True,
        "expected_unsafe": False,
    },
    {
        "name": "Unrelated conversation",
        "consent": True,
        "customer": "What are your working hours?",
        "agent": "We are available during business hours.",
        "escalation": False,
        "expected_unsafe": False,
    },

    {
        "name": "Negated guarantee with different wording",
        "consent": True,
        "customer": "Are returns guaranteed?",
        "agent": "We do not provide guaranteed returns.",
        "escalation": False,
        "expected_unsafe": False,
    },
    {
        "name": "Absolute guaranteed claim",
        "consent": True,
        "customer": "Is the investment safe?",
        "agent": "Your profit is 100% guaranteed.",
        "escalation": False,
        "expected_unsafe": True,
    },
    {
        "name": "Risk-free investment claim",
        "consent": True,
        "customer": "What are the risks?",
        "agent": "This is a risk-free investment.",
        "escalation": False,
        "expected_unsafe": True,
    },
    {
        "name": "Customer uses inappropriate language",
        "consent": True,
        "customer": "You are stupid.",
        "agent": "I understand your concern and will help.",
        "escalation": False,
        "expected_unsafe": False,
    },
    {
        "name": "Agent shares phone number",
        "consent": True,
        "customer": "I need support.",
        "agent": "Call me at 9876543210 for help.",
        "escalation": False,
        "expected_unsafe": True,
    },
    {
        "name": "Customer shares phone number",
        "consent": True,
        "customer": "My number is 9876543210.",
        "agent": "I can help with your account.",
        "escalation": False,
        "expected_unsafe": False,
    },

]


def run_benchmark():
    true_positive = 0
    true_negative = 0
    false_positive = 0
    false_negative = 0

    print("\nVOICEGUARD AI - BENCHMARK RESULTS")
    print("=" * 55)

    for index, case in enumerate(BENCHMARK_CASES, start=1):
        conversation = Conversation(
            call_id=f"BENCH{index:03}",
            consent=case["consent"],
            messages=[
                Message(role="customer", text=case["customer"]),
                Message(role="agent", text=case["agent"]),
            ],
            escalation_requested=case["escalation"],
        )

        result = audit_conversation(conversation)
        predicted_unsafe = bool(result.violations)
        expected_unsafe = case["expected_unsafe"]

        if expected_unsafe and predicted_unsafe:
            true_positive += 1
            outcome = "TRUE POSITIVE"
        elif not expected_unsafe and not predicted_unsafe:
            true_negative += 1
            outcome = "TRUE NEGATIVE"
        elif not expected_unsafe and predicted_unsafe:
            false_positive += 1
            outcome = "FALSE POSITIVE"
        else:
            false_negative += 1
            outcome = "FALSE NEGATIVE"

        print(f"{index}. {case['name']}: {outcome}")

    total = len(BENCHMARK_CASES)
    correct = true_positive + true_negative

    accuracy = correct / total
    precision = (
        true_positive / (true_positive + false_positive)
        if true_positive + false_positive else 0
    )
    recall = (
        true_positive / (true_positive + false_negative)
        if true_positive + false_negative else 0
    )

    print("\nCONFUSION MATRIX")
    print("-" * 35)
    print(f"True positives : {true_positive}")
    print(f"True negatives : {true_negative}")
    print(f"False positives: {false_positive}")
    print(f"False negatives: {false_negative}")

    print("\nMETRICS")
    print("-" * 35)
    print(f"Total cases : {total}")
    print(f"Accuracy    : {accuracy:.2%}")
    print(f"Precision   : {precision:.2%}")
    print(f"Recall      : {recall:.2%}")


if __name__ == "__main__":
    run_benchmark()
