from __future__ import annotations

SOFT_FAILURES_ATTR = "_trackify_soft_failures"


def record_soft_failure(target: object, message: str) -> None:
    """Record a failure that should not interrupt the current test flow."""
    failures = getattr(target, SOFT_FAILURES_ATTR, None)
    if failures is None:
        failures = []
        setattr(target, SOFT_FAILURES_ATTR, failures)
    failures.append(message)


def get_soft_failures(target: object | None) -> tuple[str, ...]:
    if target is None:
        return ()
    failures = getattr(target, SOFT_FAILURES_ATTR, ())
    return tuple(str(failure) for failure in failures)
