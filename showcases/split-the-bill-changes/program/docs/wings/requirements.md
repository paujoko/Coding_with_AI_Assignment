# Requirements

A local web app where one person records a single friend group's shared expenses, split equally among chosen people. It shows each person's balance, suggests the fewest payments to settle up, and records repayments.

## Functional requirements

### REQ-001 Run as a local web app (must)

The app is started with `python -m <package>` and serves its pages (HTML, CSS, JavaScript) from a Python standard-library HTTP server. The user uses it in a browser on the same computer. Without --port, the server tries the default port first and, if it is busy, the next nine ports in order (ten ports in total). It uses the first free one and prints the local address with the port it actually bound. If all ten ports are busy, it stops with a clear message and a non-zero exit code. If the user gives --port <number>, only that exact port is tried; if it is busy, the server stops with a clear message and a non-zero exit code and does not fall back to another port. In every case the server stays bound to 127.0.0.1 only, as REQ-002 requires.

- Given Python 3.12 with no extra packages, the default port is busy and the next nine ports are free, when the user runs `python -m <package>` without --port, then the server binds the next port after the default, prints the local address showing that port, and the app's main page loads in a browser at that address.
- Given the default port and the next nine ports are all busy, when the user runs `python -m <package>` without --port, then the server does not start, prints a clear message saying that all ten ports are taken, and exits with a non-zero code.
- Given the user runs `python -m <package> --port 8123` and port 8123 is busy, when the server starts, then it does not try any other port, prints a clear message saying that port 8123 is busy, and exits with a non-zero code.

### REQ-003 Add a group member (must)

The user can add a friend to the group by entering a name. Members have no accounts or login; they are just names.

- Given the members page, when the user enters the name 'Ana' and submits, then 'Ana' appears in the member list.
- Given the member 'Ana' exists, when the user adds 'ana' (same name ignoring case and surrounding spaces) or an empty name, then the app rejects it with a clear message and the list is unchanged.

### REQ-005 Record an expense (must)

The user can record an expense with a description, a total amount, the member who paid, a date, and the members it is shared among (at least one). The payer may or may not be among those sharing it.

- Given members Ana, Ben and Cy, when the user records 'Dinner', 30.00, paid by Ana, shared among Ana, Ben and Cy, dated today, then the expense appears in the expense list with those details.
- Given the expense form, when the user selects no participants, leaves the description empty, or selects no payer, then the app rejects the expense and shows what is missing.

### REQ-006 Validate expense and repayment amounts (must)

Amounts must be greater than zero and have at most two decimal places. They are handled internally as whole cents to avoid floating-point errors.

- Given the expense form, when the user enters 0, a negative number, text, or a number like 10.005, then the app rejects it with a clear message and nothing is saved.
- Given the user enters 0.10 and then 0.20 as two expenses paid by the same person, when the totals are computed, then they add up to exactly 0.30.

### REQ-007 Split an expense equally (must)

Each expense is divided equally among its chosen participants. When the amount does not divide evenly into cents, the leftover cents are given one each to participants in the order the members were added, so the shares always add up exactly to the total.

- Given a 30.00 expense shared among 3 members, when it is saved, then each share is 10.00.
- Given a 10.00 expense shared among 3 members, when it is saved, then the shares are 3.34, 3.33 and 3.33 (extra cent to the earliest-added member) and sum to 10.00.

### REQ-008 List expenses (must)

The user can see all recorded expenses, newest date first, showing description, amount, payer, date and participants.

- Given three saved expenses with different dates, when the user opens the expense list, then all three are shown ordered from the most recent date to the oldest.

### REQ-010 Delete an expense (should)

The user can delete an expense after confirming; balances are recalculated.

- Given a saved expense, when the user deletes it and confirms, then it no longer appears in the list and balances no longer include it.
- Given the user starts deleting an expense, when they cancel the confirmation, then the expense remains.

### REQ-011 Show each member's balance (must)

The app shows for every member their net balance: what they paid (including repayments they made) minus their shares (including repayments they received). Positive means the group owes them; negative means they owe the group. All balances add up to zero.

- Given Ana paid a 30.00 expense shared equally among Ana, Ben and Cy, when the balances are shown, then Ana is +20.00, Ben is -10.00 and Cy is -10.00.
- Given any set of expenses and repayments, when the balances are shown, then their sum is exactly 0.00.

### REQ-012 Suggest the fewest payments to settle up (must)

The app proposes a list of payments (who pays whom, how much) that brings every balance to zero using the smallest possible number of payments. For groups of up to 10 members with a non-zero balance the number is guaranteed minimal; for larger groups it is at most one fewer than the number of members with a non-zero balance.

- Given balances Ana +20.00, Ben -10.00, Cy -10.00, when the user opens the settle-up view, then it suggests exactly two payments: Ben pays Ana 10.00 and Cy pays Ana 10.00.
- Given balances Ana +10, Ben -10, Cy +5, Dan -5, when the suggestion is shown, then it contains exactly 2 payments, and applying them makes every balance 0.00.
- Given all balances are 0.00, when the user opens the settle-up view, then it says nothing is owed and suggests no payments.

### REQ-013 Record a repayment (must)

The user can record that one member paid another a given amount on a given date. A repayment changes the balances (the payer's balance goes up, the receiver's goes down) but is not an expense and is not split.

- Given Ben owes Ana 10.00, when the user records a repayment of 10.00 from Ben to Ana, then Ben's and Ana's balances from that debt become 0.00.
- Given the repayment form, when the user picks the same member as payer and receiver, or enters an invalid amount, then the app rejects it with a clear message.

### REQ-015 List and delete repayments (should)

The user can see all recorded repayments and delete one after confirming, which recalculates balances.

- Given a recorded repayment, when the user opens the repayment list, then it shows payer, receiver, amount and date.
- Given a recorded repayment, when the user deletes it and confirms, then it is removed and balances are recalculated.

### REQ-016 Use a single currency (must)

All amounts are in one currency, shown with exactly two decimals. No currency choice or conversion is offered.

- Given any amount shown in the app, when the page is displayed, then it has exactly two decimal places and no currency conversion options exist.

### REQ-020 Show total group spending (should)

The app shows at the top of the page the total spent by the group. It is the sum of the amounts of all recorded expenses, computed in whole cents and shown with exactly two decimals as REQ-016 requires. Repayments are not expenses (REQ-013), so they are not counted. The total updates when an expense is added (REQ-005) or deleted (REQ-010). With no expenses it shows 0.00.

- Given no expenses, when the page is shown, then the top of the page shows 0.00; and when the user then records expenses of 30.00 and 10.50, then the top of the page shows 40.50.
- Given expenses of 30.00 and 10.50 and a total of 40.50, when the user deletes the 30.00 expense and confirms, then the total is reduced by 30.00 and shows 10.50.
- Given a total of 40.50, when the user records a repayment of 10.00, then the total still shows 40.50.

## Non-functional requirements

### REQ-002 Serve on the local machine only (should)

The server listens only on the loopback address so that it is not reachable from other computers.

- Given the server is running, when its listening address is inspected, then it is bound to 127.0.0.1 (localhost) and not to all interfaces.

### REQ-017 Keep data between sessions (must)

Members, expenses and repayments are stored on disk (SQLite or a JSON file) by the Python server and are still there after the server is stopped and restarted.

- Given saved members, expenses and repayments, when the server is stopped and started again, then all of them and the resulting balances are shown unchanged.

### REQ-018 Respond quickly (should)

Pages and actions respond fast for a normal group size.

- Given 20 members and 1000 expenses, when the user opens the balances or settle-up view, then the result is displayed within 1 second on an ordinary computer.

### REQ-019 Show clear errors (should)

When input is invalid or an action fails, the app shows a plain-language message next to the form and keeps what the user typed.

- Given the user submits an invalid expense, when the error appears, then the message names the problem field and the other entered values are still in the form.

## Assumptions

- There is a single user (the person running the app) and no login, passwords or permissions; anyone who can open the local address can use the app.
- There is exactly one group, with no group creation or switching.
- Only equal splitting among chosen participants is supported; no percentages, exact amounts or shares.
- One currency with two decimal places; amounts are stored as integer cents, and the currency symbol is not configurable.
- Leftover cents from uneven splits go one each to participants in the order the members were added.
- Member names are unique ignoring case and surrounding spaces; renaming a member is not required.
- Expense dates default to today and can be changed; future dates are allowed.
- A repayment is not an expense: it is not split and only moves balances between two members.
- Suggested payments are advice only; nothing is recorded until the user enters a repayment through the normal repayment form.
- Data is stored in a local file in the app's working or data directory; no export, import, or multi-user sync is included.
- The app is built for a modern desktop browser with JavaScript enabled; mobile layout is not a requirement.
- Left out of this first version at the developer's request: editing an expense (a wrong expense is deleted and entered again), removing a member (members stay once added), and recording a suggested payment as a repayment in one step.
- The default port is 8000, so without --port the server tries ports 8000 to 8009 in order. You did not name a number, so say if you want another.
- A port counts as busy when the server cannot bind it on 127.0.0.1 for any reason, for example because another program is already using it.
- A --port value that is not a whole number from 1 to 65535 is rejected with a clear message and a non-zero exit code, and no server is started.
- The case where the default port is free and used directly is described in REQ-001 but has no separate acceptance criterion, to keep it to three; the busy-port cases you asked for are the ones with criteria.
- The new requirement is REQ-020, the next free id after REQ-019. Existing requirements are unchanged.
- The total spending is shown at the top of the main page (the page the user sees first). Other pages are not required to show it.
- Your four acceptance criteria are kept in substance but combined into three: the 'no expenses shows 0.00' case is checked together with the 40.50 example, so each requirement stays within three criteria.
- The total is shown without a currency choice, like all amounts under REQ-016, and it is not affected by repayments or by the balances.
