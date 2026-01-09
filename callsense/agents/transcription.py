from openai import OpenAI
from callsense.config import get_settings
from callsense.models.schemas import TranscriptOutput
from callsense.utils.audit import add_audit_event


def run_transcription(state):
    audio_path = state.get("audio_path")
    transcript_text = state.get("transcript_text")
    language_hint = state.get("language_hint")

    if not audio_path:
        if not transcript_text:
            raise ValueError("No audio file or transcript text provided.")
        output = TranscriptOutput(
            transcript=transcript_text,
            speakers_detected=None,
            confidence=1.0,
        )
    else:
        settings = get_settings()
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not set")
        client = OpenAI(api_key=settings.openai_api_key)
        with open(audio_path, "rb") as audio_file:
            request_kwargs = {
                "model": settings.whisper_model,
                "file": audio_file,
                "response_format": "json",
            }
            if language_hint:
                request_kwargs["language"] = language_hint
            response = client.audio.transcriptions.create(**request_kwargs)
        output = TranscriptOutput(
            transcript=response.text,
            speakers_detected=None,
            confidence=0.9,
        )

    update = {
        "transcript": output.transcript,
        "transcription": output.model_dump(),
    }
    update.update(
        add_audit_event(
            state,
            agent="transcription",
            status="completed",
            details="Audio transcribed to text.",
            output=output.model_dump(),
        )
    )
    return update
