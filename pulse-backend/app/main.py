from __future__ import annotations

from typing import Callable

from fastapi import Depends, FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config.settings import get_settings
from app.constants import (
    AUTH_ERROR_CODE,
    ERROR_MSG_AUTH,
    ERROR_MSG_UNEXPECTED,
    GENERIC_ERROR_CODE,
    HEALTH_STATUS_DEGRADED,
    HEALTH_STATUS_ERROR,
    HEALTH_STATUS_OK,
    RATE_LIMIT_ERROR_CODE,
    VALIDATION_ERROR_CODE,
    utc_now_iso,
)
from app.db.database import Base, engine, get_db
from app.db.seed import seed_contracts
from app.models.response import ErrorResponse, HealthStatus
from app.routers.classify import router as classify_router
from app.routers.contracts import router as contracts_router
from app.routers.log import router as log_router
from app.routers.questions import router as questions_router
from app.security.auth import get_current_user


settings = get_settings()

app = FastAPI(title="PULSE Backend", version="1.0.0")


@app.on_event("startup")
def on_startup() -> None:
    """Initialise database and seed base data."""

    Base.metadata.create_all(bind=engine)
    with engine.begin() as conn:
        db = Session(bind=conn)
        seed_contracts(db)


# CORS
origins = [origin.strip() for origin in settings.cors_origins] if settings.cors_origins else []
if origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


# Simple in-memory rate limiting per IP (development-friendly)
from collections import defaultdict
from time import time

_rate_store: dict[str, list[float]] = defaultdict(list)


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next: Callable) -> Response:
    """Add basic security headers to all responses."""

    response = await call_next(request)
    response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains; preload"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    return response


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next: Callable) -> Response:
    """Very simple per-IP rate limiting."""

    client_ip = request.client.host if request.client else "unknown"
    now = time()
    window = 60.0
    bucket = _rate_store[client_ip]
    # cleanup
    bucket[:] = [t for t in bucket if now - t < window]
    if len(bucket) >= settings.rate_limit_per_minute:
        return JSONResponse(
            status_code=429,
            content=ErrorResponse(
                error_code=RATE_LIMIT_ERROR_CODE,
                detail=ERROR_MSG_AUTH,
                timestamp=utc_now_iso(),
            ).model_dump(),
        )
    bucket.append(now)
    return await call_next(request)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Return structured validation errors."""

    return JSONResponse(
        status_code=422,
        content=ErrorResponse(
            error_code=VALIDATION_ERROR_CODE,
            detail=ERROR_MSG_UNEXPECTED,
            timestamp=utc_now_iso(),
        ).model_dump(),
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Catch-all exception handler for unexpected errors."""

    # In produzione non restituiamo dettagli tecnici
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error_code=GENERIC_ERROR_CODE,
            detail=ERROR_MSG_UNEXPECTED,
            timestamp=utc_now_iso(),
        ).model_dump(),
    )


@app.get("/api/v1/health", response_model=HealthStatus, tags=["health"])
async def health(
    db: Session = Depends(get_db),
) -> HealthStatus:
    """Return service health status, DB connectivity and AI reachability flag."""

    db_ok = True
    ai_reachable = True  # per ora solo flag logico; probes possono essere estesi

    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    status_value = HEALTH_STATUS_OK
    if not db_ok and ai_reachable:
        status_value = HEALTH_STATUS_DEGRADED
    elif not db_ok and not ai_reachable:
        status_value = HEALTH_STATUS_ERROR

    return HealthStatus(
        status=status_value,
        db_ok=db_ok,
        ai_reachable=ai_reachable,
        timestamp=utc_now_iso(),
    )


# Routers
app.include_router(classify_router)
app.include_router(questions_router)
app.include_router(contracts_router)
app.include_router(log_router)

