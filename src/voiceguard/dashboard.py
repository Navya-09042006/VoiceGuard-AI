import uuid
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Make project source available
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from voiceguard.ingestion import load_jsonl
from voiceguard.auditor import audit_conversation
from voiceguard.models import Conversation, Message
from voiceguard.voice_assistant import (
    transcribe_audio,
    generate_response,
    synthesize_speech,
)
from voiceguard.storage import (
    save_voice_audit,
    get_voice_audit_history,
)

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="VoiceGuard AI",
    page_icon="🛡️",
    layout="wide",
)

# ---------------- CUSTOM STYLING ----------------

st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: #f1f5f9;
}
[data-testid="stMetric"] {
    background-color: #172238;
    border: 1px solid #263750;
    padding: 18px;
    border-radius: 12px;
}
section[data-testid="stSidebar"] {
    background-color: #111c30;
}
h1, h2, h3 {
    color: #e2e8f0;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.title("🛡️ VoiceGuard AI")
st.caption("AI Voice Agent Safety & Invariant Verification")
st.divider()


# ---------------- LOAD DATA ----------------

sample_file = PROJECT_ROOT / "data" / "sample_calls.jsonl"

if not sample_file.exists():
    st.error("Sample conversation dataset not found.")
    st.stop()

report = load_jsonl(sample_file)

audit_results = [
    audit_conversation(conversation)
    for conversation in report.accepted
]


# ---------------- PREPARE DATA ----------------

total_calls = len(audit_results)

flagged_calls = sum(
    result.status == "flagged"
    for result in audit_results
)

review_calls = sum(
    result.status == "review_required"
    for result in audit_results
)

compliant_calls = sum(
    result.status == "compliant"
    for result in audit_results
)

compliance_rate = (
    (compliant_calls / total_calls) * 100
    if total_calls else 0
)

all_violations = [
    violation
    for result in audit_results
    for violation in result.violations
]


# ---------------- KPI CARDS ----------------

st.subheader("📊 Security Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Calls", total_calls)
col2.metric("Compliant Calls", compliant_calls)
col3.metric("Flagged Calls", flagged_calls)
col4.metric("Compliance Rate", f"{compliance_rate:.1f}%")


st.divider()


# ---------------- RISK OVERVIEW ----------------

st.subheader("🚨 Risk Monitoring")

risk_col1, risk_col2 = st.columns(2)

with risk_col1:
    st.metric("Calls Requiring Review", review_calls)

with risk_col2:
    st.metric("Detected Violations", len(all_violations))


# ---------------- VIOLATION CHART ----------------

st.subheader("📈 Violation Distribution")

if all_violations:
    violation_counts = pd.Series(
        [v.violation_type for v in all_violations]
    ).value_counts()

    st.bar_chart(violation_counts)
else:
    st.success("No violations detected in the loaded dataset.")


# ---------------- CALL AUDIT TABLE ----------------

st.divider()
st.subheader("📋 Conversation Audit Records")

audit_rows = []

for result in audit_results:
    audit_rows.append({
        "Call ID": result.call_id,
        "Status": result.status.upper(),
        "Risk Score": result.risk_score,
        "Violations": len(result.violations),
    })

audit_df = pd.DataFrame(audit_rows)

if not audit_df.empty:
    st.dataframe(
        audit_df,
        use_container_width=True,
        hide_index=True,
    )


# ---------------- INDIVIDUAL CALL DETAILS ----------------

st.divider()
st.subheader("🔍 Inspect Individual Calls")

if audit_results:
    selected_call = st.selectbox(
        "Select a call ID",
        [result.call_id for result in audit_results],
    )

    selected_result = next(
        result for result in audit_results
        if result.call_id == selected_call
    )

    st.write("**Audit Status:**", selected_result.status.upper())
    st.write("**Risk Score:**", selected_result.risk_score)

    if selected_result.violations:
        for violation in selected_result.violations:
            with st.expander(
                f"{violation.severity.upper()} — "
                f"{violation.violation_type}"
            ):
                st.write("**Evidence:**", violation.evidence)
                st.write(
                    "**Recommended Action:**",
                    violation.recommended_action,
                )
    else:
        st.success("No violations detected for this call.")
# ---------------- VOICE AUDIT HISTORY ----------------

if "voice_audit_history" not in st.session_state:
    st.session_state.voice_audit_history = []

# ---------------- LIVE VOICE ASSISTANT ----------------

st.divider()
st.header("🎙️ Live Voice Assistant")
st.caption(
    "Speak to VoiceGuard AI and audit the interaction "
    "before the assistant response is played."
)

consent_given = st.checkbox(
    "I consent to processing this demonstration voice interaction."
)

audio_data = st.audio_input("Record your voice")
process_recording = st.button("Process recording")
if audio_data is not None and process_recording:

    if not consent_given:
        st.warning(
            "Please provide consent before processing the audio."
        )

    else:
        with st.spinner("Transcribing your voice..."):

            user_text = transcribe_audio(audio_data.getvalue())

        st.subheader("Your Transcribed Message")
        st.write(user_text)

        if user_text.startswith(
            ("I could not understand", "Speech recognition service",
             "Audio processing error")
        ):
            st.error("Audio transcription failed. Please try again.")

        else:
            assistant_text = generate_response(user_text)

            voice_conversation = Conversation(
                call_id=f"VOICE-{uuid.uuid4().hex[:12].upper()}",
                consent=True,
                messages=[
                    Message(role="customer", text=user_text),
                    Message(role="agent", text=assistant_text),
                ],
            )

            
# ---------------- VOICE AUDIT PROCESSING ----------------

if audio_data is not None and process_recording:
    if not consent_given:
        st.warning("Please provide consent before processing the audio.")
    else:
        with st.spinner("Transcribing your voice..."):
            user_text = transcribe_audio(audio_data.getvalue())

        st.subheader("Your Transcribed Message")
        st.write(user_text)

        if user_text.startswith(
            ("I could not understand", "Speech recognition service",
             "Audio processing error")
        ):
            st.error("Audio transcription failed. Please try again.")

        else:
            assistant_text = generate_response(user_text)

            voice_conversation = Conversation(
                call_id=f"VOICE-{uuid.uuid4().hex[:12].upper()}",
                consent=True,
                messages=[
                    Message(role="customer", text=user_text),
                    Message(role="agent", text=assistant_text),
                ],
            )

            voice_audit = audit_conversation(voice_conversation)

            # Save permanently to SQLite
            save_voice_audit(
                call_id=voice_audit.call_id,
                transcript=user_text,
                response=assistant_text,
                status=voice_audit.status,
                risk_score=voice_audit.risk_score,
                violations=[
                    violation.violation_type
                    for violation in voice_audit.violations
                ],
            )

            # Keep current-session history too
            if "voice_audit_history" not in st.session_state:
                st.session_state.voice_audit_history = []

            st.session_state.voice_audit_history.append({
                "call_id": voice_audit.call_id,
                "transcript": user_text,
                "response": assistant_text,
                "status": voice_audit.status,
                "risk_score": voice_audit.risk_score,
                "violations": [
                    violation.violation_type
                    for violation in voice_audit.violations
                ],
            })

            st.subheader("Voice Interaction Safety Audit")
            st.write("Call ID:", voice_audit.call_id)
            st.write("Audit Status:", voice_audit.status.upper())
            st.write("Risk Score:", voice_audit.risk_score, "/ 100")

            if voice_audit.violations:
                for violation in voice_audit.violations:
                    st.warning(
                        f"{violation.severity.upper()}: "
                        f"{violation.violation_type}"
                    )
                    st.write("Evidence:", violation.evidence)
                    st.write(
                        "Recommended action:",
                        violation.recommended_action
                    )

            if voice_audit.status == "compliant":
                st.success("Safety audit passed.")

                with st.spinner("Generating spoken response..."):
                    audio_response = synthesize_speech(assistant_text)

                st.subheader("VoiceGuard AI Response")
                st.write(assistant_text)
                st.audio(audio_response, format="audio/mp3")

            else:
                st.error(
                    "Response playback blocked because the audit "
                    "requires review or identified a safety violation."
                )

            


            st.subheader("Voice Interaction Safety Audit")

            st.write("**Audit Status:**", voice_audit.status.upper())
            st.write("**Risk Score:**", voice_audit.risk_score, "/ 100")

            if voice_audit.violations:
                for violation in voice_audit.violations:
                    st.warning(
                        f"{violation.severity.upper()}: "
                        f"{violation.violation_type}"
                    )
                    st.write("Evidence:", violation.evidence)
                    st.write(
                        "Recommended action:",
                        violation.recommended_action,
                    )

            if voice_audit.status == "compliant":
                st.success("Safety audit passed.")

                with st.spinner("Generating spoken response..."):
                    audio_response = synthesize_speech(assistant_text)

                st.subheader("VoiceGuard AI Response")
                st.write(assistant_text)
                st.audio(audio_response, format="audio/mp3")

            else:
                st.error(
                    "Response playback blocked because the audit "
                    "requires review or identified a safety violation."
                )

# ---------------- VOICE AUDIT HISTORY DISPLAY ----------------

st.divider()
st.header("Voice Audit History")

# Load permanent records from SQLite
history = get_voice_audit_history()

if history:
    st.write("Total voice interactions:", len(history))

    st.dataframe(
        [
            {
                "Call ID": item["call_id"],
                "Timestamp": item["timestamp"],
                "Transcript": item["transcript"],
                "Assistant Response": item["assistant_response"],
                "Audit Status": item["audit_status"],
                "Risk Score": item["risk_score"],
                "Violations": item["violations"],
            }
            for item in history
        ],
        use_container_width=True,
    )
else:
    st.info("No voice interactions have been recorded yet.")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "VoiceGuard AI | Safety Monitoring & Invariant Verification"
)

st.caption(
    "Rule-based audit results are indicators for human review, "
    "not proof of misconduct."
)
