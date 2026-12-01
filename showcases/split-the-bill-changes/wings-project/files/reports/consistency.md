# Consistency check

Computed by code; no model was asked.

## Design and code
- Payment.fromId is in the code but not in the class diagram.
- Payment.toId is in the code but not in the class diagram.

## Requirements
9 of 16 requirements are verified by passing tests.

| Requirement | Design | Code | Tests | Result |
|---|---|---|---|---|
| REQ-001 Run as a local web app | yes | yes | yes | passed |
| REQ-002 Serve on the local machine only | yes | yes | yes | passed |
| REQ-003 Add a group member | yes | yes | yes | partial |
| REQ-005 Record an expense | yes | yes | yes | passed |
| REQ-006 Validate expense and repayment amounts | yes | yes | yes | passed |
| REQ-007 Split an expense equally | yes | yes | yes | passed |
| REQ-008 List expenses | yes | yes | yes | passed |
| REQ-010 Delete an expense | yes | yes | yes | partial |
| REQ-011 Show each member's balance | yes | yes | yes | passed |
| REQ-012 Suggest the fewest payments to settle up | yes | yes | yes | not_met |
| REQ-013 Record a repayment | yes | yes | yes | passed |
| REQ-015 List and delete repayments | yes | yes | yes | partial |
| REQ-016 Use a single currency | yes | yes | yes | partial |
| REQ-017 Keep data between sessions | yes | yes | yes | passed |
| REQ-018 Respond quickly | yes | no | no | not run |
| REQ-019 Show clear errors | yes | yes | no | not run |