# Flappy Bird (simple showcase)

- Started in Wings on 2026-11-23 with the prompt "Build me flappy bird".
- Model: DeepSeek V4.1 Flash through OpenRouter (the course key).
- 12 requirements at first; requirements, design, design review, code, tests and deployment all accepted.
- Tests: 42 passed, 0 failed (`program/docs/wings/reports/test-results.md`). They check only the Python server and the assets: the game logic is JavaScript, and Wings did not write JavaScript tests yet when this was built (ADR 0020 came two days later). 4 of 13 requirements have a passing test.
- Test strength: 3 of 8 injected bugs caught (`program/docs/wings/reports/test-strength.md`). Injected bugs change Python only, so this says nothing about the game logic.
- Deployment check: the smoke run `python -m flappy --check` started and exited cleanly. Wings does not run Docker; built and run by hand on 2026-12-11 (Docker 28.5, Windows): the image builds and the container answers `GET /` with 200 on the published port.

Change carried through all steps:

1. Typed as "can you do it multiplyer so that I can play it against my firend?": a two-player mode (`program/docs/wings/maintenance/change-1.md`). The analyst added REQ-013 (13 requirements in total); a duplicate REQ-014 it had written was dropped in the next revision.

Consistency check after the change (run on 2026-12-10, computed by code, `program/docs/wings/reports/consistency.md`): design and code disagree in one place. `InputController.modeKey()` is in the code but not in the class diagram. The check found the drift; it was left as it is to show what the check reports.

Run: `cd program`, then `python -m flappy`, then open http://127.0.0.1:8000/.
Project id for Wings: `build-me-flappy-bird`.
