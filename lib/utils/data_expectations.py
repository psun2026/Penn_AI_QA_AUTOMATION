from __future__ import annotations

from collections.abc import Mapping


EXPECTED_VALUE_SEPARATOR = "|"


def expected_values(
    data: Mapping[str, str],
    column: str,
    *,
    fallback_keys: tuple[str, ...] = (),
    required: bool = False,
) -> tuple[str, ...]:
    """Return pipe-separated expected values from a CSV row."""
    raw = (data.get(column) or "").strip()
    if raw:
        values = tuple(
            value.strip()
            for value in raw.split(EXPECTED_VALUE_SEPARATOR)
            if value.strip()
        )
    else:
        values = tuple(
            value
            for key in fallback_keys
            if (value := (data.get(key) or "").strip())
        )

    if required and not values:
        raise ValueError(
            f"CSV row {data.get('case_id', '<unknown>')!r} must include "
            f"{column!r}"
        )
    return values


def expected_value(
    data: Mapping[str, str],
    column: str,
    *,
    fallback_key: str | None = None,
    required: bool = False,
) -> str:
    raw = (data.get(column) or "").strip()
    if raw:
        return raw

    if fallback_key:
        fallback = (data.get(fallback_key) or "").strip()
        if fallback:
            return fallback

    if required:
        raise ValueError(
            f"CSV row {data.get('case_id', '<unknown>')!r} must include "
            f"{column!r}"
        )
    return ""
