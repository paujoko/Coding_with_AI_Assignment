"""Plain data classes of the class diagram.

Implements: User, Session, Court, Booking, WaitingEntry, Block, PromotionNotice.
Trace: REQ-002, REQ-003, REQ-006, REQ-010, REQ-013, REQ-017, REQ-022
"""
from dataclasses import dataclass
from datetime import datetime


@dataclass
class User:
    id: int
    username: str
    passwordHash: str
    role: str  # member | admin


@dataclass
class Session:
    token: str
    userId: int


@dataclass
class Court:
    id: int
    name: str


@dataclass
class Booking:
    id: int
    start: datetime
    status: str  # active | cancelled
    cancelReason: str | None  # member | maintenance
    cancelledByBlockId: int | None
    userId: int
    courtId: int


@dataclass
class WaitingEntry:
    id: int
    start: datetime
    createdAt: datetime
    userId: int
    courtId: int
    position: int = 0


@dataclass
class Block:
    id: int
    start: datetime
    end: datetime
    reason: str
    courtId: int


@dataclass
class PromotionNotice:
    id: int
    dismissed: bool
    userId: int
    bookingId: int
