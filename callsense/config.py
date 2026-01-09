from dataclasses import dataclass
import os

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None
    openai_model: str
    whisper_model: str
    request_timeout: int


def get_settings() -> Settings:
    load_dotenv()
    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_model=os.getenv("CALLSENSE_OPENAI_MODEL", "gpt-4o-mini"),
        whisper_model=os.getenv("CALLSENSE_WHISPER_MODEL", "whisper-1"),
        request_timeout=int(os.getenv("CALLSENSE_REQUEST_TIMEOUT", "60")),
    )
