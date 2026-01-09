from typing import Any, Dict
from callsense.models.schemas import RoutingDecision
from callsense.utils.audit import add_audit_event


def run_routing(state):
    qa_result = state.get("qa_result") or {}
    summary = state.get("summary") or {}

    scores = qa_result.get("scores", {})
    compliance_flags = qa_result.get("compliance_flags", [])
    resolution_status = summary.get("resolution_status")
    sentiment = summary.get("overall_sentiment")

    if compliance_flags:
        decision = RoutingDecision(
            route_to="escalate",
            reason="Compliance flags detected.",
        )
    elif resolution_status in {"unresolved", "partial"} or sentiment == "negative":
        decision = RoutingDecision(
            route_to="callback",
            reason="Issue unresolved or negative sentiment.",
        )
    else:
        avg_score = 0
        if scores:
            avg_score = sum(scores.values()) / len(scores.values())
        if avg_score and avg_score < 3:
            decision = RoutingDecision(
                route_to="coaching",
                reason="QA scores indicate coaching opportunity.",
            )
        else:
            decision = RoutingDecision(
                route_to="close",
                reason="Call resolved with acceptable QA scores.",
            )

    update: Dict[str, Any] = {"routing_decision": decision.model_dump()}
    update.update(
        add_audit_event(
            state,
            agent="routing",
            status="completed",
            details="Determined operational route.",
            output=decision.model_dump(),
        )
    )
    return update
