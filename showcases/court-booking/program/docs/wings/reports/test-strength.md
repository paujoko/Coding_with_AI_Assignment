# Test strength

Injected 8 small bug(s) into the code, one at a time, and ran the tests against each (15.9 s). Checked by code, no model involved.

**4 of 8 injected bugs caught.**

Score: 50% (caught / (caught + survived)).
4 survived: every test still passed with the bug in place.
0 not counted: the run stopped before the tests or hit the time limit.
8 of 555 possible spots were tried.

| # | Where | Injected bug | Outcome | Failing tests |
|---|---|---|---|---|
| M1 | courtbooking/api.py line 36 | the call `head.update(headers or {})` was removed | caught | test_req_003_signin_signout_and_access_control (REQ-003) |
| M2 | courtbooking/app.py line 24 | `8000` became `8001` | survived |  |
| M3 | courtbooking/auth.py line 23 | `return f"pbkdf2_sha256${_ITERATIONS}${salt}${digest.hex()}"` became `return None` | caught | test_req_002_register_hashes_password_and_rejects_duplicate, test_req_003_signin_signout_and_access_control, test_req_004_initial_admin_created_once (REQ-002, REQ-003, REQ-004) |
| M4 | courtbooking/availability_service.py line 33 | `<=` became `<` | survived |  |
| M5 | courtbooking/block_service.py line 25 | `and` became `or` | survived |  |
| M6 | courtbooking/booking_service.py line 28 | `is` became `is not` | caught | test_req_006_book_free_slot_and_refuse_past_or_out_of_window, test_req_007_only_one_booking_wins_a_slot, test_req_019_weekly_limit (REQ-006, REQ-007, REQ-019) |
| M7 | courtbooking/database.py line 69 | `+` became `-` | caught | test_req_005_availability_grid_statuses, test_req_015_usage_report, test_req_019_weekly_limit, test_req_020_skip_over_limit_member_on_promotion (REQ-005, REQ-015, REQ-019, REQ-020) |
| M8 | courtbooking/httpserver.py line 14 | `False` became `True` | survived |  |

## Survived

M2, courtbooking/app.py line 24: `8000` became `8001`

```diff
- _DEFAULT_PORT = 8000
+ _DEFAULT_PORT = 8001
```
No test failed with this bug in place.

M4, courtbooking/availability_service.py line 33: `<=` became `<`

```diff
- past = start <= now
+ past = start < now
```
No test failed with this bug in place.

M5, courtbooking/block_service.py line 25: `and` became `or`

```diff
- reason = reason.strip() if isinstance(reason, str) and reason.strip() else "maintenance"
+ reason = reason.strip() if isinstance(reason, str) or reason.strip() else "maintenance"
```
No test failed with this bug in place.

M8, courtbooking/httpserver.py line 14: `False` became `True`

```diff
- allow_reuse_address = False  # never share a port another program already serves
+ allow_reuse_address = True  # never share a port another program already serves
```
No test failed with this bug in place.

## Per requirement

| Requirement | Injected bugs its tests caught |
|---|---|
| REQ-002 | 1 |
| REQ-003 | 2 |
| REQ-004 | 1 |
| REQ-005 | 1 |
| REQ-006 | 1 |
| REQ-007 | 1 |
| REQ-008 | 0 |
| REQ-009 | 0 |
| REQ-010 | 0 |
| REQ-011 | 0 |
| REQ-012 | 0 |
| REQ-013 | 0 |
| REQ-014 | 0 |
| REQ-015 | 1 |
| REQ-017 | 0 |
| REQ-019 | 2 |
| REQ-020 | 1 |
| REQ-021 | 0 |
| REQ-022 | 0 |