from typing import Any, Dict
from langchain_core.prompts import ChatPromptTemplate
from callsense.llm.factory import get_llm
from callsense.models.schemas import QAResult
from callsense.utils.audit import add_audit_event


def run_qa_scoring(state):
    transcript = state.get("transcript") or state.get("transcript_text")
    if not transcript:
        raise ValueError("Transcript is required for QA scoring.")

    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a QA scoring agent. Score the call using the rubric.",
            ),
            (
                "human",
                "Transcript: {transcript}"
                "Score empathy, professionalism, clarity, resolution, compliance (1-5). "
                "Provide strengths, improvement_areas, compliance_flags, evidence_quotes.",
            ),
        ]
    )
    chain = prompt | llm.with_structured_output(QAResult)
    result = chain.invoke({"transcript": transcript})
    qa_result = QAResult.model_validate(result)

    update: Dict[str, Any] = {"qa_result": qa_result.model_dump()}
    update.update(
        add_audit_event(
            state,
            agent="qa_scoring",
            status="completed",
            details="Generated rubric-based QA scores.",
            output=qa_result.model_dump(),
        )
    )
    return update
