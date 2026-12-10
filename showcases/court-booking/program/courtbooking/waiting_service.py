"""Waiting lists and promotion.

Implements: WaitingListService (join, leave, promoteFirstEligible, purgePast).
Trace: REQ-010, REQ-011, REQ-012, REQ-020
"""
import sqlite3
from datetime import datetime

from .config import court_name
from .database import Database
from .errors import refuse
from .models import Booking, User, WaitingEntry
from .notice_service import NoticeService
from .policies import BookingPolicy


class WaitingListService:
    """Per court and hour queues of members waiting for a booked slot."""

    def __init__(self, db: Database, policy: BookingPolicy, notices: NoticeService) -> None:
        self.db = db
        self.policy = policy
        self.notices = notices

    def join(self, user: User, courtId: int, start: datetime) -> WaitingEntry:
        if court_name(courtId) is None:
            refuse(400, "Unknown court.")
        self.policy.checkWindow(start)
        with self.db.transaction():
            self.purgePast()
            blocked = self.db.isBlocked(courtId, start)
            booking = self.db.findActiveBooking(courtId, start)
            existing = self.db.findWaiting(user.id, courtId, start)
            if blocked or booking is None:
                refuse(400, "This slot is not booked, so there is no waiting list. Book it instead if it is free.")
            if booking.userId == user.id:
                refuse(409, "You already hold this booking.")
            if existing is not None:
                refuse(409, "You are already on the waiting list for this slot.")
            entry = self.db.insertWaiting(user.id, courtId, start)
            entry.position = self.db.countWaitingBefore(courtId, start, entry.id)
            return entry

    def leave(self, user: User, entryId: int) -> None:
        if not self.db.deleteWaiting(entryId, user.id):
            refuse(404, "You are not on that waiting list.")

    def promoteFirstEligible(self, courtId: int, start):
        """Give the freed slot to the first waiting member within the weekly limit."""
        with self.db.transaction():
            for entry in self.db.listWaiting(courtId, start):
                if not self.policy.checkWeeklyLimit(entry.userId, start):
                    continue  # skipped member keeps their place
                try:
                    booking = self.db.insertBooking(entry.userId, courtId, start)
                except sqlite3.IntegrityError:
                    return None
                self.db.deleteWaiting(entry.id)
                self.notices.createNotice(entry.userId, booking)
                return booking
        return None

    def purgePast(self) -> None:
        self.db.deletePastWaiting()
