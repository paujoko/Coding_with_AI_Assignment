# Change 1: Members should be able to hold up to 3 bookings per calendar week instead of 2.

Request: Members may hold at most 3 bookings per week instead of 2.

Kind: Change

## Affected requirements
- REQ-019 Weekly limit on active bookings: Book a slot, Domain classes, courtbooking/booking_service.py, courtbooking/config.py, courtbooking/errors.py, courtbooking/policies.py, tests/test_courtbooking.py. Latest test: passed.

## Requirements update
In REQ-019, change the weekly limit from 2 to 3 active future bookings per calendar week (the configurable constant's value becomes 3); reword the scenario and message accordingly ('at most 3 bookings per week'). Keep the requirement id and the rule that the limit is a single configuration constant. Update the matching assumption ('The only limit on bookings per member is 3 active future bookings per calendar week') and leave REQ-020 unchanged, since it only refers to the weekly limit.

## Plan
1. requirements: edit REQ-019 to a limit of 3 and update the weekly-limit assumption.
2. design/refinement: update 'Book a slot' and 'Domain classes' diagrams where the limit appears.
3. code: set the weekly-limit constant to 3 in courtbooking/config.py; adjust limit message in policies.py/errors.py.
4. tests: change weekly-limit cases in tests/test_courtbooking.py to 3 (third booking refused, fourth refused).
5. deployment: restart the local server so the new constant applies; no migration needed.

## Carried through

Complete since 2026-12-10 13:15 UTC. 64 artifact(s) updated, added or removed (computed by code):

### Requirements
- updated requirements.md: revision 2 -> 3

### Design
- updated design/admin-blocks-a-court.puml: revision 1 -> 2
- updated design/book-a-slot.puml: revision 1 -> 2
- updated design/booking-lifecycle.puml: revision 1 -> 2
- updated design/cancel-and-promote.puml: revision 1 -> 2
- updated design/cancel-and-promote-process.puml: revision 1 -> 2
- updated design/domain-classes.puml: revision 1 -> 2
- updated design/poll-availability.puml: revision 1 -> 2
- updated design/promotion-notices.puml: revision 1 -> 2
- updated design/runtime-components.puml: revision 1 -> 2
- updated design/server-start-up.puml: revision 1 -> 2
- updated design/use-cases.puml: revision 1 -> 2

### Design refinement
- updated refinement/admin-blocks-a-court.puml: revision 1 -> 2
- updated refinement/book-a-slot.puml: revision 1 -> 2
- updated refinement/booking-lifecycle.puml: revision 1 -> 2
- updated refinement/cancel-and-promote.puml: revision 1 -> 2
- updated refinement/cancel-and-promote-process.puml: revision 1 -> 2
- updated refinement/domain-classes.puml: revision 1 -> 2
- updated refinement/join-waiting-list.puml: revision 1 -> 2
- updated refinement/poll-availability.puml: revision 1 -> 2
- updated refinement/promotion-notices.puml: revision 1 -> 2
- updated refinement/runtime-components.puml: revision 1 -> 2
- updated refinement/server-start-up.puml: revision 1 -> 2
- updated refinement/usage-report.puml: revision 1 -> 2
- updated refinement/use-cases.puml: revision 1 -> 2
- added refinement/cancel-and-promote-process-2.puml (revision 1)
- added refinement/sign-in-and-authentication.puml (revision 1)
- removed refinement/sign-in-and-access-control.puml

### Code generation
- updated reports/code-gaps.md: revision 1 -> 3 (same content)
- updated app/courtbooking/api.py: revision 1 -> 3
- updated app/courtbooking/app.py: revision 1 -> 3
- updated app/courtbooking/auth.py: revision 1 -> 3
- updated app/courtbooking/availability_service.py: revision 1 -> 3
- updated app/courtbooking/block_service.py: revision 1 -> 3
- updated app/courtbooking/booking_service.py: revision 1 -> 3
- updated app/courtbooking/config.py: revision 1 -> 3
- updated app/courtbooking/database.py: revision 1 -> 3
- updated app/courtbooking/errors.py: revision 1 -> 3
- updated app/courtbooking/httpserver.py: revision 1 -> 3
- updated app/courtbooking/__init__.py: revision 1 -> 3
- updated app/courtbooking/__main__.py: revision 1 -> 3
- updated app/courtbooking/models.py: revision 1 -> 3
- updated app/courtbooking/notice_service.py: revision 1 -> 3
- updated app/courtbooking/policies.py: revision 1 -> 3
- updated app/courtbooking/report_service.py: revision 1 -> 3
- updated app/courtbooking/static/app.html: revision 1 -> 3
- updated app/courtbooking/static/app.js: revision 1 -> 3
- updated app/courtbooking/static/cellrules.js: revision 1 -> 3
- updated app/courtbooking/static/index.html: revision 1 -> 3
- updated app/courtbooking/static/signin.js: revision 1 -> 3
- updated app/courtbooking/static/style.css: revision 1 -> 3
- updated app/courtbooking/timeutil.py: revision 1 -> 3
- updated app/courtbooking/waiting_service.py: revision 1 -> 3

### Testing
- updated app/tests/cellrules.test.js: revision 1 -> 2
- updated reports/test-gaps.md: revision 1 -> 2
- updated reports/test-results.md: revision 2 -> 3
- updated app/tests/test_courtbooking.py: revision 2 -> 3

### Deployment
- updated app/DEPLOY.md: revision 1 -> 2
- updated app/docker_entry.py: revision 1 -> 2
- updated app/Dockerfile: revision 1 -> 2
- updated app/run.ps1: revision 1 -> 2
- updated app/run.sh: revision 1 -> 2
- updated reports/deployment-check.md: revision 1 -> 2
- updated app/RUN.md: revision 1 -> 2 (same content)