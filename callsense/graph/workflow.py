from typing import Optional, TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END

from callsense.agents.intake import run_call_intake
from callsense.agents.transcription import run_transcription
from callsense.agents.summarization import run_summarization
from callsense.agents.qa import run_qa_scoring
from callsense.agents.routing import run_routing


class CallState(TypedDict, total=False):
    call_id: str
    input_type: str
    language_hint: Optional[str]
    transcript_text: Optional[str]
    audio_path: Optional[str]
    transcript: Optional[str]
    transcription: Optional[Dict[str, Any]]
    summary: Optional[Dict[str, Any]]
    qa_result: Optional[Dict[str, Any]]
    routing_decision: Optional[Dict[str, Any]]
    audit: List[Dict[str, Any]]


def should_transcribe(state: CallState) -> str:
    return "transcription" if state.get("input_type") == "audio" else "summarization"


def build_graph():
    graph = StateGraph(CallState)
    graph.add_node("call_intake", run_call_intake)
    graph.add_node("transcription", run_transcription)
    graph.add_node("summarization", run_summarization)
    graph.add_node("qa_scoring", run_qa_scoring)
    graph.add_node("routing", run_routing)

    graph.set_entry_point("call_intake")
    graph.add_conditional_edges(
        "call_intake",
        should_transcribe,
        {
            "transcription": "transcription",
            "summarization": "summarization",
        },
    )
    graph.add_edge("transcription", "summarization")
    graph.add_edge("summarization", "qa_scoring")
    graph.add_edge("qa_scoring", "routing")
    graph.add_edge("routing", END)
    return graph.compile()
