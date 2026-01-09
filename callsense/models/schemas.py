from typing import Any, List, Literal, Optional
from pydantic import BaseModel, Field


class CallIntakeOutput(BaseModel):
    call_id: str
    input_type: Literal["audio", "text"]
    language_hint: Optional[str]
    transcript_text: Optional[str]


class TranscriptOutput(BaseModel):
    transcript: str
    speakers_detected: Optional[int]
    confidence: float


class CallSummary(BaseModel):
    call_purpose: str
    customer_issue: str
    agent_actions: List[str]
    resolution_status: Literal["resolved", "unresolved", "partial"]
    overall_sentiment: Literal["positive", "neutral", "negative"]
    key_quotes: List[str]


class QAScores(BaseModel):
    empathy: int = Field(ge=1, le=5)
    professionalism: int = Field(ge=1, le=5)
    clarity: int = Field(ge=1, le=5)
    resolution: int = Field(ge=1, le=5)
    compliance: int = Field(ge=1, le=5)


class QAResult(BaseModel):
    scores: QAScores
    strengths: List[str]
    improvement_areas: List[str]
    compliance_flags: List[str]
    evidence_quotes: List[str]


class RoutingDecision(BaseModel):
    route_to: Literal["close", "callback", "coaching", "escalate"]
    reason: str


class AuditEvent(BaseModel):
    timestamp: str
    agent: str
    status: str
    details: str
    output_summary: Optional[dict[str, Any]]
