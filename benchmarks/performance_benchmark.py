
import time
import statistics
from voiceguard.models import Conversation, Message
from voiceguard.auditor import audit_conversation

TOTAL_CALLS = 10000

conversation = Conversation(
    call_id="PERF-TEST",
    consent=True,
    messages=[
        Message(role="customer", text="Hello, I need help."),
        Message(role="agent", text="Hello! How can I help you today?"),
    ],
)

# Warm-up
for _ in range(100):
    audit_conversation(conversation)

# Measure audit latency
latencies = []

start_time = time.perf_counter()

for i in range(TOTAL_CALLS):
    test_conversation = conversation.model_copy(
        update={"call_id": f"PERF-{i}"}
    )

    call_start = time.perf_counter()
    audit_conversation(test_conversation)
    latencies.append(time.perf_counter() - call_start)

total_time = time.perf_counter() - start_time

latencies_ms = [value * 1000 for value in latencies]

average_latency = statistics.mean(latencies_ms)
p95_latency = statistics.quantiles(
    latencies_ms, n=100
)[94]

throughput = TOTAL_CALLS / total_time

print("\nVOICEGUARD AI - PERFORMANCE BENCHMARK")
print("=" * 45)
print(f"Total audited calls : {TOTAL_CALLS}")
print(f"Total elapsed time  : {total_time:.3f} seconds")
print(f"Average latency     : {average_latency:.4f} ms")
print(f"P95 latency         : {p95_latency:.4f} ms")
print(f"Measured throughput : {throughput:.2f} calls/second")
print(f"Target daily volume : 100,000 calls")
print(
    f"Estimated audit time for 100,000 calls: "
    f"{100000 / throughput:.2f} seconds"
)
print("\nNote: Single-process local benchmark.")
print("This does not establish production concurrency capacity.")
