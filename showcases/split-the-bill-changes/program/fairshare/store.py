"""Store: persistence of members, expenses and repayments in a JSON file.

Trace: REQ-017
"""
from __future__ import annotations

import json
import os
from dataclasses import asdict
from pathlib import Path

from .models import Expense, Member, Repayment

_KINDS = {"member": "members", "expense": "expenses", "repayment": "repayments"}


class Store:
    """Keeps only integer cents and ids on disk; shares are never stored."""

    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)
        self._data: dict[str, list[dict]] = {"members": [], "expenses": [], "repayments": []}

    def loadAll(self) -> tuple[list[Member], list[Expense], list[Repayment]]:
        """Read the file (if any) and return members, expenses, repayments."""
        if self._path.exists():
            raw = json.loads(self._path.read_text(encoding="utf-8"))
            for key in self._data:
                self._data[key] = list(raw.get(key, []))
        members = [Member(**i) for i in self._data["members"]]
        expenses = [Expense(**i) for i in self._data["expenses"]]
        repayments = [Repayment(**i) for i in self._data["repayments"]]
        return members, expenses, repayments

    def saveMember(self, member: Member) -> None:
        self._upsert("members", asdict(member))

    def saveExpense(self, expense: Expense) -> None:
        self._upsert("expenses", asdict(expense))

    def saveRepayment(self, repayment: Repayment) -> None:
        self._upsert("repayments", asdict(repayment))

    def delete(self, kind: str, id: int) -> None:
        key = _KINDS[kind]
        self._data[key] = [i for i in self._data[key] if i["id"] != id]
        self._write()

    def _upsert(self, key: str, record: dict) -> None:
        items = self._data[key]
        for index, item in enumerate(items):
            if item["id"] == record["id"]:
                items[index] = record
                break
        else:
            items.append(record)
        self._write()

    def _write(self) -> None:
        temp = self._path.with_suffix(self._path.suffix + ".tmp")
        temp.write_text(json.dumps(self._data, indent=1), encoding="utf-8")
        os.replace(temp, self._path)
