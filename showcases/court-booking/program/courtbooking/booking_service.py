"""Booking and cancelling.

Implements: BookingService (book, cancel, listMine).
Trace: REQ-006, REQ-007, REQ-008, REQ-009, REQ-012, REQ-019, REQ-021
"""
import sqlite3
from datetime import datetime
from typing import Any

from . import timeutil
from .config import Config, court_name
from .database import Database
from .errors import refuse
from .models import Booking, User
from .policies import BookingPolicy
from .waiting_service import WaitingListService


class BookingService:
    """Book a free slot, cancel own bookings, list own bookings."""

    def __init__(self, db: Database, policy: BookingPolicy, waiting: WaitingListService) -> None:
        self.db = db
        self.policy = policy
        self.waiting = waiting

    def book(self, user: User, courtId: int, start: datetime) -> Booking:
        if court_name(courtId) is None:
            refuse(400, "Unknown court.")
        self.policy.checkWindow(start)
        with self.db.transaction():
            if self.db.isBlocked(courtId, start):
                refuse(400, "This court is blocked for maintenance at that time.")
            if not self.policy.checkWeeklyLimit(user.id, start):
                refuse(400, f"At most {Config.WEEKLY_LIMIT} bookings per week are allowed.")
            try:
                return self.db.insertBooking(user.id, courtId, start)
            except sqlite3.IntegrityError:
                refuse(409, "That slot is already taken.")

    def cancel(self, user: User, bookingId: int) -> None:
        with self.db.transaction():
            booking = self.db.findBooking(bookingId)
            if booking is None or booking.userId != user.id:
                refuse(403, "You can only cancel your own bookings.")
            if booking.status != "active" or booking.start <= timeutil.now():
                refuse(409, "This booking is already cancelled or has already started.")
            self.policy.checkCutoff(booking.start)
            if not self.db.markCancelled(bookingId, "member", None):
                refuse(409, "This booking was already cancelled.")
            self.waiting.promoteFirstEligible(booking.courtId, booking.start)

    def listMine(self, user: User) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        for booking in self.db.listBookingsForUser(user.id):
            items.append({"kind": "booking", "id": booking.id, "courtId": booking.courtId,
                          "courtName": court_name(booking.courtId) or f"Court {booking.courtId}",
                          "start": timeutil.iso(booking.start), "status": booking.status,
                          "cancelReason": booking.cancelReason, "position": None})
        for entry in self.db.listWaitingForDate(None, user.id):
            items.append({"kind": "waiting", "id": entry.id, "courtId": entry.courtId,
                          "courtName": court_name(entry.courtId) or f"Court {entry.courtId}",
                          "start": timeutil.iso(entry.start), "status": "waiting",
                          "cancelReason": None,
                          "position": self.db.countWaitingBefore(entry.courtId, entry.start, entry.id)})
        items.sort(key=lambda item: (item["start"], item["kind"]))
        return items
