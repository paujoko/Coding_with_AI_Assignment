"""Refusal error shared by services and the API layer.

Implements: error path of every sequence diagram (refused / 400 / 403 / 409).
Trace: REQ-003, REQ-006, REQ-007, REQ-009, REQ-010, REQ-013, REQ-019, REQ-021
"""
from typing import NoReturn


class _ServiceError(Exception):
    """A request was refused; carries the HTTP status and a clear message."""

    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


def refuse(status: int, message: str) -> NoReturn:
    """Refuse the current request."""
    raise _ServiceError(status, message)
