# Test strength

Wings injected 8 small bug(s) into the code, one at a time, and ran the tests against each (17.1 s). Checked by code, no model involved.

**3 of 8 injected bugs caught.**

Score: 38% (caught / (caught + survived)).
5 survived: every test still passed with the bug in place.
0 not counted: the run stopped before the tests or hit the time limit.
8 of 326 possible spots were tried.

| # | Where | Injected bug | Outcome | Failing tests |
|---|---|---|---|---|
| M1 | fairshare/__main__.py line 17 | the call `parser.add_argument("--port", type=int, default=8765, hel...` was removed | survived |  |
| M2 | fairshare/ledger.py line 15 | `return max((item.id for item in items), default=0) + 1` became `return None` | caught | test_req_005_record_expense_and_reject_missing_fields, test_req_006_amount_validation_and_exact_cents, test_req_007_equal_split_with_leftover_cents, test_req_008_expenses_listed_newest_first, test_req_010_delete_expense_recalculates_balances, test_req_011_balances_and_sum_zero, test_req_011_balances_shown_with_sign, test_req_012_settle_up_empty_in_state, test_req_013_record_repayment_and_reject_invalid, test_req_015_list_and_delete_repayments, test_req_017_data_survives_restart, test_req_019_error_messages_name_the_field (REQ-005, REQ-006, REQ-007, REQ-008, REQ-010, REQ-011, REQ-012, REQ-013, REQ-015, REQ-017, REQ-019) |
| M3 | fairshare/ledger.py line 21 | `True` became `False` | caught | test_req_005_record_expense_and_reject_missing_fields, test_req_006_amount_validation_and_exact_cents, test_req_007_equal_split_with_leftover_cents, test_req_008_expenses_listed_newest_first, test_req_010_delete_expense_recalculates_balances, test_req_011_balances_and_sum_zero, test_req_011_balances_shown_with_sign, test_req_012_settle_up_empty_in_state, test_req_013_record_repayment_and_reject_invalid, test_req_015_list_and_delete_repayments, test_req_017_data_survives_restart (REQ-005, REQ-006, REQ-007, REQ-008, REQ-010, REQ-011, REQ-012, REQ-013, REQ-015, REQ-017) |
| M4 | fairshare/models.py line 40 | removed `not` | caught | test_req_006_amount_validation_and_exact_cents, test_req_007_equal_split_with_leftover_cents, test_req_010_delete_expense_recalculates_balances, test_req_011_balances_and_sum_zero, test_req_011_balances_shown_with_sign, test_req_012_settle_up_empty_in_state, test_req_013_record_repayment_and_reject_invalid (REQ-006, REQ-007, REQ-010, REQ-011, REQ-012, REQ-013) |
| M5 | fairshare/money.py line 18 | `or` became `and` | survived |  |
| M6 | fairshare/planner.py line 9 | `10` became `11` | survived |  |
| M7 | fairshare/server.py line 36 | `>` became `>=` | survived |  |
| M8 | fairshare/store.py line 46 | `!=` became `==` | survived |  |

## Survived

M1, fairshare/__main__.py line 17: the call `parser.add_argument("--port", type=int, default=8765, hel...` was removed

```diff
- parser.add_argument("--port", type=int, default=8765, help="port on 127.0.0.1 (default 8765)")
+ pass
```
No test failed with this bug in place.

M5, fairshare/money.py line 18: `or` became `and`

```diff
- if isinstance(text, bool) or text is None:
+ if isinstance(text, bool) and text is None:
```
No test failed with this bug in place.

M6, fairshare/planner.py line 9: `10` became `11`

```diff
- _EXACT_LIMIT = 10
+ _EXACT_LIMIT = 11
```
No test failed with this bug in place.

M7, fairshare/server.py line 36: `>` became `>=`

```diff
- return ("+" if cents > 0 else "") + Money.format(cents)
+ return ("+" if cents >= 0 else "") + Money.format(cents)
```
No test failed with this bug in place.

M8, fairshare/store.py line 46: `!=` became `==`

```diff
- self._data[key] = [item for item in self._data[key] if item["id"] != id]
+ self._data[key] = [item for item in self._data[key] if item["id"] == id]
```
No test failed with this bug in place.

## Per requirement

| Requirement | Injected bugs its tests caught |
|---|---|
| REQ-001 | 0 |
| REQ-002 | 0 |
| REQ-003 | 0 |
| REQ-005 | 2 |
| REQ-006 | 3 |
| REQ-007 | 3 |
| REQ-008 | 2 |
| REQ-010 | 3 |
| REQ-011 | 3 |
| REQ-012 | 3 |
| REQ-013 | 3 |
| REQ-015 | 2 |
| REQ-016 | 0 |
| REQ-017 | 2 |
| REQ-019 | 1 |