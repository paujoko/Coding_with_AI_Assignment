"""Tests for the court booking app: services, API handlers and SQLite persistence.

Covers REQ-001 to REQ-015, REQ-017, REQ-019 to REQ-023.
"""
import json
import sqlite3
import threading
import urllib.request
from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from courtbooking import timeutil
from courtbooking.api import ApiHandler
from courtbooking.auth import AuthService
from courtbooking.availability_service import AvailabilityService
from courtbooking.block_service import BlockService
from courtbooking.booking_service import BookingService
from courtbooking.config import Config
from courtbooking.database import Database
from courtbooking.errors import _ServiceError
from courtbooking.httpserver import create_server
from courtbooking.notice_service import NoticeService
from courtbooking.policies import BlockPolicy, BookingPolicy
from courtbooking.report_service import ReportService
from courtbooking.waiting_service import WaitingListService

NOW = datetime(2024, 3, 4, 9, 0)   # Monday 09:00, the fixed clock of every test
WED = datetime(2024, 3, 6, 0, 0)   # later in the same Mon-Sun calendar week


@pytest.fixture
def env(monkeypatch):
    clock = {"now": NOW}
    monkeypatch.setattr(timeutil, "now", lambda: clock["now"])
    db = Database()
    db.open(":memory:")
    db.initSchema()
    auth = AuthService(db)
    policy = BookingPolicy(db)
    notices = NoticeService(db)
    waiting = WaitingListService(db, policy, notices)
    bookings = BookingService(db, policy, waiting)
    blocks = BlockService(db, auth, BlockPolicy(db))
    api = ApiHandler(auth, bookings, waiting, notices, blocks,
                     AvailabilityService(db), ReportService(db, auth))
    return SimpleNamespace(db=db, auth=auth, policy=policy, notices=notices, waiting=waiting,
                           bookings=bookings, blocks=blocks, availability=api.availability,
                           reports=api.reports, api=api, clock=clock)


def member(env, name):
    return env.auth.register(name, "secret1")


def admin(env, name="root"):
    user = env.auth.register(name, "secret1")
    env.db._run("UPDATE users SET role = 'admin' WHERE id = ?", (user.id,))
    return env.db._findUserById(user.id)


def call(env, method, path, user=None, body=None, query=None):
    """Send a request through ApiHandler; return (status, headers, decoded body)."""
    headers = {}
    if isinstance(user, str):
        headers["cookie"] = f"session={user}"
    elif user is not None:
        headers["cookie"] = f"session={env.auth.signIn(user.username, 'secret1').token}"
    request = {"method": method, "path": path, "query": query or {}, "headers": headers,
               "body": b"" if body is None else json.dumps(body).encode()}
    status, head, payload = env.api.handle(request)
    try:
        data = json.loads(payload)
    except ValueError:
        data = payload
    return status, head, data


def test_req_001_server_serves_sign_in_page(env):
    server = create_server(env.api, "127.0.0.1", 0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_address[1]}/"
        with urllib.request.urlopen(url, timeout=5) as response:
            assert response.status == 200
            body = response.read().decode()
        assert "Sign in" in body and "Create account" in body
    finally:
        server.shutdown()
        server.server_close()


def test_req_002_register_stores_hashed_password_and_rejects_duplicates(env):
    status, _, data = call(env, "POST", "/api/register",
                           body={"username": "alice", "password": "secret1"})
    assert status == 201 and data["username"] == "alice" and data["role"] == "member"
    stored = env.db.findUser("alice")
    assert stored is not None
    assert "secret1" not in stored.passwordHash
    assert stored.passwordHash.startswith("pbkdf2_sha256$")
    status, _, data = call(env, "POST", "/api/register",
                           body={"username": "alice", "password": "other12"})
    assert status == 409 and "already in use" in data["error"]
    assert env.db.countAdmins() == 0


def test_req_003_sign_in_out_and_protected_pages(env):
    alice = member(env, "alice")
    status, head, data = call(env, "POST", "/api/signin",
                              body={"username": "alice", "password": "secret1"})
    assert status == 200 and data["username"] == "alice"
    session = head["Set-Cookie"].split(";")[0].split("=", 1)[1]
    assert env.auth.currentUser(session).id == alice.id
    status, head, _ = call(env, "POST", "/api/signin",
                           body={"username": "alice", "password": "wrong-pass"})
    assert status == 401 and "Set-Cookie" not in head
    status, _, _ = call(env, "GET", "/api/bookings")
    assert status == 401
    status, head, _ = call(env, "GET", "/app.html")
    assert status == 302 and head["Location"] == "/"
    status, _, _ = call(env, "POST", "/api/signout", user=session)
    assert status == 200
    assert env.auth.currentUser(session) is None


def test_req_004_single_initial_admin_is_created_once(env):
    assert env.db.countAdmins() == 0
    env.auth.ensureInitialAdmin("admin", "admin")
    assert env.db.countAdmins() == 1
    assert env.db.findUser("admin").role == "admin"
    env.auth.ensureInitialAdmin("admin", "admin")
    assert env.db.countAdmins() == 1


def test_req_005_availability_grid_shows_every_court_and_slot(env):
    alice = member(env, "alice")
    bob = member(env, "bob")
    boss = admin(env)
    env.bookings.book(alice, 1, WED.replace(hour=10))
    env.bookings.book(bob, 2, WED.replace(hour=11))
    env.blocks.createBlock(boss, 2, WED.replace(hour=10), WED.replace(hour=13), "maintenance")
    status, _, data = call(env, "GET", "/api/availability", user=alice,
                           query={"date": "2024-03-06"})
    assert status == 200 and data["date"] == "2024-03-06"
    assert len(data["cells"]) == len(Config.courts()) * len(Config.openingHours())
    grid = {(c["courtId"], c["hour"]): c for c in data["cells"]}
    assert grid[(1, 10)]["status"] == "mine" and grid[(1, 10)]["myBookingId"]
    assert grid[(2, 11)]["status"] == "blocked"
    assert grid[(3, 12)]["status"] == "free"
    bobs = {(c["courtId"], c["hour"]): c for c in env.availability.getGrid(WED.date(), bob)}
    assert bobs[(1, 10)]["status"] == "booked"
    assert bobs[(2, 11)]["status"] == "blocked"
    assert all(c["status"] in {"free", "booked", "mine", "blocked"} for c in data["cells"])


def test_req_006_book_free_slot_and_refuse_invalid_times(env):
    alice = member(env, "alice")
    start = WED.replace(hour=9)
    booking = env.bookings.book(alice, 1, start)
    assert booking.status == "active"
    assert env.db.findActiveBooking(1, start).userId == alice.id
    assert any(i["kind"] == "booking" and i["start"].startswith("2024-03-06T09")
               for i in env.bookings.listMine(alice))
    with pytest.raises(_ServiceError) as past:
        env.bookings.book(alice, 3, NOW - timedelta(hours=1))
    assert past.value.status == 400 and "past" in past.value.message
    with pytest.raises(_ServiceError) as far:
        env.bookings.book(alice, 3, NOW + timedelta(days=Config.BOOKING_WINDOW_DAYS + 2))
    assert far.value.status == 400 and "days ahead" in far.value.message


def test_req_007_slot_can_have_only_one_active_booking(env):
    alice = member(env, "alice")
    bob = member(env, "bob")
    start = WED.replace(hour=10)
    env.bookings.book(alice, 1, start)
    with pytest.raises(_ServiceError) as taken:
        env.bookings.book(bob, 1, start)
    assert taken.value.status == 409 and "taken" in taken.value.message
    assert env.db.findActiveBooking(1, start).userId == alice.id
    with pytest.raises(sqlite3.IntegrityError):
        env.db.insertBooking(bob.id, 1, start)


def test_req_008_my_bookings_lists_bookings_waiting_and_maintenance_cancellations(env):
    alice = member(env, "alice")
    bob = member(env, "bob")
    boss = admin(env)
    env.bookings.book(alice, 1, WED.replace(hour=10))
    env.bookings.book(alice, 3, WED.replace(hour=11))
    env.bookings.book(bob, 2, WED.replace(hour=12))
    env.waiting.join(alice, 2, WED.replace(hour=12))
    env.blocks.createBlock(boss, 3, WED.replace(hour=11), WED.replace(hour=12), "maintenance")
    status, _, data = call(env, "GET", "/api/mine", user=alice)
    assert status == 200
    items = data["items"]
    assert any(i["kind"] == "booking" and i["status"] == "active" for i in items)
    cancelled = [i for i in items if i["status"] == "cancelled"]
    assert cancelled and cancelled[0]["cancelReason"] == "maintenance"
    assert cancelled[0]["courtName"] == "Court 3"
    waiting = [i for i in items if i["kind"] == "waiting"]
    assert waiting and waiting[0]["courtName"] == "Court 2" and waiting[0]["position"] == 1


def test_req_009_cancel_own_future_booking_only(env):
    alice = member(env, "alice")
    bob = member(env, "bob")
    start = WED.replace(hour=10)
    booking = env.bookings.book(alice, 1, start)
    env.bookings.cancel(alice, booking.id)
    assert env.db.findBooking(booking.id).status == "cancelled"
    assert env.db.findActiveBooking(1, start) is None
    foreign = env.bookings.book(bob, 2, WED.replace(hour=10))
    with pytest.raises(_ServiceError) as notmine:
        env.bookings.cancel(alice, foreign.id)
    assert notmine.value.status == 403
    assert env.db.findBooking(foreign.id).status == "active"
    past = env.db.insertBooking(alice.id, 3, NOW - timedelta(hours=2))
    with pytest.raises(_ServiceError) as started:
        env.bookings.cancel(alice, past.id)
    assert started.value.status == 409


def test_req_010_011_join_and_leave_waiting_list(env):
    alice = member(env, "alice")
    bob = member(env, "bob")
    carol = member(env, "carol")
    boss = admin(env)
    start = WED.replace(hour=10)
    env.bookings.book(alice, 1, start)
    first = env.waiting.join(bob, 1, start)
    second = env.waiting.join(carol, 1, start)
    assert first.position == 1 and second.position == 2
    with pytest.raises(_ServiceError) as twice:
        env.waiting.join(bob, 1, start)
    assert twice.value.status == 409
    with pytest.raises(_ServiceError) as holder:
        env.waiting.join(alice, 1, start)
    assert holder.value.status == 409
    with pytest.raises(_ServiceError) as free_slot:
        env.waiting.join(bob, 2, start)
    assert free_slot.value.status == 400
    env.blocks.createBlock(boss, 3, WED.replace(hour=10), WED.replace(hour=11), "maintenance")
    with pytest.raises(_ServiceError) as blocked:
        env.waiting.join(bob, 3, WED.replace(hour=10))
    assert blocked.value.status == 400
    env.waiting.leave(bob, first.id)
    remaining = env.db.listWaiting(1, start)
    assert [w.userId for w in remaining] == [carol.id]
    assert env.db.countWaitingBefore(1, start, second.id) == 1


def test_req_012_cancelling_promotes_the_first_waiting_member(env):
    alice = member(env, "alice")
    bob = member(env, "bob")
    carol = member(env, "carol")
    start = WED.replace(hour=14)
    booking = env.bookings.book(alice, 1, start)
    env.waiting.join(bob, 1, start)
    env.waiting.join(carol, 1, start)
    env.bookings.cancel(alice, booking.id)
    promoted = env.db.findActiveBooking(1, start)
    assert promoted is not None and promoted.userId == bob.id
    remaining = env.db.listWaiting(1, start)
    assert [w.userId for w in remaining] == [carol.id]
    assert env.db.countWaitingBefore(1, start, remaining[0].id) == 1
    other = env.bookings.book(alice, 2, WED.replace(hour=15))
    env.bookings.cancel(alice, other.id)
    assert env.db.findActiveBooking(2, WED.replace(hour=15)) is None


def test_req_013_014_admin_blocks_and_removes_a_block(env):
    alice = member(env, "alice")
    bob = member(env, "bob")
    boss = admin(env)
    start = NOW.replace(hour=10, minute=0, second=0, microsecond=0)
    end = start.replace(hour=13)
    booking = env.bookings.book(alice, 2, start.replace(hour=11))
    env.waiting.join(bob, 2, start.replace(hour=11))
    with pytest.raises(_ServiceError) as notadmin:
        env.blocks.createBlock(alice, 2, start, end, "maintenance")
    assert notadmin.value.status == 403
    block = env.blocks.createBlock(boss, 2, start, end, "maintenance")
    cancelled = env.db.findBooking(booking.id)
    assert cancelled.status == "cancelled" and cancelled.cancelReason == "maintenance"
    assert cancelled.cancelledByBlockId == block.id
    assert env.db.listWaiting(2, start.replace(hour=11)) == []
    grid = {(c["courtId"], c["hour"]): c
            for c in env.availability.getGrid(start.date(), alice)}
    assert grid[(2, 11)]["status"] == "blocked"
    env.blocks.removeBlock(boss, block.id)
    grid = {(c["courtId"], c["hour"]): c
            for c in env.availability.getGrid(start.date(), alice)}
    assert grid[(2, 11)]["status"] == "free"
    assert env.db.findBooking(booking.id).status == "cancelled"


def test_req_015_usage_report_counts_booked_and_bookable_hours(env):
    alice = member(env, "alice")
    boss = admin(env)
    from_date = WED.date()
    to_date = (WED + timedelta(days=1)).date()
    for hour in range(8, 15):
        env.db.insertBooking(alice.id, 1, WED.replace(hour=hour))
    env.blocks.createBlock(boss, 2, WED.replace(hour=18), WED.replace(hour=22), "maintenance")
    rows = env.reports.usage(boss, from_date, to_date)
    court1 = [r for r in rows if r["courtId"] == 1][0]
    assert (court1["bookedHours"], court1["bookableHours"], court1["utilisation"]) == (7, 28, 25.0)
    court2 = [r for r in rows if r["courtId"] == 2][0]
    assert court2["bookableHours"] == 24 and court2["bookedHours"] == 0
    with pytest.raises(_ServiceError) as notadmin:
        env.reports.usage(alice, from_date, to_date)
    assert notadmin.value.status == 403


def test_req_017_bookings_waiting_and_notices_survive_a_reopen(tmp_path, monkeypatch):
    monkeypatch.setattr(timeutil, "now", lambda: NOW)
    path = str(tmp_path / "club.db")
    db = Database()
    db.open(path)
    db.initSchema()
    auth = AuthService(db)
    policy = BookingPolicy(db)
    notices = NoticeService(db)
    waiting = WaitingListService(db, policy, notices)
    bookings = BookingService(db, policy, waiting)
    alice = auth.register("alice", "secret1")
    bob = auth.register("bob", "secret1")
    bookings.book(alice, 1, WED.replace(hour=10))
    other = bookings.book(alice, 2, WED.replace(hour=14))
    waiting.join(bob, 2, WED.replace(hour=14))
    db.insertNotice(alice.id, other.id)
    db.insertBlock(2, WED.replace(hour=18), WED.replace(hour=20), "maintenance")
    stored = db.findUser("alice").passwordHash

    reopened = Database()
    reopened.open(path)
    reopened.initSchema()
    assert reopened.findActiveBooking(1, WED.replace(hour=10)).userId == alice.id
    assert [w.userId for w in reopened.listWaiting(2, WED.replace(hour=14))] == [bob.id]
    assert reopened.findUser("alice").passwordHash == stored
    assert [b.reason for b in reopened.listBlocks(WED.date())] == ["maintenance"]
    assert len([n for n in reopened.listNotices(alice.id) if not n.dismissed]) == 1


def test_req_019_weekly_limit_is_three_active_bookings(env):
    alice = member(env, "alice")
    assert Config.WEEKLY_LIMIT == 3
    for hour in (10, 11, 12):
        env.bookings.book(alice, 1, WED.replace(hour=hour))
    with pytest.raises(_ServiceError) as limited:
        env.bookings.book(alice, 1, WED.replace(hour=13))
    assert limited.value.status == 400
    assert "at most 3 bookings per week" in limited.value.message.lower()
    assert len(env.db.listBookingsForUser(alice.id)) == 3
    env.bookings.book(alice, 2, WED.replace(hour=10) + timedelta(days=7))
    first = env.db.findActiveBooking(1, WED.replace(hour=10))
    env.bookings.cancel(alice, first.id)
    env.bookings.book(alice, 1, WED.replace(hour=13))
    assert env.db.findActiveBooking(1, WED.replace(hour=13)).userId == alice.id


def test_req_020_promotion_skips_members_over_the_limit(env):
    alice = member(env, "alice")
    bob = member(env, "bob")
    carol = member(env, "carol")
    dave = member(env, "dave")
    slot = WED.replace(hour=15)
    booking = env.bookings.book(alice, 1, slot)
    for hour in (10, 11, 12):
        env.bookings.book(bob, 2, WED.replace(hour=hour))
    env.waiting.join(bob, 1, slot)
    env.waiting.join(carol, 1, slot)
    env.bookings.cancel(alice, booking.id)
    promoted = env.db.findActiveBooking(1, slot)
    assert promoted is not None and promoted.userId == carol.id
    assert [w.userId for w in env.db.listWaiting(1, slot)] == [bob.id]
    assert any(i["kind"] == "waiting" and i["start"].startswith("2024-03-06T15")
               for i in env.bookings.listMine(bob))
    owned = env.bookings.book(alice, 3, WED.replace(hour=17))
    for hour in (10, 11, 12):
        env.db.insertBooking(dave.id, 4, WED.replace(hour=hour))
    env.waiting.join(dave, 3, WED.replace(hour=17))
    env.bookings.cancel(alice, owned.id)
    assert env.db.findActiveBooking(3, WED.replace(hour=17)) is None
    assert [w.userId for w in env.db.listWaiting(3, WED.replace(hour=17))] == [dave.id]


def test_req_021_cancellation_cutoff_is_24_hours(env):
    alice = member(env, "alice")
    assert Config.CANCEL_CUTOFF_HOURS == 24
    early = env.db.insertBooking(alice.id, 1, NOW + timedelta(hours=30))
    env.bookings.cancel(alice, early.id)
    assert env.db.findBooking(early.id).status == "cancelled"
    late = env.db.insertBooking(alice.id, 2, NOW + timedelta(hours=23))
    with pytest.raises(_ServiceError) as refused:
        env.bookings.cancel(alice, late.id)
    assert refused.value.status == 409 and "24 hours" in refused.value.message
    assert env.db.findBooking(late.id).status == "active"


def test_req_022_023_promotion_notice_is_shown_until_dismissed(env):
    alice = member(env, "alice")
    bob = member(env, "bob")
    carol = member(env, "carol")
    first_slot = WED.replace(hour=18)
    booking = env.bookings.book(alice, 1, first_slot)
    env.waiting.join(bob, 1, first_slot)
    env.waiting.join(carol, 1, first_slot)
    env.bookings.cancel(alice, booking.id)
    second_slot = WED.replace(hour=19)
    second = env.bookings.book(alice, 2, second_slot)
    env.waiting.join(bob, 2, second_slot)
    env.bookings.cancel(alice, second.id)

    status, _, data = call(env, "GET", "/api/notices", user=bob)
    assert status == 200 and len(data["notices"]) == 2
    first, last = data["notices"]
    assert first["courtName"] == "Court 1" and first["start"].startswith("2024-03-06T18")
    assert last["courtName"] == "Court 2" and last["start"].startswith("2024-03-06T19")
    again, _, data = call(env, "GET", "/api/notices", user=bob)
    assert [n["id"] for n in data["notices"]] == [first["id"], last["id"]]
    _, _, carols = call(env, "GET", "/api/notices", user=carol)
    assert carols["notices"] == []
    status, _, _ = call(env, "POST", f"/api/notices/{first['id']}/dismiss", user=bob)
    assert status == 200
    _, _, data = call(env, "GET", "/api/notices", user=bob)
    assert [n["id"] for n in data["notices"]] == [last["id"]]
    with pytest.raises(_ServiceError) as stranger:
        env.notices.dismiss(carol, last["id"])
    assert stranger.value.status == 404
