# Session 2026-12-10 s17: README and full test run before the code submission

- **Who:** Paul, Claude Code (Opus 5.5)
- **When:** 15:30 to 16:45 (local time)
- **Commits:** this commit

## Goal

Check `main` after the larger showcase was merged (PR #1) against the project brief, then make the README match the repository for the code submission on 16.12. and run every test of the environment once.

## Human prompts (verbatim)

> kannst du dir das coding with AI repo anschaeun den neusten commit von Linus anschauen dann mir sagen was noch alles gemacht werden muss, so dass ich den code abgeben kann

> Ja, mach 1, 2, 6

> Ja, pushen mit PR

> mache bitte alles das du sleber machen kannst und dann gnaz am schluss sagst du mir was ich machen muss, schaue auch dass die folder strukture und so weiter gut ist und sinn ergibt

## What was done

| Time | Step | By | Result |
|---|---|---|---|
| 15:30 | `main` checked against the brief (C4, C6, C7) | Claude Code | three showcases with program and full project; README did not mention them; several README statements out of date |
| 15:35 | Every showcase program run on a clean checkout of `main` | Claude Code | pytest 42, 19 and 18 pass, the Node test of court booking passes, all three smoke checks start the server |
| 15:40 | Full backend and frontend suites | Claude Code | see Verification |
| 15:45 | README: new section Showcases (table with level, model, tests, verified requirements, injected bugs, changes); status table, model choice and known limits brought up to date | Claude Code | README matches `main` |
| 16:15 | Folder structure: the guided-flow spec moved from `docs/superpowers/specs/` to `docs/process/specs/`, the presentation structure from `docs/process/` to `docs/process/plans/` (links updated); `.claude/` ignored | Claude Code | `docs/` holds only `assets`, `code`, `process` |
| 16:20 | Copies of the three showcase projects in a separate workspace on the mock provider, folders unlinked; Inject bugs on Flappy Bird, Check consistency on Flappy Bird and court booking (both computed by code); results copied back into `showcases/` | Claude Code for Paul, CLI | no model call (count of `agent.llm_call` events unchanged); Flappy Bird 3 of 8 bugs caught and one drift line; court booking: design and code agree |
| 16:35 | Showcase READMEs corrected (Flappy Bird: 12 then 13 requirements, what its tests check; court booking: consistency check done); note in `docs/process/README.md` that "Ben" is Linus | Claude Code | |

## Decisions

- The showcase table shows the numbers after the last change, read from each program's `docs/wings/reports/`, including the weak ones (Flappy Bird: 4 of 13 requirements with a passing test, because its game logic is JavaScript and it was built before ADR 0020).

## Problems and how they were found

| Problem | Found by | Fix |
|---|---|---|
| README said the Anthropic provider and the JavaScript tests were "on another branch", and that the newest flow had no real-model run | reading the README against `git log` and the ADRs | rewritten as of 2026-12-10 |
| Court booking's README and the 2026-12-10 timeline row say Claude Sonnet 5.5, but every model call of its change names `deepseek/deepseek-v4.1-flash-1017` | summing the `agent.llm_call` events per model for the report | READMEs corrected; the timeline row stays as written (append-only), this row is the correction |
| The showcase README of Flappy Bird says 14 requirements; the exported `requirements.md` has 13 (REQ-014 was a duplicate the analyst dropped) | counting the headings | README table uses 13; the showcase README is left as written |

## Verification

- Backend: 599 tests pass, exit code 0, about 10 minutes.
- Frontend: 192 tests pass, `tsc -b --noEmit` clean.
- Showcases: pytest 42, 19, 18 and 1 Node test pass; smoke checks of all three start and answer `GET /` with 200.

## Numbers

- No model calls. Inject bugs on Flappy Bird: 8 test runs, 42 s.

## Open after this session

- Flappy Bird: `InputController.modeKey()` is in the code but not in the class diagram (left as found).
- The project folders of the showcases are unlinked, so `project.json` no longer holds a machine path; the event logs still name the old folders.
