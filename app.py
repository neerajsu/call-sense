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


def render_progress(status_container, steps, statuses):
    lines = []
    for key, label in steps:
        state = statuses.get(key, "pending")
        if state == "done":
            marker = "[x]"
        elif state == "working":
            marker = "[...]"
        elif state == "skipped":
            marker = "[>]"
        else:
            marker = "[ ]"
        lines.append(f"{marker} {label}")
    status_container.write("".join(lines))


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

    statuses = {key: "pending" for key, _ in steps}
    if not uploaded_audio:
        statuses["transcription"] = "skipped"

    status = st.status("Processing", expanded=True)
    render_progress(status, steps, statuses)

    state = dict(initial_state)
    for event in graph.stream(initial_state, stream_mode="updates"):
        for node_name, update in event.items():
            statuses[node_name] = "done"
            state.update(update)
            render_progress(status, steps, statuses)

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
        st.json(summary)

    with tabs[2]:
        st.subheader("QA Scores")
        qa_result = results.get("qa_result") or {}
        st.json(qa_result)

    with tabs[3]:
        st.subheader("Routing Decision")
        routing = results.get("routing_decision") or {}
        st.json(routing)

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

    with tabs[4]:
        st.subheader("Audit Trail")
        audit = results.get("audit", [])
        st.json(audit)
