"""Availability grid.

Implements: AvailabilityService (getGrid).
Trace: REQ-005, REQ-016
"""
from collections import defaultdict
from datetime import date, datetime, time
from typing import Any

from . import timeutil
from .config import Config
from .database import Database
from .models import User, WaitingEntry


class AvailabilityService:
    """Read-only view of every court and hour of one date."""

    def __init__(self, db: Database) -> None:
        self.db = db

    def getGrid(self, date: date, user: User) -> list[dict[str, Any]]:
        bookings = {(b.courtId, b.start): b for b in self.db.listBookings(date)}
        blocks = self.db.listBlocks(date)
        queues: dict[tuple[int, datetime], list[WaitingEntry]] = defaultdict(list)
        for entry in self.db.listWaitingForDate(date):
            queues[(entry.courtId, entry.start)].append(entry)
        now = timeutil.now()
        cells: list[dict[str, Any]] = []
        for court in Config.courts():
            for hour in Config.openingHours():
                start = datetime.combine(date, time(hour))
                past = start <= now
                booking = bookings.get((court.id, start))
                blocked = any(b.courtId == court.id and b.start <= start < b.end for b in blocks)
                if blocked:
                    status = "blocked"
                elif booking is None:
                    status = "free"
                elif booking.userId == user.id:
                    status = "mine"
                else:
                    status = "booked"
                queue = [] if (past or blocked) else queues.get((court.id, start), [])
                mine = [i for i, w in enumerate(queue, start=1) if w.userId == user.id]
                cells.append({
                    "courtId": court.id, "courtName": court.name, "hour": hour,
                    "start": timeutil.iso(start), "status": status, "past": past,
                    "myBookingId": booking.id if status == "mine" and booking else None,
                    "waitingCount": len(queue),
                    "myWaitingPosition": mine[0] if mine else None,
                    "myWaitingId": queue[mine[0] - 1].id if mine else None,
                })
        return cells
