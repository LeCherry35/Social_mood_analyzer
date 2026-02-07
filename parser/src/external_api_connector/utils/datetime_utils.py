"""
Утиліти для роботи з датою/часом.
YouTube API вимагає RFC 3339 формат: YYYY-MM-DDTHH:MM:SSZ (тільки UTC).
"""

import re
from typing import Optional
from datetime import datetime, timezone


def normalize_to_utc(dt_string: Optional[str]) -> Optional[str]:
    """
    Конвертує будь-яку дату у UTC формат з 'Z' для YouTube API.

    Args:
        dt_string: Дата у довільному форматі

    Returns:
        str у форматі "YYYY-MM-DDTHH:MM:SSZ" або None

    Raises:
        ValueError: Якщо формат неможливо розпарсити

    Приклади:
        "2026-01-25T10:30:00+02:00" → "2026-01-25T08:30:00Z"
        "2026-01-25T10:30:00-05:00" → "2026-01-25T15:30:00Z"
        "2026-01-25"                → "2026-01-25T00:00:00Z"
        "2026-01-25T10:30:00Z"      → "2026-01-25T10:30:00Z"
        None                        → None
    """
    if not dt_string:
        return None

    dt_string = dt_string.strip()

    # Видалення мілісекунд/мікросекунд
    dt_string = re.sub(r"\.\d+", "", dt_string)

    # Вже у цільовому форматі
    if re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", dt_string):
        return dt_string

    try:
        # Тільки дата
        if re.match(r"^\d{4}-\d{2}-\d{2}$", dt_string):
            return f"{dt_string}T00:00:00Z"

        # Дата з timezone offset (+02:00, -05:00)
        if re.search(r"[+-]\d{2}:\d{2}$", dt_string):
            dt = datetime.fromisoformat(dt_string)
            dt_utc = dt.astimezone(timezone.utc)
            return dt_utc.strftime("%Y-%m-%dT%H:%M:%SZ")

        # Дата + час без timezone → трактуємо як UTC
        if "T" in dt_string and not dt_string.endswith("Z"):
            return f"{dt_string}Z"

        return dt_string

    except Exception as e:
        raise ValueError(f"Cannot parse datetime '{dt_string}': {e}") from e


def utc_now_iso() -> str:
    """Поточний час у ISO 8601 UTC з 'Z'."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
