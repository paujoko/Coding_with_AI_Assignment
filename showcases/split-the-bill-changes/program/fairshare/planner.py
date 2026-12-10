"""SettlementPlanner: fewest payments to settle balances.

Trace: REQ-012
"""
from __future__ import annotations

from .models import Payment

_EXACT_LIMIT = 10


def _split_groups(items: list[tuple[int, int]]) -> list[list[tuple[int, int]]]:
    """Split into the largest number of groups whose balances each sum to zero."""
    n = len(items)
    full = (1 << n) - 1
    sums = [0] * (full + 1)
    for mask in range(1, full + 1):
        low = (mask & -mask).bit_length() - 1
        sums[mask] = sums[mask & (mask - 1)] + items[low][1]
    dp = [0] * (full + 1)
    choice = [0] * (full + 1)
    for mask in range(1, full + 1):
        best, pick = -1, 0
        for i in range(n):
            if mask >> i & 1:
                value = dp[mask ^ (1 << i)]
                if value > best:
                    best, pick = value, i
        dp[mask] = best + (1 if sums[mask] == 0 else 0)
        choice[mask] = pick
    order: list[int] = []
    mask = full
    while mask:
        order.append(choice[mask])
        mask ^= 1 << choice[mask]
    order.reverse()
    groups: list[list[tuple[int, int]]] = []
    current: list[tuple[int, int]] = []
    running = 0
    for index in order:
        current.append(items[index])
        running += items[index][1]
        if running == 0:
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    return groups


def _settle_group(group: list[tuple[int, int]]) -> list[Payment]:
    """Repeatedly match the largest debtor with the largest creditor."""
    debtors = {mid: -bal for mid, bal in group if bal < 0}
    creditors = {mid: bal for mid, bal in group if bal > 0}
    payments: list[Payment] = []
    while debtors and creditors:
        debtor = max(debtors, key=lambda k: (debtors[k], -k))
        creditor = max(creditors, key=lambda k: (creditors[k], -k))
        amount = min(debtors[debtor], creditors[creditor])
        payments.append(Payment(debtor, creditor, amount))
        debtors[debtor] -= amount
        creditors[creditor] -= amount
        if debtors[debtor] == 0:
            del debtors[debtor]
        if creditors[creditor] == 0:
            del creditors[creditor]
    return payments


class SettlementPlanner:
    """Computes a minimal list of payments from member balances."""

    def plan(self, balances: dict[int, int]) -> list[Payment]:
        """Return payments that bring every balance to zero."""
        nonzero = sorted((mid, bal) for mid, bal in balances.items() if bal != 0)
        if not nonzero:
            return []
        groups = _split_groups(nonzero) if len(nonzero) <= _EXACT_LIMIT else [nonzero]
        payments: list[Payment] = []
        for group in groups:
            payments.extend(_settle_group(group))
        return payments
