# Court booking (larger showcase)

A local web app for a tennis club: members book courts in one-hour slots, cancel, and join waiting lists. Admins block courts for maintenance and see court usage. The availability view updates live by polling.

- Started on 2026-12-01 with the prompt "Build a court booking system for our tennis club. Members book courts in one-hour slots, can cancel, and join a waiting list when a slot is full. An admin can block courts for maintenance and see how much each court is used. The availability view should update live when someone else books."
- Model: Claude Sonnet 5.5 for the first build. The change on 2026-12-10 ran on DeepSeek V4.1 Flash (every model call of the change in `wings-project/events.jsonl` names it).
- Requirements: the analyst first wrote 18. A change request before acceptance added a weekly booking limit, a cancellation cutoff, polling instead of server-sent events, a measurable response time and a promotion notice (REQ-019 to REQ-023). 23 in total; all six steps accepted.
- Design: use case, class, sequence, state, activity and component diagrams at the detailed level. The review had 8 findings; 5 were applied (transaction for cancel and promote, missing diagrams for 8 requirements, partial unique index, an injectable clock, a typed error contract). 3 were left on purpose, among them splitting the database class into repositories.
- Build: 17.9 min of model time, 3.36 USD.
- Tests after the build: 20 passed. 19 of 23 requirements verified by a passing test. One test was wrong at first (REQ-020); the debugger found that the test, not the code, contradicted the requirement and corrected it.
- Test strength: 4 of 8 injected bugs caught, both before the change and after it (`program/docs/wings/reports/test-strength.md`). Two of the survivors are real gaps: a boundary in the availability check and a condition in the block service.
- Deployment check: the smoke run `python -m courtbooking --check --db :memory:` started and exited cleanly. Wings does not run Docker; built and run by hand on 2026-12-11 (Docker 28.5, Windows): the image builds and the container answers `GET /` with 200 on the published port.

Change carried through all steps:

1. Members may hold at most 3 bookings per week instead of 2 (`program/docs/wings/maintenance/change-1.md`, REQ-019). Requirements, all diagrams, code, tests and deployment were regenerated; about 15.6 min of model time, 0.12 USD on DeepSeek V4.1 Flash.

After the change: 19 tests passed, 0 failed. 16 of 23 requirements verified, 2 only partly tested, 5 without a test result (`program/docs/wings/reports/test-results.md`, `test-gaps.md`). The regenerated tests judged the promotion notice (REQ-022, REQ-023) as only partly testable, so fewer requirements count as verified than before the change.

Consistency check after the change (run on 2026-12-10, computed by code, `program/docs/wings/reports/consistency.md`): design and code agree, every requirement is in the design and the code; 16 of 23 verified, as above.

Limits this project shows:

- The browser side (polling every 5 seconds, the notice banner, the dismiss button) lives in JavaScript and is not tested or compared with the design.
- The response time requirement (REQ-018) is not measured.
- Every regeneration is a new sample from the model, and here the change also used another model than the build; the verified count moved from 19 to 16 although the code still passes all tests.

Run: `cd program`, then `python -m courtbooking`, then open the address it prints. On first start it creates the admin account `admin` / `admin` and says so. Tests: `python -m pytest tests`.
Project id: `build-a-court-booking`.
