from typing import Any


def sanitize_text(value: str) -> str:
    """Basic input sanitisation: trim whitespace and normalise spaces."""

    return " ".join(value.strip().split())


def sanitise_payload(data: dict[str, Any]) -> dict[str, Any]:
    """Return a shallowly sanitised copy of a dict, normalising string fields."""

    cleaned: dict[str, Any] = {}
    for key, value in data.items():
        if isinstance(value, str):
            cleaned[key] = sanitize_text(value)
        else:
            cleaned[key] = value
    return cleaned

