import uuid
from callsense.models.schemas import CallIntakeOutput
from callsense.utils.audit import add_audit_event


def run_call_intake(state):
    call_id = state.get("call_id") or str(uuid.uuid4())
    audio_path = state.get("audio_path")
    transcript_text = state.get("transcript_text")
    input_type = "audio" if audio_path else "text"
    language_hint = state.get("language_hint")

    output = CallIntakeOutput(
        call_id=call_id,
        input_type=input_type,
        language_hint=language_hint,
        transcript_text=transcript_text,
    )

    update = output.model_dump()
    update.update(
        add_audit_event(
            state,
            agent="call_intake",
            status="completed",
            details="Normalized input and initialized state.",
            output=update,
        )
    )
    return update
