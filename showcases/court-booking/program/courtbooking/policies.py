"""Business rules for bookings and blocks.

Implements: BookingPolicy (checkWindow, checkWeeklyLimit, checkCutoff, weekStart)
and BlockPolicy (checkRange).
Trace: REQ-006, REQ-013, REQ-019, REQ-020, REQ-021
"""
from datetime import date, datetime, timedelta

from . import timeutil
from .config import Config, court_name
from .database import Database
from .errors import refuse


class BookingPolicy:
    """Rules a booking has to satisfy."""

    def __init__(self, db: Database) -> None:
        self.db = db

    def checkWindow(self, start: datetime) -> None:
        now = timeutil.now()
        if start <= now:
            refuse(400, "That slot is in the past and cannot be booked.")
        if start.date() > now.date() + timedelta(days=Config.BOOKING_WINDOW_DAYS):
            refuse(400, f"Slots can only be booked up to {Config.BOOKING_WINDOW_DAYS} days ahead.")
        if start.minute or start.second or start.microsecond:
            refuse(400, "Slots are one hour long and start on the hour.")
        if not Config.OPEN_HOUR <= start.hour < Config.CLOSE_HOUR:
            refuse(400, f"Courts are open from {Config.OPEN_HOUR:02d}:00 to {Config.CLOSE_HOUR:02d}:00.")

    def checkWeeklyLimit(self, userId: int, start: datetime) -> bool:
        """True when one more active booking in the slot's week stays within the limit (3)."""
        return self.db.countActiveBookings(userId, self.weekStart(start)) < Config.WEEKLY_LIMIT

    def checkCutoff(self, start: datetime) -> None:
        if start - timeutil.now() < timedelta(hours=Config.CANCEL_CUTOFF_HOURS):
            refuse(409, f"Bookings can only be cancelled up to {Config.CANCEL_CUTOFF_HOURS} hours "
                        "before the start.")

    def weekStart(self, start: datetime | date) -> date:
        day = start.date() if isinstance(start, datetime) else start
        return day - timedelta(days=day.weekday())


class BlockPolicy:
    """Rules an admin block has to satisfy."""

    def __init__(self, db: Database) -> None:
        self.db = db

    def checkRange(self, courtId: int, start: datetime, end: datetime) -> None:
        if court_name(courtId) is None:
            refuse(400, "Unknown court.")
        if end <= start:
            refuse(400, "The end of a block must be after its start.")
        for value in (start, end):
            if value.minute or value.second or value.microsecond:
                refuse(400, "Blocks must start and end on the hour.")
        if start < timeutil.now().replace(minute=0, second=0, microsecond=0):
            refuse(400, "A block cannot start in the past.")
        if self.db._findOverlappingBlocks(courtId, start, end):
            refuse(400, "This court is already blocked during part of that time.")
