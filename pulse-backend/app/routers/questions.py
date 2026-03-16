from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from fastapi import APIRouter, HTTPException, Query

from app.models.response import QuestionFlowItem, QuestionFlowResponse


router = APIRouter(prefix="/api/v1", tags=["questions"])

QUESTIONS_PATH = Path(__file__).parent.parent / "config" / "questions.yaml"


@router.get("/questions", response_model=QuestionFlowResponse)
def get_questions(lang: Literal["it"] = Query("it")) -> QuestionFlowResponse:
    """Return the question flow loaded from questions.yaml."""

    if not QUESTIONS_PATH.exists():
        raise HTTPException(status_code=500, detail="questions.yaml non presente sul server.")

    with QUESTIONS_PATH.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    questions_raw = data.get(lang, [])
    questions = [
        QuestionFlowItem(
            id=str(q.get("id")),
            text=str(q.get("text")),
            type=str(q.get("type")),
            options=q.get("options") or [],
        )
        for q in questions_raw
    ]

    return QuestionFlowResponse(lang=lang, questions=questions)

