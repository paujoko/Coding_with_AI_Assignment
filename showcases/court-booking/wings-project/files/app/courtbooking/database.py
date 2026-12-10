"""SQLite data access.

Implements: class Database (one serialised connection, BEGIN IMMEDIATE transactions,
partial unique index on active bookings). Private helpers beyond the class diagram are
prefixed with an underscore.
Trace: REQ-002, REQ-004, REQ-007, REQ-012, REQ-015, REQ-017, REQ-018, REQ-019
"""
import secrets
import sqlite3
import threading
from contextlib import contextmanager
from datetime import date, datetime, time, timedelta
from typing import Any, Iterator

from . import timeutil
from .config import Config
from .models import Block, Booking, PromotionNotice, Session, User, WaitingEntry

_SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT NOT NULL UNIQUE COLLATE NOCASE,
  passwordHash TEXT NOT NULL,
  role TEXT NOT NULL CHECK(role IN ('member','admin')));
CREATE TABLE IF NOT EXISTS sessions(
  token TEXT PRIMARY KEY,
  userId INTEGER NOT NULL REFERENCES users(id));
CREATE TABLE IF NOT EXISTS bookings(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  userId INTEGER NOT NULL REFERENCES users(id),
  courtId INTEGER NOT NULL,
  start TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'active',
  cancelReason TEXT,
  cancelledByBlockId INTEGER);
CREATE UNIQUE INDEX IF NOT EXISTS ux_booking_active
  ON bookings(courtId, start) WHERE status = 'active';
CREATE INDEX IF NOT EXISTS ix_booking_user ON bookings(userId, start);
CREATE INDEX IF NOT EXISTS ix_booking_start ON bookings(start);
CREATE TABLE IF NOT EXISTS blocks(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  courtId INTEGER NOT NULL,
  start TEXT NOT NULL,
  endTime TEXT NOT NULL,
  reason TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS ix_blocks_court ON blocks(courtId, start);
CREATE TABLE IF NOT EXISTS waiting(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  userId INTEGER NOT NULL REFERENCES users(id),
  courtId INTEGER NOT NULL,
  start TEXT NOT NULL,
  createdAt TEXT NOT NULL,
  UNIQUE(userId, courtId, start));
CREATE INDEX IF NOT EXISTS ix_waiting_slot ON waiting(courtId, start);
CREATE TABLE IF NOT EXISTS notices(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  userId INTEGER NOT NULL REFERENCES users(id),
  bookingId INTEGER NOT NULL REFERENCES bookings(id),
  dismissed INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS ix_notices_user ON notices(userId);
"""


def _iso(value: datetime) -> str:
    return timeutil.iso(value)


def _bounds(day: date) -> tuple[str, str]:
    low = datetime.combine(day, time.min)
    return _iso(low), _iso(low + timedelta(days=1))


def _user(row: sqlite3.Row | None) -> User | None:
    if row is None:
        return None
    return User(id=row["id"], username=row["username"], passwordHash=row["passwordHash"], role=row["role"])


def _booking(row: sqlite3.Row | None) -> Booking | None:
    if row is None:
        return None
    return Booking(id=row["id"], start=datetime.fromisoformat(row["start"]), status=row["status"],
                   cancelReason=row["cancelReason"], cancelledByBlockId=row["cancelledByBlockId"],
                   userId=row["userId"], courtId=row["courtId"])


def _block(row: sqlite3.Row) -> Block:
    return Block(id=row["id"], start=datetime.fromisoformat(row["start"]),
                 end=datetime.fromisoformat(row["endTime"]), reason=row["reason"], courtId=row["courtId"])


def _waiting(row: sqlite3.Row | None) -> WaitingEntry | None:
    if row is None:
        return None
    return WaitingEntry(id=row["id"], start=datetime.fromisoformat(row["start"]),
                        createdAt=datetime.fromisoformat(row["createdAt"]),
                        userId=row["userId"], courtId=row["courtId"])


def _notice(row: sqlite3.Row) -> PromotionNotice:
    return PromotionNotice(id=row["id"], dismissed=bool(row["dismissed"]),
                           userId=row["userId"], bookingId=row["bookingId"])


class Database:
    """All SQL of the system behind one serialised connection."""

    def __init__(self) -> None:
        self._conn: sqlite3.Connection | None = None
        self._lock = threading.RLock()
        self._depth = 0

    # -- infrastructure ---------------------------------------------------
    def open(self, path: str) -> None:
        conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.execute("PRAGMA busy_timeout=5000")
        self._conn = conn

    def initSchema(self) -> None:
        with self._lock:
            assert self._conn is not None
            self._conn.executescript(_SCHEMA)

    @contextmanager
    def transaction(self) -> Iterator[None]:
        """BEGIN IMMEDIATE on the one connection; re-entrant (inner calls join the outer one)."""
        with self._lock:
            assert self._conn is not None
            if self._depth > 0:
                yield
                return
            self._conn.execute("BEGIN IMMEDIATE")
            self._depth = 1
            try:
                yield
            except BaseException:
                self._conn.execute("ROLLBACK")
                raise
            else:
                self._conn.execute("COMMIT")
            finally:
                self._depth = 0

    def _run(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Cursor:
        with self._lock:
            assert self._conn is not None
            return self._conn.execute(sql, params)

    def _all(self, sql: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        with self._lock:
            return self._run(sql, params).fetchall()

    def _one(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Row | None:
        with self._lock:
            return self._run(sql, params).fetchone()

    # -- users and sessions ----------------------------------------------
    def insertUser(self, username: str, passwordHash: str, role: str) -> User:
        cur = self._run("INSERT INTO users(username, passwordHash, role) VALUES(?,?,?)",
                        (username, passwordHash, role))
        return User(id=int(cur.lastrowid or 0), username=username, passwordHash=passwordHash, role=role)

    def findUser(self, username: str) -> User | None:
        return _user(self._one("SELECT * FROM users WHERE username = ?", (username,)))

    def _findUserById(self, userId: int) -> User | None:
        """Private helper: resolve the user of a session."""
        return _user(self._one("SELECT * FROM users WHERE id = ?", (userId,)))

    def countAdmins(self) -> int:
        row = self._one("SELECT COUNT(*) AS n FROM users WHERE role = 'admin'")
        return int(row["n"]) if row else 0

    def insertSession(self, userId: int) -> Session:
        token = secrets.token_urlsafe(32)
        self._run("INSERT INTO sessions(token, userId) VALUES(?,?)", (token, userId))
        return Session(token=token, userId=userId)

    def findSession(self, token: str) -> Session | None:
        row = self._one("SELECT * FROM sessions WHERE token = ?", (token,))
        return Session(token=row["token"], userId=row["userId"]) if row else None

    def deleteSession(self, token: str) -> None:
        self._run("DELETE FROM sessions WHERE token = ?", (token,))

    # -- bookings ---------------------------------------------------------
    def findBooking(self, bookingId: int) -> Booking | None:
        return _booking(self._one("SELECT * FROM bookings WHERE id = ?", (bookingId,)))

    def findActiveBooking(self, courtId: int, start: datetime) -> Booking | None:
        return _booking(self._one(
            "SELECT * FROM bookings WHERE courtId = ? AND start = ? AND status = 'active'",
            (courtId, _iso(start))))

    def insertBooking(self, userId: int, courtId: int, start: datetime) -> Booking:
        """Raises sqlite3.IntegrityError when the slot already has an active booking."""
        cur = self._run("INSERT INTO bookings(userId, courtId, start, status) VALUES(?,?,?, 'active')",
                        (userId, courtId, _iso(start)))
        return Booking(id=int(cur.lastrowid or 0), start=start, status="active", cancelReason=None,
                       cancelledByBlockId=None, userId=userId, courtId=courtId)

    def markCancelled(self, bookingId: int, reason: str, blockId: int | None) -> bool:
        cur = self._run(
            "UPDATE bookings SET status = 'cancelled', cancelReason = ?, cancelledByBlockId = ? "
            "WHERE id = ? AND status = 'active'", (reason, blockId, bookingId))
        return cur.rowcount == 1

    def countActiveBookings(self, userId: int, weekStart: date) -> int:
        low, _ = _bounds(weekStart)
        _, high = _bounds(weekStart + timedelta(days=6))
        row = self._one(
            "SELECT COUNT(*) AS n FROM bookings WHERE userId = ? AND status = 'active' "
            "AND start >= ? AND start < ? AND start > ?", (userId, low, high, _iso(timeutil.now())))
        return int(row["n"]) if row else 0

    def listBookingsForUser(self, userId: int) -> list[Booking]:
        """Upcoming active bookings plus upcoming bookings cancelled by a block."""
        rows = self._all(
            "SELECT * FROM bookings WHERE userId = ? AND start > ? AND "
            "(status = 'active' OR cancelReason = 'maintenance') ORDER BY start",
            (userId, _iso(timeutil.now())))
        return [b for b in (_booking(r) for r in rows) if b]

    def listBookings(self, date: date) -> list[Booking]:
        """Active bookings that start on the given date."""
        low, high = _bounds(date)
        rows = self._all("SELECT * FROM bookings WHERE start >= ? AND start < ? AND status = 'active'",
                         (low, high))
        return [b for b in (_booking(r) for r in rows) if b]

    def findActiveBookingsInRange(self, courtId: int, start: datetime, end: datetime) -> list[Booking]:
        rows = self._all(
            "SELECT * FROM bookings WHERE courtId = ? AND start >= ? AND start < ? AND status = 'active'",
            (courtId, _iso(start), _iso(end)))
        return [b for b in (_booking(r) for r in rows) if b]

    # -- blocks -----------------------------------------------------------
    def isBlocked(self, courtId: int, start: datetime) -> bool:
        row = self._one("SELECT 1 FROM blocks WHERE courtId = ? AND start <= ? AND endTime > ? LIMIT 1",
                        (courtId, _iso(start), _iso(start)))
        return row is not None

    def _findOverlappingBlocks(self, courtId: int, start: datetime, end: datetime) -> list[Block]:
        """Private helper: blocks of that court that overlap the given range."""
        rows = self._all("SELECT * FROM blocks WHERE courtId = ? AND start < ? AND endTime > ?",
                         (courtId, _iso(end), _iso(start)))
        return [_block(r) for r in rows]

    def insertBlock(self, courtId: int, start: datetime, end: datetime, reason: str) -> Block:
        cur = self._run("INSERT INTO blocks(courtId, start, endTime, reason) VALUES(?,?,?,?)",
                        (courtId, _iso(start), _iso(end), reason))
        return Block(id=int(cur.lastrowid or 0), start=start, end=end, reason=reason, courtId=courtId)

    def deleteBlock(self, blockId: int) -> bool:
        return self._run("DELETE FROM blocks WHERE id = ?", (blockId,)).rowcount == 1

    def listBlocks(self, date: date | None = None) -> list[Block]:
        """Blocks touching the date; with no date, all blocks that have not ended yet."""
        if date is None:
            rows = self._all("SELECT * FROM blocks WHERE endTime > ? ORDER BY start",
                             (_iso(timeutil.now()),))
        else:
            low, high = _bounds(date)
            rows = self._all("SELECT * FROM blocks WHERE start < ? AND endTime > ? ORDER BY start",
                             (high, low))
        return [_block(r) for r in rows]

    # -- waiting lists ----------------------------------------------------
    def insertWaiting(self, userId: int, courtId: int, start: datetime) -> WaitingEntry:
        created = timeutil.now()
        cur = self._run("INSERT INTO waiting(userId, courtId, start, createdAt) VALUES(?,?,?,?)",
                        (userId, courtId, _iso(start), _iso(created)))
        return WaitingEntry(id=int(cur.lastrowid or 0), start=start, createdAt=created,
                            userId=userId, courtId=courtId)

    def findWaiting(self, userId: int, courtId: int, start: datetime) -> WaitingEntry | None:
        return _waiting(self._one("SELECT * FROM waiting WHERE userId = ? AND courtId = ? AND start = ?",
                                  (userId, courtId, _iso(start))))

    def countWaitingBefore(self, courtId: int, start: datetime, entryId: int) -> int:
        """Queue position of an entry: one-based, counting entries of the same slot up to it."""
        row = self._one("SELECT COUNT(*) AS n FROM waiting WHERE courtId = ? AND start = ? AND id <= ?",
                        (courtId, _iso(start), entryId))
        return int(row["n"]) if row else 0

    def listWaiting(self, courtId: int, start: datetime) -> list[WaitingEntry]:
        rows = self._all("SELECT * FROM waiting WHERE courtId = ? AND start = ? ORDER BY id",
                         (courtId, _iso(start)))
        return [w for w in (_waiting(r) for r in rows) if w]

    def listWaitingForDate(self, date: date | None = None, userId: int | None = None) -> list[WaitingEntry]:
        """Waiting entries in queue order; date None means all upcoming slots; userId filters."""
        sql = "SELECT * FROM waiting WHERE 1 = 1"
        params: list[Any] = []
        if date is None:
            sql += " AND start > ?"
            params.append(_iso(timeutil.now()))
        else:
            low, high = _bounds(date)
            sql += " AND start >= ? AND start < ?"
            params += [low, high]
        if userId is not None:
            sql += " AND userId = ?"
            params.append(userId)
        rows = self._all(sql + " ORDER BY id", tuple(params))
        return [w for w in (_waiting(r) for r in rows) if w]

    def deleteWaiting(self, entryId: int, userId: int | None = None) -> bool:
        """Delete an entry; with userId only when it belongs to that user. True if a row went."""
        if userId is None:
            cur = self._run("DELETE FROM waiting WHERE id = ?", (entryId,))
        else:
            cur = self._run("DELETE FROM waiting WHERE id = ? AND userId = ?", (entryId, userId))
        return cur.rowcount == 1

    def deleteWaitingInRange(self, courtId: int, start: datetime, end: datetime) -> None:
        self._run("DELETE FROM waiting WHERE courtId = ? AND start >= ? AND start < ?",
                  (courtId, _iso(start), _iso(end)))

    def deletePastWaiting(self) -> None:
        self._run("DELETE FROM waiting WHERE start <= ?", (_iso(timeutil.now()),))

    # -- notices ----------------------------------------------------------
    def insertNotice(self, userId: int, bookingId: int) -> PromotionNotice:
        cur = self._run("INSERT INTO notices(userId, bookingId, dismissed) VALUES(?,?,0)", (userId, bookingId))
        return PromotionNotice(id=int(cur.lastrowid or 0), dismissed=False, userId=userId, bookingId=bookingId)

    def listNotices(self, userId: int) -> list[PromotionNotice]:
        rows = self._all("SELECT * FROM notices WHERE userId = ? ORDER BY id", (userId,))
        return [_notice(r) for r in rows]

    def markDismissed(self, noticeId: int, userId: int) -> bool:
        cur = self._run("UPDATE notices SET dismissed = 1 WHERE id = ? AND userId = ? AND dismissed = 0",
                        (noticeId, userId))
        return cur.rowcount == 1

    # -- report -----------------------------------------------------------
    def countBookedHours(self, courtId: int, fromDate: date, toDate: date) -> int:
        low, _ = _bounds(fromDate)
        _, high = _bounds(toDate)
        row = self._one("SELECT COUNT(*) AS n FROM bookings WHERE courtId = ? AND status = 'active' "
                        "AND start >= ? AND start < ?", (courtId, low, high))
        return int(row["n"]) if row else 0

    def countBlockedHours(self, courtId: int, fromDate: date, toDate: date) -> int:
        """Blocked hours inside opening hours between the two dates (inclusive)."""
        low, _ = _bounds(fromDate)
        _, high = _bounds(toDate)
        rows = self._all("SELECT * FROM blocks WHERE courtId = ? AND start < ? AND endTime > ?",
                         (courtId, high, low))
        total = timedelta()
        for row in rows:
            block = _block(row)
            day = max(block.start.date(), fromDate)
            last = min(block.end.date(), toDate)
            while day <= last:
                opens = datetime.combine(day, time(Config.OPEN_HOUR))
                closes = datetime.combine(day, time(Config.CLOSE_HOUR))
                total += max(timedelta(), min(block.end, closes) - max(block.start, opens))
                day += timedelta(days=1)
        return int(total.total_seconds() // 3600)
