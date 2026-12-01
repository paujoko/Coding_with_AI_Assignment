"""WebServer: local HTTP server, static files and JSON API.

Trace: REQ-001, REQ-002, REQ-005, REQ-006, REQ-016, REQ-019, REQ-020
"""
from __future__ import annotations

import json
import sys
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .calculator import BalanceCalculator
from .ledger import Ledger
from .models import Expense, Repayment, ValidationError
from .money import Money

_STATIC = Path(__file__).parent / "static"
_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
}

Response = tuple[int, str, bytes]


def _to_int(value: object) -> int | None:
    try:
        return int(str(value).strip())
    except ValueError:
        return None


def _signed(cents: int) -> str:
    return ("+" if cents > 0 else "") + Money.format(cents)


class WebServer:
    """Serves the pages and the JSON API on 127.0.0.1."""

    host = "127.0.0.1"
    defaultPort = 8000
    portsToTry = 10

    def __init__(self, ledger: Ledger, check: bool = False) -> None:
        self._ledger = ledger
        self._check = check
        self._calculator = BalanceCalculator(ledger)

    def start(self, explicitPort: str | int | None = None) -> None:
        """Run the server (or, with check, request the main page once and exit)."""
        port_number: int | None = None
        if explicitPort is not None:
            try:
                port_number = self._parse_port(explicitPort)
            except ValueError as exc:
                print(str(exc))
                sys.exit(2)
        httpd = self.bindFirstFreePort(port_number)
        if httpd is None:
            if port_number is not None:
                print(f"Port {port_number} is in use")
            else:
                first = self.defaultPort
                print(f"Ports {first} to {first + self.portsToTry - 1} are in use")
            sys.exit(1)
        httpd.app = self
        port = httpd.server_address[1]
        if port_number is None and port != self.defaultPort:
            print(f"Port {self.defaultPort} is in use, using {port} instead.")
        if self._check:
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            try:
                with urllib.request.urlopen(f"http://{self.host}:{port}/", timeout=5) as reply:
                    status = reply.status
            finally:
                httpd.shutdown()
                httpd.server_close()
            print(f"GET / -> {status}")
            sys.exit(0 if status == 200 else 1)
        print(f"Running at http://{self.host}:{port}/")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("Stopped")
        finally:
            httpd.server_close()

    def bindFirstFreePort(self, explicitPort: int | None = None) -> HTTPServer | None:
        """Bind 127.0.0.1 on the first free candidate port; None when none could be bound."""
        for port in self._candidate_ports(explicitPort):
            try:
                return _Server((self.host, port), _Handler)
            except OSError:
                continue
        return None

    def handle(self, request: dict) -> Response:
        """Handle one request dict (method, path, body) and return (status, type, bytes)."""
        method = request.get("method", "GET")
        path = str(request.get("path", "/")).split("?")[0]
        body = request.get("body", b"") or b""
        try:
            if path.startswith("/api/"):
                return self._api(method, path, body)
            if method != "GET":
                return self._json(405, {"errors": [{"field": "_", "message": "Method not allowed."}]})
            return self._static(path)
        except Exception as exc:  # keep the server alive
            return self._json(500, {"errors": [{"field": "_", "message": f"Something went wrong: {exc}"}]})

    # ---- helpers -------------------------------------------------------
    def _parse_port(self, text: str | int) -> int:
        """Return the port for text; raise ValueError unless it is a whole number 1 to 65535."""
        raw = str(text).strip()
        if not raw.isascii() or not raw.isdigit() or not 1 <= int(raw) <= 65535:
            raise ValueError(f"Invalid port '{raw}': use a whole number from 1 to 65535.")
        return int(raw)

    def _candidate_ports(self, explicitPort: int | None = None) -> list[int]:
        """Only the explicit port, or the default port and the next nine."""
        if explicitPort is not None:
            return [explicitPort]
        last = min(self.defaultPort + self.portsToTry, 65536)
        return list(range(self.defaultPort, last))

    def _json(self, status: int, payload: object) -> Response:
        return status, "application/json; charset=utf-8", json.dumps(payload).encode("utf-8")

    def _errors(self, errors: list[ValidationError]) -> Response:
        return self._json(400, {"errors": [{"field": e.field, "message": e.message} for e in errors]})

    def _static(self, path: str) -> Response:
        name = "index.html" if path in ("/", "/index.html") else path.rsplit("/", 1)[-1]
        target = _STATIC / name
        if name != Path(name).name or target.suffix not in _TYPES or not target.is_file():
            return 404, "text/plain; charset=utf-8", b"Not found"
        return 200, _TYPES[target.suffix], target.read_bytes()

    def _state(self) -> dict:
        ledger = self._ledger
        members = ledger.listMembers()
        names = {m.id: m.name for m in members}
        expenses = []
        for e in ledger.listExpenses():
            expenses.append({
                "id": e.id,
                "description": e.description,
                "amount": Money.format(e.amountCents),
                "date": e.date,
                "payer": names.get(e.payerId, "?"),
                "participants": [names.get(i, "?") for i in sorted(e.participantIds)],
                "shares": [
                    {"name": names.get(i, "?"), "amount": Money.format(c)}
                    for i, c in sorted(e.shares().items())
                ],
            })
        repayments = [
            {
                "id": r.id,
                "payer": names.get(r.payerId, "?"),
                "receiver": names.get(r.receiverId, "?"),
                "amount": Money.format(r.amountCents),
                "date": r.date,
            }
            for r in ledger.listRepayments()
        ]
        balances = self._calculator.balances()
        total = ledger.totalSpent()
        return {
            "members": [{"id": m.id, "name": m.name} for m in members],
            "expenses": expenses,
            "repayments": repayments,
            "balances": [
                {"id": m.id, "name": m.name, "amount": _signed(balances.get(m.id, 0)), "cents": balances.get(m.id, 0)}
                for m in members
            ],
            "total": Money.format(total),
            "suggestions": [
                {
                    "from": names.get(p.fromId, "?"),
                    "to": names.get(p.toId, "?"),
                    "amount": Money.format(p.amountCents),
                }
                for p in self._calculator.suggestPayments()
            ],
        }

    def _amount(self, data: dict) -> tuple[int | None, ValidationError | None]:
        try:
            return Money.parse(data.get("amount")), None
        except ValueError as exc:
            return None, ValidationError("amount", str(exc))

    @staticmethod
    def _merge(errors: list[ValidationError], parse_error: ValidationError | None) -> list[ValidationError]:
        if parse_error is None:
            return errors
        return [e for e in errors if e.field != "amount"] + [parse_error]

    def _api(self, method: str, path: str, body: bytes) -> Response:
        parts = path.strip("/").split("/")  # ["api", resource, id?]
        resource = parts[1] if len(parts) > 1 else ""
        if method == "GET" and path == "/api/state":
            return self._json(200, self._state())
        if method == "DELETE" and len(parts) == 3 and resource in ("expenses", "repayments"):
            item_id = _to_int(parts[2])
            if item_id is None:
                return self._json(404, {"errors": [{"field": "_", "message": "Not found."}]})
            if resource == "expenses":
                found = self._ledger.deleteExpense(item_id)
            else:
                found = self._ledger.deleteRepayment(item_id)
            if not found:
                return self._json(404, {"errors": [{"field": "_", "message": "Not found."}]})
            return self._json(200, self._state())
        if method == "POST" and len(parts) == 2 and resource in ("members", "expenses", "repayments"):
            try:
                data = json.loads(body.decode("utf-8") or "{}")
            except ValueError:
                data = None
            if not isinstance(data, dict):
                return self._errors([ValidationError("_", "The request could not be read.")])
            return self._post(resource, data)
        return self._json(404, {"errors": [{"field": "_", "message": "Not found."}]})

    def _post(self, resource: str, data: dict) -> Response:
        if resource == "members":
            errors = self._ledger.addMember(data.get("name", ""))
            return self._errors(errors) if errors else self._json(201, self._state())
        cents, parse_error = self._amount(data)
        if resource == "expenses":
            raw_ids = data.get("participantIds", [])
            if not isinstance(raw_ids, list):
                raw_ids = []
            participants = [(_to_int(v) if _to_int(v) is not None else -1) for v in raw_ids]
            result = self._ledger.addExpense(
                str(data.get("description", "")),
                cents,
                _to_int(data.get("payerId")),
                str(data.get("date", "")),
                participants,
            )
            if isinstance(result, Expense) and parse_error is None:
                return self._json(201, self._state())
        else:
            result = self._ledger.addRepayment(
                _to_int(data.get("payerId")),
                _to_int(data.get("receiverId")),
                cents,
                str(data.get("date", "")),
            )
            if isinstance(result, Repayment) and parse_error is None:
                return self._json(201, self._state())
        errors = result if isinstance(result, list) else []
        return self._errors(self._merge(errors, parse_error))


class _Server(HTTPServer):
    """HTTP server that refuses to share a port."""

    allow_reuse_address = False
    app: WebServer


class _Handler(BaseHTTPRequestHandler):
    server: _Server

    def _dispatch(self) -> None:
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        status, content_type, payload = self.server.app.handle(
            {"method": self.command, "path": self.path, "body": body}
        )
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:
        self._dispatch()

    def do_POST(self) -> None:
        self._dispatch()

    def do_DELETE(self) -> None:
        self._dispatch()

    def log_message(self, format: str, *args: object) -> None:
        return
