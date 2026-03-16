from __future__ import annotations

import hashlib
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.constants import (
    AI_UNAVAILABLE_ERROR_CODE,
    ERROR_MSG_AI_UNAVAILABLE,
    ERROR_MSG_VALIDATION,
    GENERIC_ERROR_CODE,
    VALIDATION_ERROR_CODE,
    utc_now_iso,
)
from app.db.database import get_db
from app.models.request import ClassifyRequest
from app.models.response import ClassificationResponse, ErrorResponse
from app.security.auth import get_current_user
from app.security.sanitizer import sanitise_payload
from app.services.claude_client import ClaudeClient
from app.services.classifier import RuleInputs, classify_supplier
from app.services.logger import anonymised_log_payload, store_session_log


router = APIRouter(prefix="/api/v1", tags=["classify"])


def _build_rule_inputs(payload: dict[str, Any]) -> RuleInputs:
    """Derive rule inputs from the textual description."""

    text = " ".join(
        [
            payload.get("service_description", ""),
            payload.get("free_text", ""),
        ]
    ).lower()

    involves_software_or_infra = any(
        kw in text
        for kw in [
            "software",
            "piattaforma",
            "sistema",
            "core banking",
            "crm",
            "trading",
            "infrastruttura",
            "rete",
            "data center",
            "server",
            "backup",
            "disaster recovery",
        ]
    )
    access_to_internal_network_or_data = any(
        kw in text for kw in ["accesso ai sistemi", "integrazione", "vpn", "rete interna", "dati clienti"]
    )
    impacts_digital_operations_if_interrupted = any(
        kw in text
        for kw in [
            "operatività",
            "impossibile operare",
            "interruzione servizio",
            "critico per la banca",
        ]
    )
    manages_bank_data = any(
        kw in text
        for kw in [
            "gestisce dati",
            "tratta dati",
            "elabora dati",
            "dati sensibili",
            "dati finanziari",
        ]
    )
    provides_realtime_financial_data = any(
        kw in text
        for kw in [
            "tempo reale",
            "real-time",
            "dati di mercato",
            "bloomberg",
            "reuters",
        ]
    )
    purely_physical_no_it = any(
        kw in text
        for kw in [
            "pulizie",
            "catering",
            "vigilanza fisica",
            "cancelleria",
            "corriere",
            "spedizioni",
        ]
    )
    financial_data_involved = "dati finanziari" in text or "portafogli" in text

    return RuleInputs(
        involves_software_or_infra=involves_software_or_infra,
        access_to_internal_network_or_data=access_to_internal_network_or_data,
        impacts_digital_operations_if_interrupted=impacts_digital_operations_if_interrupted,
        manages_bank_data=manages_bank_data,
        provides_realtime_financial_data=provides_realtime_financial_data,
        purely_physical_no_it=purely_physical_no_it,
        financial_data_involved=financial_data_involved,
    )


@router.post(
    "/classify",
    response_model=ClassificationResponse,
    responses={422: {"model": ErrorResponse}, 401: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
)
async def classify_endpoint(
    request_body: ClassifyRequest,
    request: Request,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_user),
    user_agent: str | None = Header(default=None, alias="User-Agent"),
) -> ClassificationResponse:
    """Classify a supplier/contract description as ICT / NON-ICT according to DORA."""

    try:
        payload = sanitise_payload(request_body.model_dump())
        rule_inputs = _build_rule_inputs(payload)

        claude_client = ClaudeClient()

        ai_enabled = True
        try:
            result = await classify_supplier(
                db,
                supplier_name=payload["supplier_name"],
                service_type=payload["service_description"],
                free_text=payload["free_text"],
                rule_inputs=rule_inputs,
                claude_client=claude_client,
                ai_enabled=ai_enabled,
            )
        except Exception:
            # AI non disponibile: ripiega su regole
            ai_enabled = False
            result = await classify_supplier(
                db,
                supplier_name=payload["supplier_name"],
                service_type=payload["service_description"],
                free_text=payload["free_text"],
                rule_inputs=rule_inputs,
                claude_client=claude_client,
                ai_enabled=False,
            )

        ua_hash = hashlib.sha256((user_agent or "").encode("utf-8")).hexdigest()
        log_payload = anonymised_log_payload(
            session_uuid=str(payload["session_id"]),
            classification=result.classification,
            is_ict=result.classification == "ICT",
            is_critical=(result.level == "critico"),
            has_ai_fallback=(result.source.startswith("ai") or result.source.startswith("rules-fallback")),
            user_agent_hash=ua_hash,
        )
        store_session_log(db, log_payload)

        return ClassificationResponse(
            classification=result.classification,
            level=result.level,
            source=result.source,
            reasoning=result.reasoning,
            dora_refs=result.dora_refs,
            actions=result.actions,
            contract_notes=result.contract_notes,
            from_registry=result.from_registry,
            confidence=result.confidence,
            processed_at=utc_now_iso(),
        )
    except HTTPException:
        raise
    except Exception as exc:  # noqa: B902
        # In produzione non esponiamo dettagli
        status_code = status.HTTP_503_SERVICE_UNAVAILABLE if "ai" in str(exc).lower() else status.HTTP_500_INTERNAL_SERVER_ERROR
        code = AI_UNAVAILABLE_ERROR_CODE if status_code == status.HTTP_503_SERVICE_UNAVAILABLE else GENERIC_ERROR_CODE
        detail = ERROR_MSG_AI_UNAVAILABLE if status_code == status.HTTP_503_SERVICE_UNAVAILABLE else ERROR_MSG_VALIDATION
        raise HTTPException(
            status_code=status_code,
            detail=ErrorResponse(
                error_code=code,
                detail=detail,
                timestamp=utc_now_iso(),
            ).model_dump(),
        )

