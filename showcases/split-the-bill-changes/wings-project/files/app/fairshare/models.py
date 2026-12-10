"""Domain classes: Member, Expense, Repayment, Payment, ValidationError.

Trace: REQ-003, REQ-005, REQ-007, REQ-013
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ValidationError:
    """One problem with user input."""

    field: str
    message: str


@dataclass
class Member:
    """A group member; id increases in the order members were added."""

    id: int
    name: str


@dataclass
class Expense:
    """A shared expense; shares are derived on demand."""

    id: int
    description: str
    amountCents: int
    date: str
    payerId: int
    participantIds: list[int] = field(default_factory=list)

    @staticmethod
    def create(description: str, amountCents: int, payerId: int, date: str, participantIds: list[int]) -> "Expense":
        """Build an expense (id 0 until the ledger assigns one)."""
        return Expense(0, description, amountCents, date, payerId, sorted(set(participantIds)))

    def shares(self) -> dict[int, int]:
        """Equal split in cents; leftover cents go one each by ascending member id."""
        ordered = sorted(set(self.participantIds))
        if not ordered:
            return {}
        base, extra = divmod(self.amountCents, len(ordered))
        return {m: base + (1 if i < extra else 0) for i, m in enumerate(ordered)}


@dataclass
class Repayment:
    """A payment from one member to another; not split."""

    id: int
    payerId: int
    receiverId: int
    amountCents: int
    date: str


@dataclass
class Payment:
    """A suggested payment."""

    fromId: int
    toId: int
    amountCents: int
