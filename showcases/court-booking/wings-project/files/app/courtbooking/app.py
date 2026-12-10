"""Application start-up and serving.

Implements: class App (main, serve, startPurgeTask) and the Server start-up sequence.
Trace: REQ-001, REQ-004, REQ-017
"""
import argparse
import threading
import time
import traceback
import urllib.error
import urllib.request

from .api import ApiHandler
from .auth import AuthService
from .availability_service import AvailabilityService
from .block_service import BlockService
from .booking_service import BookingService
from .database import Database
from .httpserver import create_server
from .notice_service import NoticeService
from .policies import BlockPolicy, BookingPolicy
from .report_service import ReportService
from .waiting_service import WaitingListService

_HOST = "127.0.0.1"
_DEFAULT_PORT = 8000
_PURGE_SECONDS = 60


def _parse(args: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="courtbooking", description="Tennis club court booking")
    parser.add_argument("--port", type=int, default=None, help="use exactly this port")
    parser.add_argument("--db", default="courtbooking.db", help="SQLite file (default courtbooking.db)")
    parser.add_argument("--admin-user", default=None, help="username of the initial admin (default admin)")
    parser.add_argument("--admin-password", default=None, help="password of the initial admin (default admin)")
    parser.add_argument("--check", action="store_true", help="start, request the main page once, exit")
    return parser.parse_args(args)


class App:
    """Wires the services together and runs the local server."""

    def __init__(self) -> None:
        self.db = Database()
        self.args: argparse.Namespace | None = None
        self.auth = AuthService(self.db)
        self.api: ApiHandler | None = None
        self.waiting: WaitingListService | None = None

    def main(self, args: list[str]) -> int:
        self.args = _parse(args)
        self.db.open(self.args.db)
        self.db.initSchema()
        self._wire()
        assert self.waiting is not None
        username = self.args.admin_user or "admin"
        password = self.args.admin_password or "admin"
        self.auth.ensureInitialAdmin(username, password)
        if self.args.admin_user is None and self.args.admin_password is None:
            print("Notice: the initial admin account uses the default login admin / admin. "
                  "Please change it (use --admin-user and --admin-password on a fresh database).")
        self.waiting.purgePast()
        self.startPurgeTask()
        return self.serve()

    def _wire(self) -> None:
        policy = BookingPolicy(self.db)
        notices = NoticeService(self.db)
        self.waiting = WaitingListService(self.db, policy, notices)
        bookings = BookingService(self.db, policy, self.waiting)
        blocks = BlockService(self.db, self.auth, BlockPolicy(self.db))
        self.api = ApiHandler(self.auth, bookings, self.waiting, notices, blocks,
                              AvailabilityService(self.db), ReportService(self.db, self.auth))

    def startPurgeTask(self) -> None:
        """Periodically delete waiting entries whose slot has passed (REQ-017 keeps the rest)."""
        def loop() -> None:
            while True:
                time.sleep(_PURGE_SECONDS)
                try:
                    assert self.waiting is not None
                    self.waiting.purgePast()
                except Exception:
                    traceback.print_exc()

        threading.Thread(target=loop, name="purge", daemon=True).start()

    def serve(self) -> int:
        assert self.args is not None and self.api is not None
        explicit = self.args.port
        ports = [explicit] if explicit is not None else list(range(_DEFAULT_PORT, _DEFAULT_PORT + 10))
        server = None
        for port in ports:
            try:
                server = create_server(self.api, _HOST, port)
                break
            except OSError:
                continue
        if server is None:
            if explicit is not None:
                print(f"Port {explicit} is in use")
            else:
                print(f"Ports {ports[0]} to {ports[-1]} are in use")
            return 1
        port = server.server_address[1]
        if explicit is None and port != _DEFAULT_PORT:
            print(f"Port {_DEFAULT_PORT} is in use, using {port} instead.")
        url = f"http://{_HOST}:{port}/"
        print(f"Running at {url}", flush=True)
        if self.args.check:
            return self._check(server, url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
        return 0

    def _check(self, server, url: str) -> int:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            try:
                with urllib.request.urlopen(url, timeout=10) as response:
                    status = response.status
            except urllib.error.HTTPError as error:
                status = error.code
            except OSError:
                status = 0
            print(f"Check: GET / returned {status}")
        finally:
            server.shutdown()
            server.server_close()
        return 0 if status == 200 else 1
