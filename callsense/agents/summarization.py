from typing import Any, Dict
from langchain_core.prompts import ChatPromptTemplate
from callsense.llm.factory import get_llm
from callsense.models.schemas import CallSummary
from callsense.utils.audit import add_audit_event


def run_summarization(state):
    transcript = state.get("transcript") or state.get("transcript_text")
    if not transcript:
        raise ValueError("Transcript is required for summarization.")

    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a call summarization agent. Return a concise, structured summary.",
            ),
            (
                "human",
                "Transcript: {transcript}"
                "Provide call_purpose, customer_issue, agent_actions, "
                "resolution_status (resolved|unresolved|partial), "
                "overall_sentiment (positive|neutral|negative), and key_quotes.",
            ),
        ]
    )

    chain = prompt | llm.with_structured_output(CallSummary)
    result = chain.invoke({"transcript": transcript})
    summary = CallSummary.model_validate(result)

    update: Dict[str, Any] = {"summary": summary.model_dump()}
    update.update(
        add_audit_event(
            state,
            agent="summarization",
            status="completed",
            details="Generated structured call summary.",
            output=summary.model_dump(),
        )
    )
    return update
