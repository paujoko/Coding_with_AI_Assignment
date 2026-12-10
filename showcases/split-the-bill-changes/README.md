# Split the bill, with changes (medium showcase)

Fairshare: a local web app to record shared expenses in a group, see who owes whom and settle up.

- Created in Wings on 2026-11-26 as a copy of the Split the bill demo project, then changed.
- Model: Claude Sonnet 5.5.
- 17 requirements; all six steps accepted.
- Tests: 19 passed, 0 failed. 7 of 17 requirements are verified by a passing test, 10 only partly (`program/docs/wings/reports/test-results.md`). Wings shows this honestly; it does not block acceptance.
- Deployment check: the smoke run `python -m fairshare --check` started and exited cleanly. Docker itself was not run.

Changes carried through all steps:

1. If port 8000 is busy, take the next free port up to 8009 (`program/docs/wings/maintenance/change-1.md`).
2. Show the total the group has spent at the top of the page (`change-2.md`, REQ-020).
3. Design change: the balance calculation moved into its own class `BalanceCalculator`; code and tests followed the diagrams.

These are the changes shown in the change video of the presentation.

Run: `cd program`, then `python -m fairshare`, then open the address it prints.
Project id for Wings: `split-the-bill-changes`.
