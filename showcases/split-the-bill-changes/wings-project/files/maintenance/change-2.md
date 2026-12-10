# Change 2: Show the total amount the group has spent in a visible spot at the top of the page.

Request: Show the total the group has spent at the top of the page.

Kind: New requirement

## Affected requirements
- REQ-008 List expenses: Domain classes, Use cases, fairshare/ledger.py, fairshare/static/app.js, tests/test_ledger.py. Latest test: passed.
- REQ-010 Delete an expense: Domain classes, Use cases, fairshare/ledger.py, fairshare/static/app.js, tests/test_ledger.py. Latest test: partial.
- REQ-016 Use a single currency: Domain classes, fairshare/money.py, fairshare/server.py, fairshare/static/app.js, fairshare/static/index.html, fairshare/static/style.css, tests/test_ledger.py. Latest test: partial.

## Requirements update
Add a new functional requirement (should), with the next free id, called 'Show total group spending'. The app shows at the top of the page the total spent by the group. This is the sum of the amounts of all recorded expenses, in cents, shown with exactly two decimals as REQ-016 requires. Repayments are not expenses (REQ-013), so they are not counted. The total updates when an expense is added or deleted (REQ-005, REQ-010). With no expenses it shows 0.00. Acceptance criteria: (1) Given expenses of 30.00 and 10.50, when the page is shown, then the top of the page shows 40.50. (2) Given that a 30.00 expense is deleted and the deletion is confirmed, then the total is reduced by 30.00. (3) Given a repayment of 10.00 is recorded, then the total does not change. (4) Given no expenses, then the total shows 0.00. Existing requirements keep their text.

## Plan
1. Requirements: add the new 'Show total group spending' requirement with its criteria; keep existing ids.
2. Design: no new diagram expected. Check that the main page layout has room for a total at the top.
3. Refinement: update Domain classes and Use cases to add a total-spent query on the ledger, summing expense cents.
4. Code: add a total_spent method to fairshare/ledger.py. Add a total element to fairshare/static/index.html. Fill it from app.js using the REQ-016 two-decimal format, and refresh it after adding or deleting an expense.
5. Tests: add tests to tests/test_ledger.py for the sum, the 0.00 case, deleting an expense, and repayments being excluded.
6. Deployment: no change; restart the app to pick up the new static files.

## Carried through

Complete since 2026-11-28 10:09 UTC. 34 artifact(s) updated, added or removed (computed by code):

### Requirements
- updated requirements.md: revision 3 -> 4

### Design
- updated design/domain-classes.puml: revision 2 -> 3
- updated design/record-expense.puml: revision 2 -> 3
- updated design/settle-up-suggestion.puml: revision 2 -> 3
- updated design/use-cases.puml: revision 2 -> 3

### Design refinement
- updated refinement/domain-classes.puml: revision 2 -> 3
- updated refinement/record-expense.puml: revision 2 -> 3
- updated refinement/settle-up-suggestion.puml: revision 2 -> 3
- updated refinement/use-cases.puml: revision 2 -> 3
- removed refinement/start-server.puml

### Code generation
- updated reports/code-gaps.md: revision 3 -> 4
- updated app/fairshare/__init__.py: revision 3 -> 4
- updated app/fairshare/ledger.py: revision 3 -> 4
- updated app/fairshare/__main__.py: revision 3 -> 4
- updated app/fairshare/models.py: revision 3 -> 4
- updated app/fairshare/money.py: revision 3 -> 4
- updated app/fairshare/planner.py: revision 3 -> 4
- updated app/fairshare/server.py: revision 3 -> 4
- updated app/fairshare/static/app.js: revision 3 -> 4
- updated app/fairshare/static/index.html: revision 3 -> 4
- updated app/fairshare/static/style.css: revision 3 -> 4
- updated app/fairshare/store.py: revision 3 -> 4

### Testing
- updated reports/test-gaps.md: revision 2 -> 3
- updated reports/test-results.md: revision 2 -> 3
- added app/tests/test_fairshare.py (revision 3)
- removed app/tests/test_ledger.py
- removed app/tests/test_ports.py

### Deployment
- updated app/DEPLOY.md: revision 2 -> 3 (same content)
- updated app/Dockerfile: revision 2 -> 3
- updated app/.dockerignore: revision 2 -> 3
- updated app/run.ps1: revision 2 -> 3 (same content)
- updated app/run.sh: revision 2 -> 3 (same content)
- updated reports/deployment-check.md: revision 2 -> 3
- updated app/RUN.md: revision 2 -> 3