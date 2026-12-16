"""Helper methods for Facebook media entities."""


import logging
from datetime import UTC, datetime
from typing import Any

logger = logging.getLogger(__name__)

def validate_timestamp(value: Any, *, field_name: str) -> int | None:
    """Return a usable Unix timestamp or ``None`` for invalid input."""
    if value is None:
        return None

    if isinstance(value, bool) or not isinstance(value, int):
        logger.warning("Invalid %s timestamp: %r", field_name, value)
        return None

    try:
        datetime.fromtimestamp(value, UTC)
    except (OverflowError, OSError, ValueError):
        logger.warning("Invalid %s timestamp: %r", field_name, value)
        return None

    return value

def validate_empty_string(value: str | None) -> str | None:
    """Return None for empty strings, otherwise return the string itself."""
    if isinstance(value, str) and value.strip() == "":
        return None
    return value