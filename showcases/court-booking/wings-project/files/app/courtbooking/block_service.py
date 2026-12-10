"""Admin blocks.

Implements: BlockService (createBlock, removeBlock, listBlocks).
Trace: REQ-008, REQ-013, REQ-014
"""
from datetime import datetime

from .auth import AuthService
from .database import Database
from .errors import refuse
from .models import Block, User
from .policies import BlockPolicy


class BlockService:
    """Create, remove and list blocks; admin only."""

    def __init__(self, db: Database, auth: AuthService, policy: BlockPolicy) -> None:
        self.db = db
        self.auth = auth
        self.policy = policy

    def createBlock(self, user: User, courtId: int, start: datetime, end: datetime, reason: str) -> Block:
        self.auth.requireAdmin(user)
        reason = reason.strip() if isinstance(reason, str) and reason.strip() else "maintenance"
        with self.db.transaction():
            self.policy.checkRange(courtId, start, end)
            block = self.db.insertBlock(courtId, start, end, reason)
            for booking in self.db.findActiveBookingsInRange(courtId, start, end):
                self.db.markCancelled(booking.id, "maintenance", block.id)  # no cutoff for blocks
            self.db.deleteWaitingInRange(courtId, start, end)
            return block

    def removeBlock(self, user: User, blockId: int) -> None:
        self.auth.requireAdmin(user)
        if not self.db.deleteBlock(blockId):
            refuse(404, "No such block.")

    def listBlocks(self, user: User) -> list[Block]:
        self.auth.requireAdmin(user)
        return self.db.listBlocks(None)
