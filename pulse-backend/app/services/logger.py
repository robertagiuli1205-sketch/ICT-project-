from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict

from cryptography.fernet import Fernet
from sqlalchemy.orm import Session

from app.config.settings import get_settings
from app.models.db import SessionLog


settings = get_settings()

LOG_DIR = Path("logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

fernet = Fernet(settings.log_encryption_key.encode("utf-8"))


def _rotate_logs(db: Session) -> None:
    """Delete DB log rows older than the retention window."""

    cutoff = datetime.now(timezone.utc) - timedelta(days=settings.log_retention_days)
    db.query(SessionLog).filter(SessionLog.created_at < cutoff).delete()
    db.commit()


def encrypt_log_payload(payload: Dict[str, Any]) -> str:
    """Encrypt a JSON payload using Fernet."""

    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    token = fernet.encrypt(raw)
    return token.decode("utf-8")


def anonymised_log_payload(
    *,
    session_uuid: str,
    classification: str,
    is_ict: bool,
    is_critical: bool,
    has_ai_fallback: bool,
    user_agent_hash: str,
) -> Dict[str, Any]:
    """
    Build the anonymised log payload.

    IMPORTANT: must NOT contain personal data, supplier names, contract names o free text.
    """

    return {
        "session_uuid": session_uuid,
        "classification": classification,
        "is_ict": is_ict,
        "is_critical": is_critical,
        "has_ai_fallback": has_ai_fallback,
        "user_agent_hash": user_agent_hash,
        "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }


def store_session_log(
    db: Session,
    payload: Dict[str, Any],
) -> None:
    """Persist encrypted session log to the database."""

    encrypted = encrypt_log_payload(payload)
    entry = SessionLog(
        session_uuid=payload["session_uuid"],
        payload_encrypted=encrypted,
    )
    db.add(entry)
    db.commit()

    _rotate_logs(db)

