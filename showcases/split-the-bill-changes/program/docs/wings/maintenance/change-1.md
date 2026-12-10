# Change 1: If the default port is busy, try the next nine ports and use the first free one. Print the address in use. Stop with a message only when all ten are taken. A port given with --port stays exact.

Request: If the default port is already taken, the program should try the next nine ports, use the first free one and print the address it uses; only when all ten are taken should it stop with a message. A port given with --port stays exact.

Kind: Change

## Affected requirements
- REQ-001 Run as a local web app: Domain classes, fairshare/__init__.py, fairshare/__main__.py, fairshare/server.py, fairshare/static/index.html, tests/test_fairshare.py. Latest test: partial.

## Requirements update
Change REQ-001 so startup handles a busy port. Without --port, the server tries the default port first, then the next nine ports in order (ten in total). It uses the first free port and prints the local address with the port it actually bound. If all ten ports are taken, it stops with a clear message and a non-zero exit. If the user gives --port, only that exact port is tried. If it is busy, the server stops with a clear message and does not fall back. Add Given/When/Then criteria for these cases: default port busy, all ten busy, and an explicit --port busy. The server must stay bound to 127.0.0.1 only, as REQ-002 requires.

## Plan
1. Requirements: update REQ-001 with the port fallback, the all-ten-busy stop, the exact --port rule and new criteria.
2. Design: update the domain classes diagram (refinement) for the port-selection step in startup.
3. Code: in fairshare/__main__.py and fairshare/server.py, loop over default port to default+9 on bind failure and print the bound address.
4. Code: keep the loopback-only bind; with an explicit --port, do not retry and exit with a message.
5. Tests: in tests/test_fairshare.py, add cases for default busy, all ten busy and --port busy. Re-run the REQ-001 and REQ-002 tests.

## Carried through

Complete since 2026-11-27 08:44 UTC. 34 artifact(s) updated, added or removed (computed by code):

### Requirements
- updated requirements.md: revision 2 -> 3

### Design
- updated design/domain-classes.puml: revision 1 -> 2
- updated design/record-expense.puml: revision 1 -> 2
- updated design/settle-up-suggestion.puml: revision 1 -> 2
- updated design/use-cases.puml: revision 1 -> 2

### Design refinement
- updated refinement/domain-classes.puml: revision 1 -> 2
- updated refinement/record-expense.puml: revision 1 -> 2
- updated refinement/settle-up-suggestion.puml: revision 1 -> 2
- updated refinement/use-cases.puml: revision 1 -> 2
- added refinement/start-server.puml (revision 1)

### Code generation
- updated reports/code-gaps.md: revision 2 -> 3
- updated app/fairshare/__init__.py: revision 2 -> 3
- updated app/fairshare/ledger.py: revision 2 -> 3
- updated app/fairshare/__main__.py: revision 2 -> 3
- updated app/fairshare/models.py: revision 2 -> 3
- updated app/fairshare/money.py: revision 2 -> 3
- updated app/fairshare/planner.py: revision 2 -> 3
- updated app/fairshare/server.py: revision 2 -> 3
- updated app/fairshare/static/app.js: revision 2 -> 3
- updated app/fairshare/static/index.html: revision 2 -> 3
- updated app/fairshare/static/style.css: revision 2 -> 3
- updated app/fairshare/store.py: revision 2 -> 3

### Testing
- updated reports/test-gaps.md: revision 1 -> 2
- updated reports/test-results.md: revision 1 -> 2
- added app/tests/test_ledger.py (revision 1)
- added app/tests/test_ports.py (revision 1)
- removed app/tests/test_fairshare.py

### Deployment
- updated app/DEPLOY.md: revision 1 -> 2
- updated app/Dockerfile: revision 1 -> 2
- updated app/.dockerignore: revision 1 -> 2
- updated app/run.ps1: revision 1 -> 2
- updated app/run.sh: revision 1 -> 2
- updated reports/deployment-check.md: revision 1 -> 2
- updated app/RUN.md: revision 1 -> 2