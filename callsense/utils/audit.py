from datetime import datetime, timezone
from callsense.models.schemas import AuditEvent


def add_audit_event(state, agent: str, status: str, details: str, output=None):
    event = AuditEvent(
        timestamp=datetime.now(timezone.utc).isoformat(),
        agent=agent,
        status=status,
        details=details,
        output_summary=output,
    )
    audit = list(state.get("audit", []))
    audit.append(event.model_dump())
    return {"audit": audit}
