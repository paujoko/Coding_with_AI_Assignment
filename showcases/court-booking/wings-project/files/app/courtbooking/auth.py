"""Accounts, sessions and roles.

Implements: AuthService.
Trace: REQ-002, REQ-003, REQ-004
"""
import hashlib
import hmac
import re
import secrets
import sqlite3

from .database import Database
from .errors import refuse
from .models import Session, User

_ITERATIONS = 200_000
_USERNAME = re.compile(r"^[A-Za-z0-9_.-]{3,30}$")


def _hash(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), _ITERATIONS)
    return f"pbkdf2_sha256${_ITERATIONS}${salt}${digest.hex()}"


class AuthService:
    """Register, sign in and out, resolve the current user."""

    def __init__(self, db: Database) -> None:
        self.db = db

    def register(self, username: str, password: str) -> User:
        if not isinstance(username, str) or not isinstance(password, str):
            refuse(400, "Username and password are required.")
        username = username.strip()
        if not _USERNAME.match(username):
            refuse(400, "Username must be 3 to 30 characters: letters, digits, dot, dash or underscore.")
        if len(password) < 4:
            refuse(400, "Password must be at least 4 characters long.")
        if self.db.findUser(username) is not None:
            refuse(409, "That username is already in use.")
        try:
            return self.db.insertUser(username, _hash(password), "member")
        except sqlite3.IntegrityError:
            refuse(409, "That username is already in use.")

    def signIn(self, username: str, password: str) -> Session:
        user = self.db.findUser(username.strip()) if isinstance(username, str) else None
        if user is None or not isinstance(password, str) or not self._verifyPassword(password, user.passwordHash):
            refuse(401, "Wrong username or password.")
        return self.db.insertSession(user.id)

    def signOut(self, token: str) -> None:
        self.db.deleteSession(token)

    def currentUser(self, token: str | None) -> User | None:
        if not token:
            return None
        session = self.db.findSession(token)
        if session is None:
            return None
        return self.db._findUserById(session.userId)

    def requireAdmin(self, user: User | None) -> None:
        if user is None or user.role != "admin":
            refuse(403, "Only administrators may do this.")

    def ensureInitialAdmin(self, username: str, password: str) -> None:
        if self.db.countAdmins() == 0:
            self.db.insertUser(username, _hash(password), "admin")

    def _verifyPassword(self, password: str, passwordHash: str) -> bool:
        try:
            _, iterations, salt, expected = passwordHash.split("$")
            digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(iterations))
        except ValueError:
            return False
        return hmac.compare_digest(digest.hex(), expected)
