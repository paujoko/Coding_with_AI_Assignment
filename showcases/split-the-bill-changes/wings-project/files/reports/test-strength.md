# Test strength

Injected 8 small bug(s) into the code, one at a time, and ran the tests against each (13.8 s). Checked by code, no model involved.

**5 of 8 injected bugs caught.**

Score: 62% (caught / (caught + survived)).
3 survived: every test still passed with the bug in place.
0 not counted: the run stopped before the tests or hit the time limit.
8 of 357 possible spots were tried.

| # | Where | Injected bug | Outcome | Failing tests |
|---|---|---|---|---|
| M1 | fairshare/__main__.py line 17 | the call `parser.add_argument("--port", default=None, help="use exa...` was removed | survived |  |
| M2 | fairshare/calculator.py line 17 | `or` became `and` | caught | test_req_010_delete_expense_recalculates, test_req_015_list_and_delete_repayment, test_req_016_amounts_have_two_decimals, test_req_020_total_spent, test_req_018_balances_and_settle_fast_for_large_group (REQ-010, REQ-015, REQ-016, REQ-020, REQ-018) |
| M3 | fairshare/ledger.py line 14 | `return max((item.id for item in items), default=0) + 1` became `return None` | caught | test_req_005_record_expense_and_reject_missing_fields, test_req_006_amount_validation_and_exact_cents, test_req_008_expenses_newest_date_first, test_req_010_delete_expense_recalculates, test_req_011_balances_and_sum_zero, test_req_013_repayment_changes_balances_and_validation, test_req_015_list_and_delete_repayment, test_req_016_amounts_have_two_decimals, test_req_020_total_spent, test_req_017_data_survives_restart, test_req_018_balances_and_settle_fast_for_large_group, test_req_019_invalid_expense_names_problem_fields (REQ-005, REQ-006, REQ-008, REQ-010, REQ-011, REQ-013, REQ-015, REQ-016, REQ-020, REQ-017, REQ-018, REQ-019) |
| M4 | fairshare/models.py line 40 | `0` became `1` | survived |  |
| M5 | fairshare/money.py line 18 | `is` became `is not` | caught | test_req_006_amount_validation_and_exact_cents (REQ-006) |
| M6 | fairshare/planner.py line 15 | `-` became `+` | caught | test_req_012_settlement_suggestions, test_req_015_list_and_delete_repayment, test_req_016_amounts_have_two_decimals, test_req_020_total_spent (REQ-012, REQ-015, REQ-016, REQ-020) |
| M7 | fairshare/server.py line 37 | `>` became `>=` | survived |  |
| M8 | fairshare/store.py line 33 | `return members, expenses, repayments` became `return None` | caught | test_req_003_add_member_and_reject_duplicates_and_empty, test_req_005_record_expense_and_reject_missing_fields, test_req_006_amount_validation_and_exact_cents, test_req_008_expenses_newest_date_first, test_req_010_delete_expense_recalculates, test_req_011_balances_and_sum_zero, test_req_013_repayment_changes_balances_and_validation, test_req_015_list_and_delete_repayment, test_req_016_amounts_have_two_decimals, test_req_020_total_spent, test_req_001_default_port_busy_falls_back_to_next, test_req_001_all_ten_ports_busy_exits_with_message, test_req_001_explicit_port_busy_or_invalid_exits_without_fallback, test_req_002_bound_to_loopback_and_main_page_served, test_req_017_data_survives_restart, test_req_018_balances_and_settle_fast_for_large_group, test_req_019_invalid_expense_names_problem_fields (REQ-003, REQ-005, REQ-006, REQ-008, REQ-010, REQ-011, REQ-013, REQ-015, REQ-016, REQ-020, REQ-001, REQ-002, REQ-017, REQ-018, REQ-019) |

## Survived

M1, fairshare/__main__.py line 17: the call `parser.add_argument("--port", default=None, help="use exa...` was removed

```diff
- parser.add_argument("--port", default=None, help="use exactly this port on 127.0.0.1 (default: try 8000 to 8009)")
+ pass
```
No test failed with this bug in place.

M4, fairshare/models.py line 40: `0` became `1`

```diff
- return Expense(0, description, amountCents, date, payerId, sorted(set(participantIds)))
+ return Expense(1, description, amountCents, date, payerId, sorted(set(participantIds)))
```
No test failed with this bug in place.

M7, fairshare/server.py line 37: `>` became `>=`

```diff
- return ("+" if cents > 0 else "") + Money.format(cents)
+ return ("+" if cents >= 0 else "") + Money.format(cents)
```
No test failed with this bug in place.

## Per requirement

| Requirement | Injected bugs its tests caught |
|---|---|
| REQ-001 | 1 |
| REQ-002 | 1 |
| REQ-003 | 1 |
| REQ-005 | 2 |
| REQ-006 | 3 |
| REQ-007 | 0 |
| REQ-008 | 2 |
| REQ-010 | 3 |
| REQ-011 | 2 |
| REQ-012 | 1 |
| REQ-013 | 2 |
| REQ-015 | 4 |
| REQ-016 | 4 |
| REQ-017 | 2 |
| REQ-018 | 3 |
| REQ-019 | 2 |
| REQ-020 | 4 |