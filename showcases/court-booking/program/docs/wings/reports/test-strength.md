# Test strength

Injected 8 small bug(s) into the code, one at a time, and ran the tests against each (47.3 s). Checked by code, no model involved.

**4 of 8 injected bugs caught.**

Score: 50% (caught / (caught + survived)).
4 survived: every test still passed with the bug in place.
0 not counted: the run stopped before the tests or hit the time limit.
8 of 568 possible spots were tried.

| # | Where | Injected bug | Outcome | Failing tests |
|---|---|---|---|---|
| M1 | courtbooking/api.py line 36 | the call `head.update(headers or {})` was removed | caught | test_req_003_sign_in_out_and_protected_pages (REQ-003) |
| M2 | courtbooking/app.py line 26 | `8000` became `8001` | survived |  |
| M3 | courtbooking/auth.py line 23 | `return f"pbkdf2_sha256${_ITERATIONS}${salt}${digest.hex()}"` became `return None` | caught | test_req_002_register_stores_hashed_password_and_rejects_duplicates, test_req_003_sign_in_out_and_protected_pages, test_req_004_single_initial_admin_is_created_once, test_req_005_availability_grid_shows_every_court_and_slot, test_req_006_book_free_slot_and_refuse_invalid_times, test_req_007_slot_can_have_only_one_active_booking, test_req_008_my_bookings_lists_bookings_waiting_and_maintenance_cancellations, test_req_009_cancel_own_future_booking_only, test_req_010_011_join_and_leave_waiting_list, test_req_012_cancelling_promotes_the_first_waiting_member, test_req_013_014_admin_blocks_and_removes_a_block, test_req_015_usage_report_counts_booked_and_bookable_hours, test_req_017_bookings_waiting_and_notices_survive_a_reopen, test_req_019_weekly_limit_is_three_active_bookings, test_req_020_promotion_skips_members_over_the_limit, test_req_021_cancellation_cutoff_is_24_hours, test_req_022_023_promotion_notice_is_shown_until_dismissed (REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-009, REQ-010, REQ-012, REQ-013, REQ-015, REQ-017, REQ-019, REQ-020, REQ-021, REQ-022) |
| M4 | courtbooking/availability_service.py line 33 | `<=` became `<` | survived |  |
| M5 | courtbooking/block_service.py line 25 | `and` became `or` | survived |  |
| M6 | courtbooking/booking_service.py line 28 | `is` became `is not` | caught | test_req_005_availability_grid_shows_every_court_and_slot, test_req_006_book_free_slot_and_refuse_invalid_times, test_req_007_slot_can_have_only_one_active_booking, test_req_008_my_bookings_lists_bookings_waiting_and_maintenance_cancellations, test_req_009_cancel_own_future_booking_only, test_req_010_011_join_and_leave_waiting_list, test_req_012_cancelling_promotes_the_first_waiting_member, test_req_013_014_admin_blocks_and_removes_a_block, test_req_017_bookings_waiting_and_notices_survive_a_reopen, test_req_019_weekly_limit_is_three_active_bookings, test_req_020_promotion_skips_members_over_the_limit, test_req_022_023_promotion_notice_is_shown_until_dismissed (REQ-005, REQ-006, REQ-007, REQ-008, REQ-009, REQ-010, REQ-012, REQ-013, REQ-017, REQ-019, REQ-020, REQ-022) |
| M7 | courtbooking/database.py line 70 | `+` became `-` | caught | test_req_005_availability_grid_shows_every_court_and_slot, test_req_013_014_admin_blocks_and_removes_a_block, test_req_015_usage_report_counts_booked_and_bookable_hours, test_req_017_bookings_waiting_and_notices_survive_a_reopen (REQ-005, REQ-013, REQ-015, REQ-017) |
| M8 | courtbooking/httpserver.py line 14 | `False` became `True` | survived |  |

## Survived

M2, courtbooking/app.py line 26: `8000` became `8001`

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
| REQ-001 | 0 |
| REQ-002 | 1 |
| REQ-003 | 2 |
| REQ-004 | 1 |
| REQ-005 | 3 |
| REQ-006 | 2 |
| REQ-007 | 2 |
| REQ-008 | 2 |
| REQ-009 | 2 |
| REQ-010 | 2 |
| REQ-012 | 2 |
| REQ-013 | 3 |
| REQ-015 | 2 |
| REQ-017 | 3 |
| REQ-019 | 2 |
| REQ-020 | 2 |
| REQ-021 | 1 |
| REQ-022 | 2 |