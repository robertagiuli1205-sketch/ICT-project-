from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from app.config.settings import get_settings
from app.models.db import Contract
from app.services.registry import fuzzy_find_contract


settings = get_settings()


@dataclass
class RuleInputs:
    """Structured inputs for rule-based scoring."""

    involves_software_or_infra: bool
    access_to_internal_network_or_data: bool
    impacts_digital_operations_if_interrupted: bool
    manages_bank_data: bool
    provides_realtime_financial_data: bool
    purely_physical_no_it: bool
    financial_data_involved: bool


@dataclass
class ClassificationResult:
    """Internal representation of a classification outcome."""

    classification: str
    level: Optional[str]
    source: str
    reasoning: str
    dora_refs: List[str]
    actions: List[str]
    contract_notes: str
    from_registry: bool
    confidence: float


def score_rules(inputs: RuleInputs) -> int:
    """Apply weighted scoring rules as described in the specification."""

    score = 0
    if inputs.involves_software_or_infra:
        score += 2
    if inputs.access_to_internal_network_or_data:
        score += 2
    if inputs.impacts_digital_operations_if_interrupted:
        score += 2
    if inputs.manages_bank_data:
        score += 1
    if inputs.provides_realtime_financial_data:
        score += 1
    if inputs.purely_physical_no_it:
        score -= 3
    return score


def classify_with_rules(
    inputs: RuleInputs,
) -> Tuple[str, Optional[str], int]:
    """
    Determine high-level class and level based on score and thresholds.

    Returns (classification, level, score).
    """

    score = score_rules(inputs)

    if score <= 0 and inputs.purely_physical_no_it:
        return "NON-ICT", None, score

    if score >= 4 and inputs.financial_data_involved:
        return "ICT", "critico", score

    if score >= settings.ict_threshold:
        return "ICT", "standard", score

    if score >= 1:
        return "ICT", None, score

    return "NON-ICT", None, score


async def classify_supplier(
    db: Session,
    *,
    supplier_name: str,
    service_type: str,
    free_text: str,
    rule_inputs: RuleInputs,
    claude_client,
    ai_enabled: bool = True,
) -> ClassificationResult:
    """
    Main classification entry point.

    Steps:
    1. Registry lookup (instant).
    2. Rule-based scoring.
    3. AI fallback when ambiguous and available.
    """

    # 1. Registry lookup
    contract, confidence = fuzzy_find_contract(
        db, supplier_name=supplier_name, service_type=service_type
    )
    if contract and confidence >= 0.85:
        return ClassificationResult(
            classification=contract.classification,
            level=contract.level,
            source="registry",
            reasoning="Classificazione recuperata dal registro storico dei contratti.",
            dora_refs=contract.dora_refs or [],
            actions=contract.actions or [],
            contract_notes=contract.notes or "",
            from_registry=True,
            confidence=float(confidence),
        )

    # 2. Rule-based scoring
    base_class, base_level, score = classify_with_rules(rule_inputs)

    # If score <= 0 and physical → NON-ICT, no AI
    if base_class == "NON-ICT":
        return ClassificationResult(
            classification="NON-ICT",
            level=None,
            source="rules",
            reasoning="Il fornitore appare come servizio prevalentemente fisico senza componente ICT rilevante.",
            dora_refs=[],
            actions=[],
            contract_notes="Verifica comunque che il contratto non includa servizi digitali accessori.",
            from_registry=False,
            confidence=0.9,
        )

    # High-confidence ICT based on rules alone
    if base_class == "ICT" and (base_level == "critico" or base_level == "standard"):
        return ClassificationResult(
            classification="ICT",
            level=base_level,
            source="rules",
            reasoning="La classificazione ICT deriva dalle regole interne basate sul tipo di servizio descritto.",
            dora_refs=[],
            actions=[],
            contract_notes="Valuta l'allineamento del contratto ai requisiti DORA (Art. 28–30).",
            from_registry=False,
            confidence=0.85 if base_level == "standard" else 0.92,
        )

    # 3. AI classification when ambiguous and AI available
    if ai_enabled and base_class == "ICT" and base_level is None:
        conversation = [
            {
                "role": "user",
                "content": (
                    f"Fornitore: {supplier_name}\n"
                    f"Tipo di servizio: {service_type}\n"
                    f"Descrizione libera: {free_text}\n"
                    "Classifica secondo DORA (ICT / NON-ICT, critico / standard) seguendo le istruzioni di sistema."
                ),
            }
        ]

        ai_resp = await claude_client.classify_supplier(conversation)
        raw = ai_resp.get("raw_text", "")

        # Robust JSON extraction
        json_part: Optional[Dict[str, Any]] = None
        first = raw.find("{")
        last = raw.rfind("}")
        if 0 <= first < last:
            snippet = raw[first : last + 1]
            try:
                import json  # local import to keep dependency minimal

                parsed = json.loads(snippet)
                if isinstance(parsed, dict) and "classificazione" in parsed:
                    json_part = parsed
            except Exception:
                json_part = None

        if json_part:
            classification = json_part.get("classificazione", "ZONA_GRIGIA")
            lvl = json_part.get("livello_ICT")
            conf = float(json_part.get("confidenza", 0.7))
            motivazione = json_part.get(
                "motivazione_breve",
                "Classificazione derivata dal modello AI secondo i criteri DORA.",
            )
            refs = list(json_part.get("riferimenti_DORA") or [])
            azioni = list(json_part.get("azioni_raccomandate") or [])
            return ClassificationResult(
                classification=classification,
                level=(lvl.lower() if isinstance(lvl, str) else None),
                source="ai",
                reasoning=motivazione,
                dora_refs=refs,
                actions=azioni,
                contract_notes="Rivedere la classificazione AI con i team Compliance / Risk in caso di dubbi.",
                from_registry=False,
                confidence=conf,
            )

    # Fallback if AI disabled or parsing failed
    return ClassificationResult(
        classification=base_class,
        level=base_level,
        source="rules-fallback",
        reasoning=(
            "Classificazione ottenuta tramite regole interne; il motore AI non è disponibile "
            "o non ha fornito un risultato strutturato."
        ),
        dora_refs=[],
        actions=[],
        contract_notes="Considera una revisione manuale per fornitori borderline (zona grigia).",
        from_registry=False,
        confidence=0.7,
    )

