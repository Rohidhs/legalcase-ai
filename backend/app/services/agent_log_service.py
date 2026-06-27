import uuid

from sqlalchemy.orm import Session

from app.models.agent_log import AgentLog


def log_agent_call(
    db: Session,
    *,
    case_id: uuid.UUID | None,
    agent_name: str,
    input_payload: dict,
    output_payload: dict | None,
    status: str = "success",
    error_message: str | None = None,
) -> None:
    """Best-effort logging — a logging failure should never break the actual agent call."""
    try:
        db.add(
            AgentLog(
                case_id=case_id,
                agent_name=agent_name,
                input_payload=input_payload,
                output_payload=output_payload,
                status=status,
                error_message=error_message,
            )
        )
        db.commit()
    except Exception:
        db.rollback()
