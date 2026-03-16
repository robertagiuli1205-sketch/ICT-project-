"""
Costanti testuali in italiano per PULSE.

Tutto il testo esposto all'utente (messaggi di errore, descrizioni brevi,
raccomandazioni generiche) deve essere definito qui per facilitare aggiornamenti
senza toccare la logica applicativa.
"""

from datetime import datetime, timezone


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO 8601 format."""

    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


GENERIC_ERROR_CODE = "GENERIC_ERROR"
VALIDATION_ERROR_CODE = "VALIDATION_ERROR"
AUTH_ERROR_CODE = "AUTH_ERROR"
RATE_LIMIT_ERROR_CODE = "RATE_LIMIT_EXCEEDED"
AI_UNAVAILABLE_ERROR_CODE = "AI_UNAVAILABLE"


ERROR_MSG_UNEXPECTED = (
    "Si è verificato un errore imprevisto. Se il problema persiste, contatta il team IT / Compliance."
)
ERROR_MSG_VALIDATION = "I dati forniti non sono validi o sono incompleti."
ERROR_MSG_AUTH = "Autenticazione o autorizzazione non valida per questo endpoint."
ERROR_MSG_RATE_LIMIT = "Hai effettuato troppe richieste in un intervallo di tempo ristretto. Riprova tra qualche minuto."
ERROR_MSG_AI_UNAVAILABLE = (
    "Il motore di classificazione avanzata non è temporaneamente disponibile. Verranno utilizzate solo le regole standard."
)

HEALTH_STATUS_OK = "ok"
HEALTH_STATUS_DEGRADED = "degraded"
HEALTH_STATUS_ERROR = "error"

