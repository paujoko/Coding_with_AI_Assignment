"""BalanceCalculator: net balances and suggested payments.

Trace: REQ-011, REQ-012
"""
from __future__ import annotations

from .ledger import Ledger
from .models import Payment
from .planner import SettlementPlanner


class BalanceCalculator:
    """Reads members, expenses and repayments from the Ledger."""

    def __init__(self, ledger: Ledger, planner: SettlementPlanner | None = None) -> None:
        self._ledger = ledger
        self._planner = planner or SettlementPlanner()

    def balances(self) -> dict[int, int]:
        """Net balance in cents per member id; the values sum to zero."""
        result = {m.id: 0 for m in self._ledger.listMembers()}
        for expense in self._ledger.listExpenses():
            result[expense.payerId] += expense.amountCents
            for member_id, share in expense.shares().items():
                result[member_id] -= share
        for repayment in self._ledger.listRepayments():
            result[repayment.payerId] += repayment.amountCents
            result[repayment.receiverId] -= repayment.amountCents
        return result

    def suggestPayments(self) -> list[Payment]:
        """Fewest payments that settle all balances (delegates to the planner)."""
        return self._planner.plan(self.balances())
