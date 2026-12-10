"""JSON API and static file serving, independent of the HTTP server.

Implements: ApiHandler (handle, serveStatic).
Trace: REQ-001, REQ-002, REQ-003, REQ-005, REQ-006, REQ-008, REQ-009, REQ-010, REQ-011,
REQ-013, REQ-014, REQ-015, REQ-016, REQ-022, REQ-023
"""
import json
import traceback
from datetime import date, datetime
from http.cookies import SimpleCookie
from pathlib import Path
from typing import Any, Mapping

from . import timeutil
from .auth import AuthService
from .availability_service import AvailabilityService
from .block_service import BlockService
from .booking_service import BookingService
from .config import Config, court_name
from .errors import _ServiceError, refuse
from .models import Block, User
from .notice_service import NoticeService
from .report_service import ReportService
from .waiting_service import WaitingListService

Response = tuple[int, dict[str, str], bytes]

_STATIC = Path(__file__).resolve().parent / "static"
_PROTECTED_PAGES = {"app.html"}
_TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
          ".js": "application/javascript; charset=utf-8", ".json": "application/json"}


def _json(status: int, payload: Any, headers: dict[str, str] | None = None) -> Response:
    head = {"Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store"}
    head.update(headers or {})
    return status, head, json.dumps(payload).encode()


def _body(request: Mapping[str, Any]) -> dict[str, Any]:
    raw = request.get("body") or b""
    if not raw:
        return {}
    try:
        data = json.loads(raw)
    except ValueError:
        refuse(400, "The request body is not valid JSON.")
    if not isinstance(data, dict):
        refuse(400, "The request body must be a JSON object.")
    return data


def _int(value: Any, name: str) -> int:
    if isinstance(value, bool):
        refuse(400, f"{name} must be a number.")
    try:
        return int(value)
    except (TypeError, ValueError):
        refuse(400, f"{name} must be a number.")


def _datetime(value: Any, name: str) -> datetime:
    if not isinstance(value, str):
        refuse(400, f"{name} is required.")
    try:
        return datetime.fromisoformat(value.strip()).replace(tzinfo=None)
    except ValueError:
        refuse(400, f"{name} is not a valid date and time.")


def _date(value: Any, name: str, default: date | None = None) -> date:
    if value is None and default is not None:
        return default
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        refuse(400, f"{name} is not a valid date (use YYYY-MM-DD).")


def _user_json(user: User) -> dict[str, Any]:
    return {"id": user.id, "username": user.username, "role": user.role}


def _block_json(block: Block) -> dict[str, Any]:
    return {"id": block.id, "courtId": block.courtId,
            "courtName": court_name(block.courtId) or f"Court {block.courtId}",
            "start": timeutil.iso(block.start), "end": timeutil.iso(block.end), "reason": block.reason}


def _token(request: Mapping[str, Any]) -> str | None:
    header = (request.get("headers") or {}).get("cookie")
    if not header:
        return None
    cookie: SimpleCookie = SimpleCookie()
    try:
        cookie.load(header)
    except Exception:
        return None
    morsel = cookie.get("session")
    return morsel.value if morsel else None


class ApiHandler:
    """Routes a request dict to the services and returns (status, headers, body).

    A request is a dict with method, path, query (dict), headers (lower-case keys), body (bytes).
    """

    def __init__(self, auth: AuthService, bookings: BookingService, waiting: WaitingListService,
                 notices: NoticeService, blocks: BlockService, availability: AvailabilityService,
                 reports: ReportService) -> None:
        self.auth = auth
        self.bookings = bookings
        self.waiting = waiting
        self.notices = notices
        self.blocks = blocks
        self.availability = availability
        self.reports = reports

    def handle(self, request: Mapping[str, Any]) -> Response:
        try:
            path = request["path"]
            if path.startswith("/api/"):
                return self._api(request)
            if request["method"] not in ("GET", "HEAD"):
                return _json(405, {"error": "Method not allowed."})
            if path.strip("/") in _PROTECTED_PAGES:
                try:
                    self._authenticate(request)
                except _ServiceError:
                    return 302, {"Location": "/", "Cache-Control": "no-store"}, b""
            return self.serveStatic(path)
        except _ServiceError as error:
            return _json(error.status, {"error": error.message})
        except Exception:
            traceback.print_exc()
            return _json(500, {"error": "Internal server error."})

    def _authenticate(self, request: Mapping[str, Any]) -> User:
        user = self.auth.currentUser(_token(request))
        if user is None:
            refuse(401, "Please sign in first.")
        return user

    def serveStatic(self, path: str) -> Response:
        name = "index.html" if path in ("", "/") else path.lstrip("/")
        target = (_STATIC / name).resolve()
        if _STATIC.resolve() not in target.parents or not target.is_file():
            return 404, {"Content-Type": "text/plain; charset=utf-8"}, b"Not found"
        headers = {"Content-Type": _TYPES.get(target.suffix, "application/octet-stream"),
                   "Cache-Control": "no-store"}
        return 200, headers, target.read_bytes()

    # -- API routing -------------------------------------------------------
    def _api(self, request: Mapping[str, Any]) -> Response:
        method = request["method"]
        segs = [s for s in request["path"].split("/") if s][1:]
        query = request.get("query") or {}
        if method == "POST" and segs == ["register"]:
            data = _body(request)
            user = self.auth.register(data.get("username"), data.get("password"))
            return _json(201, _user_json(user))
        if method == "POST" and segs == ["signin"]:
            data = _body(request)
            session = self.auth.signIn(data.get("username"), data.get("password"))
            user = self.auth.currentUser(session.token)
            assert user is not None
            cookie = f"session={session.token}; Path=/; HttpOnly; SameSite=Strict"
            return _json(200, _user_json(user), {"Set-Cookie": cookie})
        user = self._authenticate(request)
        if method == "POST" and segs == ["signout"]:
            self.auth.signOut(_token(request) or "")
            return _json(200, {"ok": True}, {"Set-Cookie": "session=; Path=/; Max-Age=0; HttpOnly; SameSite=Strict"})
        if method == "GET" and segs == ["me"]:
            info = _user_json(user)
            info.update({"pollSeconds": Config.POLL_INTERVAL_SECONDS, "openHour": Config.OPEN_HOUR,
                         "closeHour": Config.CLOSE_HOUR, "weeklyLimit": Config.WEEKLY_LIMIT,
                         "cutoffHours": Config.CANCEL_CUTOFF_HOURS,
                         "windowDays": Config.BOOKING_WINDOW_DAYS,
                         "courts": [{"id": c.id, "name": c.name} for c in Config.courts()]})
            return _json(200, info)
        if method == "GET" and segs == ["availability"]:
            day = _date(query.get("date"), "date", default=timeutil.now().date())
            cells = self.availability.getGrid(day, user)
            return _json(200, {"date": day.isoformat(), "cells": cells})
        if segs == ["bookings"] and method == "POST":
            data = _body(request)
            booking = self.bookings.book(user, _int(data.get("courtId"), "courtId"),
                                         _datetime(data.get("start"), "start"))
            return _json(201, {"id": booking.id, "courtId": booking.courtId,
                               "start": timeutil.iso(booking.start), "status": booking.status})
        if len(segs) == 2 and segs[0] == "bookings" and method == "DELETE":
            self.bookings.cancel(user, _int(segs[1], "id"))
            return _json(200, {"ok": True})
        if segs == ["mine"] and method == "GET":
            return _json(200, {"items": self.bookings.listMine(user)})
        if segs == ["waiting"] and method == "POST":
            data = _body(request)
            entry = self.waiting.join(user, _int(data.get("courtId"), "courtId"),
                                      _datetime(data.get("start"), "start"))
            return _json(201, {"id": entry.id, "courtId": entry.courtId,
                               "start": timeutil.iso(entry.start),
                               "position": entry.position})
        if len(segs) == 2 and segs[0] == "waiting" and method == "DELETE":
            self.waiting.leave(user, _int(segs[1], "id"))
            return _json(200, {"ok": True})
        if segs == ["notices"] and method == "GET":
            return _json(200, {"notices": self.notices.listUndismissed(user)})
        if len(segs) == 3 and segs[0] == "notices" and segs[2] == "dismiss" and method == "POST":
            self.notices.dismiss(user, _int(segs[1], "id"))
            return _json(200, {"ok": True})
        if segs == ["blocks"] and method == "POST":
            data = _body(request)
            block = self.blocks.createBlock(user, _int(data.get("courtId"), "courtId"),
                                            _datetime(data.get("start"), "start"),
                                            _datetime(data.get("end"), "end"), data.get("reason"))
            return _json(201, _block_json(block))
        if segs == ["blocks"] and method == "GET":
            return _json(200, {"blocks": [_block_json(b) for b in self.blocks.listBlocks(user)]})
        if len(segs) == 2 and segs[0] == "blocks" and method == "DELETE":
            self.blocks.removeBlock(user, _int(segs[1], "id"))
            return _json(200, {"ok": True})
        if segs == ["report"] and method == "GET":
            today = timeutil.now().date()
            rows = self.reports.usage(user, _date(query.get("from"), "from", default=today),
                                      _date(query.get("to"), "to", default=today))
            return _json(200, {"rows": rows})
        return _json(404, {"error": "Not found."})
