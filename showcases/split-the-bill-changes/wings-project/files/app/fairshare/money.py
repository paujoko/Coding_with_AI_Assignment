"""Money: text <-> integer cents (design class Money).

Trace: REQ-006, REQ-016
"""
from __future__ import annotations

import re

_PATTERN = re.compile(r"^([+-]?)(\d+)(?:[.,](\d+))?$")


class Money:
    """Conversion between user text and whole cents."""

    @staticmethod
    def parse(text: object) -> int:
        """Parse text such as '12.50' into cents; raise ValueError with a clear message."""
        if isinstance(text, bool) or text is None:
            raise ValueError("Enter the amount as a number such as 12.50.")
        match = _PATTERN.match(str(text).strip())
        if not match:
            raise ValueError("Enter the amount as a number such as 12.50.")
        sign, whole, decimals = match.groups()
        decimals = decimals or ""
        if len(decimals) > 2:
            raise ValueError("Amount can have at most two decimal places.")
        cents = int(whole) * 100 + int((decimals + "00")[:2])
        return -cents if sign == "-" else cents

    @staticmethod
    def format(cents: int) -> str:
        """Format cents with exactly two decimals."""
        sign = "-" if cents < 0 else ""
        absolute = abs(cents)
        return f"{sign}{absolute // 100}.{absolute % 100:02d}"
