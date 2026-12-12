# Session 2026-12-12 s19: final check before the code submission

- **Who:** Paul, Claude Code (Opus 5.5)
- **When:** 13:30 to 14:30 (local time)
- **Commits:** this commit

## Goal

Make sure `main` is ready to hand in, and that the README alone gives a complete overview.

## Human prompts (verbatim)

> bitte kannst du das Reademe auch noch etwas besser gestalten udn rein schirben, wo sie was durhclesen können etc. also dass sie nur das durchlesen müssen und einen kompletten überblick erhalten

> schaue nochmals alles druch ob alles auf final abgabe level vorbereitet ist, wenn das so ist committe merge auf main

## What was done

| Time | Step | By | Result |
|---|---|---|---|
| 13:45 | README: reading guide (question, section, details) and direct links to generated artifacts | Claude Code | |
| 13:50 | Inject bugs on Split the bill and court booking, Check consistency on Split the bill, on copies with the mock provider; results copied back | Claude Code for Paul, CLI | Split the bill 5 of 8 (3 of 8 before its changes), design and code agree; court booking 4 of 8 again; no model call |
| 14:00 | Links in all Markdown files, API keys in the whole git history, quick start on a fresh clone | Claude Code | see Verification |

## Problems and how they were found

| Problem | Found by | Fix |
|---|---|---|
| The README said every showcase number is the state after the last change, but the injected bugs of Split the bill and court booking and the consistency check of Split the bill were older than their last change. Claude Code had written that sentence in s17 without checking the dates | comparing the dates of the saved artifacts in `events.jsonl` | measured again, README and showcase READMEs updated |

## Verification

- Fresh public clone, README quick start on Windows with Python 3.14 and Node 24: the backend starts on the demo model without a key, the frontend installs and builds.
- Showcase tests: pytest 42, 19, 18 and 1 Node test pass.
- No broken relative links in the Markdown files; no API key found in the git history.
- The code in `backend/` and `frontend/` is unchanged since the full test runs of 2026-12-10 (599 backend, 192 frontend tests).

## Numbers

- No model calls.

## Open after this session

- Nothing for the code submission.
