"""Clock helpers (server local time, no time zones).

Implements: supporting module for BookingPolicy and Database.
Trace: REQ-006, REQ-021
"""
from datetime import datetime


def now() -> datetime:
    """Current server local time."""
    return datetime.now()


def iso(value: datetime) -> str:
    """Format a datetime the way it is stored in SQLite."""
    return value.isoformat(timespec="seconds")
