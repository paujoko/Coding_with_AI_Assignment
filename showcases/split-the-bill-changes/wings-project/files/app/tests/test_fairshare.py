import json
import re
import socket
import threading
import time
import urllib.request

import pytest

from fairshare import server as server_mod
from fairshare.calculator import BalanceCalculator
from fairshare.ledger import Ledger
from fairshare.models import Expense, Expense as _E, Repayment
from fairshare.money import Money
from fairshare.planner import SettlementPlanner
from fairshare.server import WebServer
from fairshare.store import Store


def make(tmp_path, names=("Ana", "Ben", "Cy")):
    ledger = Ledger(Store(tmp_path / "data.json"))
    for n in names:
        assert ledger.addMember(n) == []
    return ledger


def api(ws, method, path, payload=None):
    body = json.dumps(payload).encode() if payload is not None else b""
    status, _ctype, data = ws.handle({"method": method, "path": path, "body": body})
    return status, json.loads(data.decode())


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def blocker(port=0):
    s = socket.socket()
    s.bind(("127.0.0.1", port))
    s.listen(1)
    return s


def test_req_003_add_member_and_reject_duplicates_and_empty(tmp_path):
    ledger = Ledger(Store(tmp_path / "d.json"))
    assert ledger.addMember("Ana") == []
    assert [m.name for m in ledger.listMembers()] == ["Ana"]
    assert ledger.addMember("  ana ")
    assert ledger.addMember("")
    assert ledger.addMember("   ")
    assert [m.name for m in ledger.listMembers()] == ["Ana"]


def test_req_005_record_expense_and_reject_missing_fields(tmp_path):
    ledger = make(tmp_path)
    result = ledger.addExpense("Dinner", 3000, 1, "2024-05-01", [1, 2, 3])
    assert isinstance(result, Expense)
    listed = ledger.listExpenses()
    assert len(listed) == 1
    e = listed[0]
    assert (e.description, e.amountCents, e.payerId, e.date) == ("Dinner", 3000, 1, "2024-05-01")
    assert e.participantIds == [1, 2, 3]
    errors = ledger.addExpense("", 3000, None, "2024-05-01", [])
    assert isinstance(errors, list)
    assert {x.field for x in errors} >= {"description", "payer", "participants"}
    assert len(ledger.listExpenses()) == 1


def test_req_006_amount_validation_and_exact_cents(tmp_path):
    for bad in ("abc", "10.005", "", "1.2.3"):
        with pytest.raises(ValueError):
            Money.parse(bad)
    assert Money.parse("0.10") == 10
    assert Money.parse("12.5") == 1250
    ledger = make(tmp_path)
    assert isinstance(ledger.addExpense("x", Money.parse("0"), 1, "2024-01-01", [1]), list)
    assert isinstance(ledger.addExpense("x", Money.parse("-5"), 1, "2024-01-01", [1]), list)
    assert ledger.listExpenses() == []
    ws = WebServer(ledger)
    status, data = api(ws, "POST", "/api/expenses", {
        "description": "x", "amount": "10.005", "payerId": "1",
        "date": "2024-01-01", "participantIds": ["1"]})
    assert status == 400
    assert ledger.listExpenses() == []
    ledger.addExpense("a", Money.parse("0.10"), 1, "2024-01-01", [1])
    ledger.addExpense("b", Money.parse("0.20"), 1, "2024-01-02", [1])
    assert ledger.totalSpent() == 30
    assert Money.format(ledger.totalSpent()) == "0.30"


def test_req_007_equal_split_and_leftover_cents():
    even = Expense.create("d", 3000, 1, "2024-01-01", [1, 2, 3]).shares()
    assert even == {1: 1000, 2: 1000, 3: 1000}
    odd = Expense.create("d", 1000, 1, "2024-01-01", [3, 1, 2]).shares()
    assert odd == {1: 334, 2: 333, 3: 333}
    assert sum(odd.values()) == 1000


def test_req_008_expenses_newest_date_first(tmp_path):
    ledger = make(tmp_path)
    ledger.addExpense("jan", 100, 1, "2024-01-05", [1])
    ledger.addExpense("mar", 100, 1, "2024-03-01", [1])
    ledger.addExpense("feb", 100, 1, "2024-02-01", [1])
    assert [e.description for e in ledger.listExpenses()] == ["mar", "feb", "jan"]


def test_req_010_delete_expense_recalculates(tmp_path):
    ledger = make(tmp_path)
    e = ledger.addExpense("Dinner", 3000, 1, "2024-01-01", [1, 2, 3])
    calc = BalanceCalculator(ledger)
    assert calc.balances()[1] == 2000
    ws = WebServer(ledger)
    status, data = api(ws, "DELETE", f"/api/expenses/{e.id}")
    assert status == 200
    assert data["expenses"] == []
    assert set(calc.balances().values()) == {0}
    assert ledger.deleteExpense(e.id) is False


def test_req_011_balances_and_sum_zero(tmp_path):
    ledger = make(tmp_path)
    ledger.addExpense("Dinner", 3000, 1, "2024-01-01", [1, 2, 3])
    calc = BalanceCalculator(ledger)
    assert calc.balances() == {1: 2000, 2: -1000, 3: -1000}
    ledger.addExpense("Odd", 1001, 2, "2024-01-02", [1, 3])
    ledger.addRepayment(3, 1, 333, "2024-01-03")
    assert sum(calc.balances().values()) == 0


def test_req_012_settlement_suggestions():
    planner = SettlementPlanner()
    plan = planner.plan({1: 2000, 2: -1000, 3: -1000})
    assert {(p.fromId, p.toId, p.amountCents) for p in plan} == {(2, 1, 1000), (3, 1, 1000)}
    balances = {1: 1000, 2: -1000, 3: 500, 4: -500}
    plan = planner.plan(balances)
    assert len(plan) == 2
    after = dict(balances)
    for p in plan:
        after[p.fromId] += p.amountCents
        after[p.toId] -= p.amountCents
    assert set(after.values()) == {0}
    assert planner.plan({1: 0, 2: 0}) == []


def test_req_013_repayment_changes_balances_and_validation(tmp_path):
    ledger = make(tmp_path)
    ledger.addExpense("Lunch", 2000, 1, "2024-01-01", [1, 2])
    calc = BalanceCalculator(ledger)
    assert calc.balances()[2] == -1000
    r = ledger.addRepayment(2, 1, 1000, "2024-01-02")
    assert isinstance(r, Repayment)
    assert calc.balances()[1] == 0
    assert calc.balances()[2] == 0
    assert isinstance(ledger.addRepayment(2, 2, 100, "2024-01-02"), list)
    assert isinstance(ledger.addRepayment(2, 1, 0, "2024-01-02"), list)
    assert len(ledger.listRepayments()) == 1


def test_req_015_list_and_delete_repayment(tmp_path):
    ledger = make(tmp_path)
    ledger.addExpense("Lunch", 2000, 1, "2024-01-01", [1, 2])
    r = ledger.addRepayment(2, 1, 400, "2024-02-02")
    ws = WebServer(ledger)
    status, state = api(ws, "GET", "/api/state")
    assert state["repayments"] == [
        {"id": r.id, "payer": "Ben", "receiver": "Ana", "amount": "4.00", "date": "2024-02-02"}]
    status, state = api(ws, "DELETE", f"/api/repayments/{r.id}")
    assert status == 200
    assert state["repayments"] == []
    assert BalanceCalculator(ledger).balances()[2] == -1000


def test_req_016_amounts_have_two_decimals(tmp_path):
    assert Money.format(5) == "0.05"
    assert Money.format(1000) == "10.00"
    ledger = make(tmp_path)
    ledger.addExpense("Odd", 1000, 1, "2024-01-01", [1, 2, 3])
    ledger.addRepayment(2, 1, 250, "2024-01-02")
    ws = WebServer(ledger)
    status, state = api(ws, "GET", "/api/state")
    pattern = re.compile(r"^[+-]?\d+\.\d\d$")
    amounts = [state["total"]]
    for e in state["expenses"]:
        amounts.append(e["amount"])
        amounts.extend(s["amount"] for s in e["shares"])
    amounts.extend(b["amount"] for b in state["balances"])
    amounts.extend(s["amount"] for s in state["suggestions"])
    amounts.extend(r["amount"] for r in state["repayments"])
    assert amounts
    assert all(pattern.match(a) for a in amounts), amounts
    balances = {b["name"]: b["amount"] for b in state["balances"]}
    assert balances["Ana"] == "+4.16"


def test_req_020_total_spent(tmp_path):
    ledger = make(tmp_path)
    ws = WebServer(ledger)
    assert api(ws, "GET", "/api/state")[1]["total"] == "0.00"
    big = ledger.addExpense("a", 3000, 1, "2024-01-01", [1, 2])
    ledger.addExpense("b", 1050, 2, "2024-01-02", [1, 2, 3])
    assert api(ws, "GET", "/api/state")[1]["total"] == "40.50"
    ledger.addRepayment(2, 1, 1000, "2024-01-03")
    assert api(ws, "GET", "/api/state")[1]["total"] == "40.50"
    status, state = api(ws, "DELETE", f"/api/expenses/{big.id}")
    assert state["total"] == "10.50"


def test_req_001_default_port_busy_falls_back_to_next(tmp_path):
    ledger = make(tmp_path)
    block = blocker()
    p = block.getsockname()[1]
    ws = WebServer(ledger)
    ws.defaultPort = p
    httpd = ws.bindFirstFreePort(None)
    try:
        assert httpd is not None
        port = httpd.server_address[1]
        assert p < port <= p + 9
    finally:
        if httpd is not None:
            httpd.server_close()
        block.close()


def test_req_001_all_ten_ports_busy_exits_with_message(tmp_path, monkeypatch, capsys):
    ws = WebServer(make(tmp_path))
    assert ws._candidate_ports(None) == list(range(8000, 8010))

    def boom(*args, **kwargs):
        raise OSError("busy")

    monkeypatch.setattr(server_mod, "_Server", boom)
    with pytest.raises(SystemExit) as exc:
        ws.start(None)
    assert exc.value.code not in (0, None)
    out = capsys.readouterr().out
    assert "8000" in out and "8009" in out


def test_req_001_explicit_port_busy_or_invalid_exits_without_fallback(tmp_path, capsys):
    ws = WebServer(make(tmp_path))
    block = blocker()
    p = block.getsockname()[1]
    try:
        assert ws._candidate_ports(p) == [p]
        assert ws.bindFirstFreePort(p) is None
        with pytest.raises(SystemExit) as exc:
            ws.start(str(p))
        assert exc.value.code not in (0, None)
        assert str(p) in capsys.readouterr().out
    finally:
        block.close()
    with pytest.raises(SystemExit) as exc:
        ws.start("abc")
    assert exc.value.code not in (0, None)
    with pytest.raises(SystemExit) as exc:
        ws.start("70000")
    assert exc.value.code not in (0, None)


def test_req_002_bound_to_loopback_and_main_page_served(tmp_path):
    ws = WebServer(make(tmp_path))
    ws.defaultPort = free_port()
    httpd = ws.bindFirstFreePort(None)
    assert httpd is not None
    httpd.app = ws
    try:
        assert httpd.server_address[0] == "127.0.0.1"
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        port = httpd.server_address[1]
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as reply:
            assert reply.status == 200
            assert b"Fairshare" in reply.read()
    finally:
        httpd.shutdown()
        httpd.server_close()


def test_req_017_data_survives_restart(tmp_path):
    ledger = make(tmp_path)
    ledger.addExpense("Dinner", 1000, 1, "2024-01-01", [1, 2, 3])
    ledger.addRepayment(2, 1, 300, "2024-01-02")
    before = BalanceCalculator(ledger).balances()
    again = Ledger(Store(tmp_path / "data.json"))
    assert [m.name for m in again.listMembers()] == ["Ana", "Ben", "Cy"]
    assert again.listExpenses() == ledger.listExpenses()
    assert again.listRepayments() == ledger.listRepayments()
    assert again.totalSpent() == 1000
    assert BalanceCalculator(again).balances() == before


def test_req_018_balances_and_settle_fast_for_large_group(tmp_path):
    ledger = Ledger(Store(tmp_path / "big.json"))
    for i in range(20):
        ledger.addMember(f"M{i}")
    everyone = list(range(1, 21))
    for i in range(1000):
        ledger.expenses.append(Expense(i + 1, "e", 100 + i, "2024-01-01", i % 20 + 1, list(everyone)))
    calc = BalanceCalculator(ledger)
    start = time.perf_counter()
    balances = calc.balances()
    payments = calc.suggestPayments()
    elapsed = time.perf_counter() - start
    assert elapsed < 1.0
    assert sum(balances.values()) == 0
    assert len(payments) <= 19


def test_req_019_invalid_expense_names_problem_fields(tmp_path):
    ledger = make(tmp_path)
    ws = WebServer(ledger)
    status, data = api(ws, "POST", "/api/expenses", {
        "description": "", "amount": "10.005", "payerId": "",
        "date": "2024-01-01", "participantIds": []})
    assert status == 400
    fields = {e["field"] for e in data["errors"]}
    assert {"description", "amount", "payer", "participants"} <= fields
    assert all(e["message"] for e in data["errors"])
