"""Configuration constants.

Implements: class Config <<constants>> (courts, opening hours, weekly limit, cutoff).
Trace: REQ-005, REQ-016, REQ-018, REQ-019, REQ-021
"""
from .models import Court


class Config:
    """Club configuration; courts and hours are constants, not editable in the UI."""

    COURTS: list[Court] = [Court(id=i, name=f"Court {i}") for i in range(1, 5)]
    OPEN_HOUR: int = 8
    CLOSE_HOUR: int = 22
    # Single constant for the weekly limit: at most 3 active future bookings per Mon-Sun week.
    WEEKLY_LIMIT: int = 3
    CANCEL_CUTOFF_HOURS: int = 24
    BOOKING_WINDOW_DAYS: int = 14
    POLL_INTERVAL_SECONDS: int = 5

    @staticmethod
    def courts() -> list[Court]:
        """The configured courts."""
        return list(Config.COURTS)

    @staticmethod
    def openingHours() -> list[int]:
        """The bookable starting hours of a day (08:00 to 21:00 for a 22:00 close)."""
        return list(range(Config.OPEN_HOUR, Config.CLOSE_HOUR))


def court_name(court_id: int) -> str | None:
    """Name of the configured court, or None when there is no such court."""
    for court in Config.COURTS:
        if court.id == court_id:
            return court.name
    return None
