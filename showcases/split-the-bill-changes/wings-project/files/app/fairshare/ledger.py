"""Ledger: members, expenses, repayments and total spent.

Trace: REQ-003, REQ-005, REQ-006, REQ-007, REQ-008, REQ-010, REQ-013, REQ-015, REQ-016, REQ-020
"""
from __future__ import annotations

from datetime import date as _date

from .models import Expense, Member, Repayment, ValidationError
from .store import Store


def _next_id(items: list) -> int:
    return max((item.id for item in items), default=0) + 1


def _valid_date(value: object) -> bool:
    try:
        _date.fromisoformat(str(value))
        return True
    except ValueError:
        return False


def _amount_errors(amount: object) -> list[ValidationError]:
    if isinstance(amount, bool) or not isinstance(amount, int):
        return [ValidationError("amount", "Enter a valid amount.")]
    if amount <= 0:
        return [ValidationError("amount", "Amount must be greater than zero.")]
    return []


class Ledger:
    """The single group's books."""

    def __init__(self, store: Store) -> None:
        self._store = store
        self.members, self.expenses, self.repayments = store.loadAll()

    def addMember(self, name: str) -> list[ValidationError]:
        """Add a member; return a list of errors (empty when added)."""
        clean = str(name or "").strip()
        if not clean:
            return [ValidationError("name", "Enter a name.")]
        if any(m.name.strip().casefold() == clean.casefold() for m in self.members):
            return [ValidationError("name", f"'{clean}' is already a member.")]
        member = Member(_next_id(self.members), clean)
        self.members.append(member)
        self._store.saveMember(member)
        return []

    def listMembers(self) -> list[Member]:
        """Members in the order they were added."""
        return sorted(self.members, key=lambda m: m.id)

    def addExpense(
        self,
        description: str,
        amountCents: int | None,
        payerId: int | None,
        date: str,
        participantIds: list[int],
    ) -> Expense | list[ValidationError]:
        """Validate every field; return the saved Expense or all errors."""
        known = {m.id for m in self.members}
        errors: list[ValidationError] = []
        if not str(description or "").strip():
            errors.append(ValidationError("description", "Enter a description."))
        errors.extend(_amount_errors(amountCents))
        if payerId not in known:
            errors.append(ValidationError("payer", "Choose who paid."))
        participants = sorted(set(participantIds or []))
        if not participants:
            errors.append(ValidationError("participants", "Select at least one person sharing the expense."))
        elif any(p not in known for p in participants):
            errors.append(ValidationError("participants", "Unknown member selected."))
        if not _valid_date(date):
            errors.append(ValidationError("date", "Enter a valid date (YYYY-MM-DD)."))
        if errors:
            return errors
        expense = Expense.create(str(description).strip(), int(amountCents or 0), int(payerId or 0), str(date), participants)
        expense.id = _next_id(self.expenses)
        self.expenses.append(expense)
        self._store.saveExpense(expense)
        return expense

    def deleteExpense(self, id: int) -> bool:
        """Delete an expense; return whether it existed."""
        before = len(self.expenses)
        self.expenses = [e for e in self.expenses if e.id != id]
        if len(self.expenses) == before:
            return False
        self._store.delete("expense", id)
        return True

    def addRepayment(
        self, payerId: int | None, receiverId: int | None, amountCents: int | None, date: str
    ) -> Repayment | list[ValidationError]:
        """Validate and record a repayment; return it or all errors."""
        known = {m.id for m in self.members}
        errors: list[ValidationError] = []
        if payerId not in known:
            errors.append(ValidationError("payer", "Choose who paid."))
        if receiverId not in known:
            errors.append(ValidationError("receiver", "Choose who received the money."))
        if payerId in known and payerId == receiverId:
            errors.append(ValidationError("receiver", "Payer and receiver must be different people."))
        errors.extend(_amount_errors(amountCents))
        if not _valid_date(date):
            errors.append(ValidationError("date", "Enter a valid date (YYYY-MM-DD)."))
        if errors:
            return errors
        repayment = Repayment(_next_id(self.repayments), int(payerId or 0), int(receiverId or 0), int(amountCents or 0), str(date))
        self.repayments.append(repayment)
        self._store.saveRepayment(repayment)
        return repayment

    def deleteRepayment(self, id: int) -> bool:
        """Delete a repayment; return whether it existed."""
        before = len(self.repayments)
        self.repayments = [r for r in self.repayments if r.id != id]
        if len(self.repayments) == before:
            return False
        self._store.delete("repayment", id)
        return True

    def listExpenses(self) -> list[Expense]:
        """Expenses, newest date first."""
        return sorted(self.expenses, key=lambda e: (e.date, e.id), reverse=True)

    def listRepayments(self) -> list[Repayment]:
        """Repayments, newest date first."""
        return sorted(self.repayments, key=lambda r: (r.date, r.id), reverse=True)

    def totalSpent(self) -> int:
        """Sum of all expense amounts in cents; repayments are not counted."""
        return sum(expense.amountCents for expense in self.expenses)

    def currencySymbol(self) -> str:
        """The one fixed currency symbol; not configurable."""
        return "CHF"
