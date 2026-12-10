# Requirements the tests do not fully check

- REQ-010: The confirmation and cancel dialog is browser-only (window.confirm in app.js); only deletion and recalculation are tested.
- REQ-019: Keeping typed form values and showing messages next to fields happens in the browser JavaScript, which Node cannot import; only the API error fields are tested.
- REQ-016: The absence of currency-selection controls on the page is not checked; only two-decimal formatting of API values is tested.
- REQ-003: Showing the name in the member list on the page is browser rendering; only the ledger and API are tested.
- REQ-005: The form and expense list display are browser rendering in app.js; only the ledger side is tested.
- REQ-008: The on-page order of the expense list is browser rendering; only the ledger ordering is tested.
- REQ-012: The settle-up view text 'Nothing is owed' is rendered in the browser; only the planner output is tested.
- REQ-020: Showing the total at the top of the page is browser rendering; only the computed total in the API state is tested.
- REQ-001: Printing the local address and a real run via python -m are not tested; the busy-port logic and failure messages are.
- REQ-018: Timing covers balances and settle-up computation only, not rendering in a browser.