import os
import tempfile
import streamlit as st
from dotenv import load_dotenv

from callsense.graph.workflow import build_graph


st.set_page_config(page_title="CallSense", layout="wide")
load_dotenv()

st.title("CallSense")
st.caption("Agentic AI system for call intelligence, QA, and routing.")

graph = build_graph()


def save_audio(uploaded_file):
    suffix = os.path.splitext(uploaded_file.name)[1] or ".wav"
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    temp_file.write(uploaded_file.getbuffer())
    temp_file.flush()
    return temp_file.name


def get_active_steps(steps, skip_transcription):
    if not skip_transcription:
        return steps
    return [step for step in steps if step[0] != "transcription"]


with st.sidebar:
    st.subheader("Input")
    language_hint = st.text_input("Language hint (optional)", value="")
    st.caption("Provide a language code like 'en' to improve transcription accuracy.")

uploaded_audio = st.file_uploader(
    "Upload call audio", type=["wav", "mp3", "m4a", "mp4", "aac"]
)
transcript_text = st.text_area("Or paste a transcript", height=200)

analyze = st.button("Analyze Call", type="primary")

if analyze:
    if not uploaded_audio and not transcript_text.strip():
        st.error("Please upload audio or paste a transcript.")
        st.stop()

    audio_path = save_audio(uploaded_audio) if uploaded_audio else None

    initial_state = {
        "audio_path": audio_path,
        "transcript_text": transcript_text.strip() or None,
        "language_hint": language_hint.strip() or None,
    }

    steps = [
        ("call_intake", "Call Intake"),
        ("transcription", "Transcription"),
        ("summarization", "Summary"),
        ("qa_scoring", "QA Scoring"),
        ("routing", "Routing"),
    ]

    status = st.status("Processing", expanded=True)
    active_steps = get_active_steps(steps, skip_transcription=not uploaded_audio)
    current_step_slot = status.empty()
    progress_bar = status.progress(0)

    state = dict(initial_state)
    completed_steps = 0
    total_steps = len(active_steps)
    current_step_slot.write(f"Current step: {active_steps[0][1]}")
    for event in graph.stream(initial_state, stream_mode="updates"):
        for node_name, update in event.items():
            state.update(update)
            step_keys = [key for key, _ in active_steps]
            if node_name in step_keys:
                completed_steps += 1
                progress_bar.progress(completed_steps / total_steps)
                if completed_steps < total_steps:
                    next_label = active_steps[completed_steps][1]
                    current_step_slot.write(f"Current step: {next_label}")
                else:
                    current_step_slot.write("Current step: Complete")

    status.update(label="Complete", state="complete")
    st.session_state["results"] = state

results = st.session_state.get("results")
if results:
    tabs = st.tabs(["Transcript", "Summary", "QA Scores", "Routing", "Audit"])

    with tabs[0]:
        st.subheader("Transcript")
        transcript = results.get("transcript") or results.get("transcript_text")
        st.text_area("", value=transcript or "", height=300, disabled=True)

    with tabs[1]:
        st.subheader("Summary")
        summary = results.get("summary") or {}
        st.text_input("Call purpose", value=summary.get("call_purpose", ""), disabled=True)
        st.text_input("Customer issue", value=summary.get("customer_issue", ""), disabled=True)
        st.text_area(
            "Agent actions",
            value="\n".join(summary.get("agent_actions", [])),
            height=120,
            disabled=True,
        )
        st.text_input(
            "Resolution status",
            value=summary.get("resolution_status", ""),
            disabled=True,
        )
        st.text_input(
            "Overall sentiment",
            value=summary.get("overall_sentiment", ""),
            disabled=True,
        )
        st.text_area(
            "Key quotes",
            value="\n".join(summary.get("key_quotes", [])),
            height=140,
            disabled=True,
        )

    with tabs[2]:
        st.subheader("QA Scores")
        qa_result = results.get("qa_result") or {}
        scores = qa_result.get("scores", {})
        st.text_input("Empathy", value=str(scores.get("empathy", "")), disabled=True)
        st.text_input(
            "Professionalism", value=str(scores.get("professionalism", "")), disabled=True
        )
        st.text_input("Clarity", value=str(scores.get("clarity", "")), disabled=True)
        st.text_input(
            "Resolution", value=str(scores.get("resolution", "")), disabled=True
        )
        st.text_input(
            "Compliance", value=str(scores.get("compliance", "")), disabled=True
        )
        st.text_area(
            "Strengths",
            value="\n".join(qa_result.get("strengths", [])),
            height=120,
            disabled=True,
        )
        st.text_area(
            "Improvement areas",
            value="\n".join(qa_result.get("improvement_areas", [])),
            height=120,
            disabled=True,
        )
        st.text_area(
            "Compliance flags",
            value="\n".join(qa_result.get("compliance_flags", [])),
            height=120,
            disabled=True,
        )
        st.text_area(
            "Evidence quotes",
            value="\n".join(qa_result.get("evidence_quotes", [])),
            height=140,
            disabled=True,
        )

    with tabs[3]:
        st.subheader("Routing Decision")
        routing = results.get("routing_decision") or {}
        st.text_input("Route to", value=routing.get("route_to", ""), disabled=True)
        st.text_area(
            "Reason",
            value=routing.get("reason", ""),
            height=120,
            disabled=True,
        )

        st.divider()
        st.subheader("Manual Override")
        override_route = st.selectbox(
            "Override route",
            options=["", "close", "callback", "coaching", "escalate"],
        )
        override_reason = st.text_area("Reason", height=100)
        if st.button("Apply Override"):
            if not override_route or not override_reason.strip():
                st.error("Provide a route and a reason for the override.")
            else:
                audit = results.get("audit", [])
                audit.append(
                    {
                        "timestamp": "manual",
                        "agent": "human_override",
                        "status": "applied",
                        "details": override_reason.strip(),
                        "output_summary": {"route_to": override_route},
                    }
                )
                results["routing_decision"] = {
                    "route_to": override_route,
                    "reason": override_reason.strip(),
                }
                results["audit"] = audit
                st.session_state["results"] = results
                st.success("Override applied.")
                st.rerun()

    with tabs[4]:
        st.subheader("Audit Trail")
        audit = results.get("audit", [])
        st.json(audit)
