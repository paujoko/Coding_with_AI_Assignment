# Split the bill, with changes (medium showcase)

Fairshare: a local web app to record shared expenses in a group, see who owes whom and settle up.

- Created in Wings on 2026-11-26 as a copy of the Split the bill demo project, then changed.
- Model: Claude Sonnet 5.5.
- 17 requirements; all six steps accepted.
- Tests: 19 passed, 0 failed. 7 of 17 requirements are verified by a passing test, 10 only partly (`program/docs/wings/reports/test-results.md`). Wings shows this honestly; it does not block acceptance.
- Test strength after the last change: 5 of 8 injected bugs caught (`program/docs/wings/reports/test-strength.md`); before the changes it was 3 of 8.
- Consistency check after the last change: design and code agree (`program/docs/wings/reports/consistency.md`).
- Deployment check: the smoke run `python -m fairshare --check` started and exited cleanly. Wings does not run Docker; built and run by hand on 2026-12-11 (Docker 28.5, Windows): the image builds and the server answers inside the container, but not on a published port, because the program listens on 127.0.0.1 only. `DEPLOY.md` says so and recommends `--network host` (Linux) or the start scripts; on Windows and macOS the Docker route is therefore not usable as generated.

Changes carried through all steps:

1. If port 8000 is busy, take the next free port up to 8009 (`program/docs/wings/maintenance/change-1.md`).
2. Show the total the group has spent at the top of the page (`change-2.md`, REQ-020).
3. Design change: the balance calculation moved into its own class `BalanceCalculator`; code and tests followed the diagrams.

These are the changes shown in the change video of the presentation.

Run: `cd program`, then `python -m fairshare`, then open the address it prints.
Project id for Wings: `split-the-bill-changes`.
