"""Court usage report.

Implements: ReportService (usage, bookableHours, utilisation).
Trace: REQ-015
"""
from datetime import date
from typing import Any

from .auth import AuthService
from .config import Config
from .database import Database
from .errors import refuse
from .models import User


class ReportService:
    """Booked hours, bookable hours and utilisation per court; admin only."""

    def __init__(self, db: Database, auth: AuthService) -> None:
        self.db = db
        self.auth = auth

    def usage(self, user: User, fromDate: date, toDate: date) -> list[dict[str, Any]]:
        self.auth.requireAdmin(user)
        if toDate < fromDate:
            refuse(400, "The end date must not be before the start date.")
        hoursInRange = ((toDate - fromDate).days + 1) * len(Config.openingHours())
        rows: list[dict[str, Any]] = []
        for court in Config.courts():
            booked = self.db.countBookedHours(court.id, fromDate, toDate)
            blocked = self.db.countBlockedHours(court.id, fromDate, toDate)
            bookable = self.bookableHours(hoursInRange, blocked)
            rows.append({"courtId": court.id, "court": court.name, "bookedHours": booked,
                         "bookableHours": bookable,
                         "utilisation": self.utilisation(booked, bookable)})
        return rows

    def bookableHours(self, openingHoursInRange: int, blockedHours: int) -> int:
        """Opening hours in the range minus the blocked hours."""
        return max(0, openingHoursInRange - blockedHours)

    def utilisation(self, bookedHours: int, bookableHours: int) -> float:
        """Booked hours as a percentage of the bookable hours."""
        if bookableHours <= 0:
            return 0.0
        return round(bookedHours * 100 / bookableHours, 1)
