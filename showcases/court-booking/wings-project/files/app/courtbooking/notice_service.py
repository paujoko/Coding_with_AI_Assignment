"""Promotion notices.

Implements: NoticeService.
Trace: REQ-017, REQ-022, REQ-023
"""
from typing import Any

from . import timeutil
from .config import court_name
from .database import Database
from .errors import refuse
from .models import Booking, PromotionNotice, User


class NoticeService:
    """Create, list and dismiss promotion notices."""

    def __init__(self, db: Database) -> None:
        self.db = db

    def createNotice(self, userId: int, booking: Booking) -> PromotionNotice:
        return self.db.insertNotice(userId, booking.id)

    def listUndismissed(self, user: User) -> list[dict[str, Any]]:
        result: list[dict[str, Any]] = []
        for notice in self.db.listNotices(user.id):
            if notice.dismissed:
                continue
            booking = self.db.findBooking(notice.bookingId)
            if booking is None:
                continue
            result.append({"id": notice.id, "bookingId": booking.id, "courtId": booking.courtId,
                           "courtName": court_name(booking.courtId) or f"Court {booking.courtId}",
                           "start": timeutil.iso(booking.start)})
        return result

    def dismiss(self, user: User, noticeId: int) -> None:
        if not self.db.markDismissed(noticeId, user.id):
            refuse(404, "No such notice.")
