from __future__ import annotations

from typing import Optional, Sequence, Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.db import Contract


def _normalise(s: str) -> str:
    """Normalise strings for simple fuzzy matching."""

    return " ".join(s.lower().strip().split())


def fuzzy_find_contract(
    db: Session,
    supplier_name: str,
    service_type: str | None = None,
    threshold: float = 0.85,
) -> Tuple[Optional[Contract], float]:
    """
    Try to find a contract in the registry using simple fuzzy logic.

    Returns a tuple of (contract or None, confidence score).
    """

    norm_supplier = _normalise(supplier_name)
    norm_service = _normalise(service_type) if service_type else None

    stmt = select(Contract).where(
        func.lower(Contract.supplier_name).like(f"%{norm_supplier}%")
    )
    results: Sequence[Contract] = db.execute(stmt).scalars().all()

    best: Optional[Contract] = None
    best_score = 0.0

    for c in results:
        score = 0.0
        if _normalise(c.supplier_name) == norm_supplier:
            score += 0.7
        elif norm_supplier in _normalise(c.supplier_name) or _normalise(c.supplier_name) in norm_supplier:
            score += 0.4

        if norm_service and c.service_type:
            cs = _normalise(c.service_type)
            if cs == norm_service:
                score += 0.4
            elif norm_service in cs or cs in norm_service:
                score += 0.2

        if score > best_score:
            best_score = score
            best = c

    if best_score >= threshold:
        return best, best_score
    return None, best_score


def list_contracts(
    db: Session,
    *,
    classification: str | None = None,
    level: str | None = None,
    supplier: str | None = None,
    page: int = 1,
    limit: int = 20,
) -> tuple[list[Contract], int]:
    """Return filtered, paginated list of contracts and total count."""

    query = select(Contract)
    count_query = select(func.count(Contract.id))

    if classification:
        query = query.where(Contract.classification == classification)
        count_query = count_query.where(Contract.classification == classification)
    if level:
        query = query.where(Contract.level == level)
        count_query = count_query.where(Contract.level == level)
    if supplier:
        query = query.where(func.lower(Contract.supplier_name).like(f"%{supplier.lower()}%"))
        count_query = count_query.where(
            func.lower(Contract.supplier_name).like(f"%{supplier.lower()}%")
        )

    total = db.execute(count_query).scalar_one()

    offset = (page - 1) * limit
    query = query.order_by(Contract.created_at.desc()).offset(offset).limit(limit)
    items = db.execute(query).scalars().all()
    return list(items), int(total)

