# Requirements

A local web app for a tennis club where members book courts in one-hour slots (at most 3 per week), cancel up to 24 hours ahead, and join waiting lists. Admins block courts and see usage, and availability refreshes by polling.

## Functional requirements

### REQ-001 Run as local web app (must)

The system runs in the browser, served locally by a Python standard-library server started with `python -m courtbooking`. Pages are HTML, CSS and JavaScript; logic and data stay in Python.

- Given Python 3.12 with no extra packages, When the user runs `python -m courtbooking`, Then the server starts and prints the local URL.
- Given the server is running, When a browser opens that URL, Then the sign-in page is shown.

### REQ-002 Register member account (must)

A visitor can create a member account with a username and password. Passwords are stored hashed, never in plain text. No e-mail address is required.

- Given an unused username, When a visitor submits a valid username and password, Then a member account is created and the visitor can sign in.
- Given a username already in use, When a visitor tries to register it, Then registration is rejected with a clear message.
- Given a registered account, When the database is inspected, Then the password is not stored in plain text.

### REQ-003 Sign in and sign out (must)

Users sign in with username and password and can sign out. Every page except sign-in and registration requires a signed-in user. Each account has a role: member or admin.

- Given a valid account, When the user submits correct credentials, Then the user is signed in and sees the availability view.
- Given wrong credentials, When the user submits them, Then sign-in is refused and no session is created.
- Given a signed-out browser, When it requests a booking page or API, Then access is refused or redirected to sign-in.

### REQ-004 Initial admin account (must)

On first start with an empty database, the system creates one admin account. Its username and password come from command-line options, or default to `admin` / `admin` with a printed notice to change it.

- Given an empty database, When the server starts for the first time, Then exactly one admin account exists.
- Given the admin account exists, When the server restarts, Then no further admin account is created.

### REQ-005 View court availability (must)

A signed-in user can pick a date and see a grid of all courts against one-hour slots. Each cell shows one of: free, booked, booked by me, blocked for maintenance.

- Given courts and bookings exist, When a member opens a date, Then every court and every slot within opening hours is shown with the correct status.
- Given a slot the member has booked, When the grid is shown, Then that cell is marked as booked by me.
- Given a blocked court, When the grid is shown, Then the blocked slots are marked blocked and cannot be booked.

### REQ-006 Book a free slot (must)

A member can book a free one-hour slot on a court, for a time in the future within the booking window.

- Given a free future slot, When a member books it, Then the slot becomes booked by that member and appears in the member's bookings.
- Given a slot in the past or beyond the booking window, When a member tries to book it, Then the booking is refused with a reason.

### REQ-007 Prevent double booking (must)

A court slot can have at most one active booking, even when two members try to book it at the same moment.

- Given a free slot, When two members submit a booking for it at the same time, Then exactly one succeeds and the other is told the slot is taken.
- Given a booked slot, When another member tries to book it, Then the request is refused and the original booking is unchanged.

### REQ-008 List my bookings (should)

A member can see a list of their own upcoming bookings and their waiting-list entries.

- Given a member with bookings and waiting-list entries, When they open 'My bookings', Then their upcoming bookings and waiting entries are listed with court, date and time.
- Given a booking cancelled by an admin block, When the member opens 'My bookings', Then it is shown as cancelled with the reason 'maintenance'.

### REQ-009 Cancel own booking (must)

A member can cancel their own future booking, subject to the cancellation cutoff rule. The slot becomes free, or goes to the first eligible member on the waiting list.

- Given a member's booking that starts more than the cutoff from now, When they cancel it, Then the booking is removed and the slot is no longer shown as booked by them.
- Given another member's booking, When a member tries to cancel it, Then the request is refused.
- Given a booking whose start time has passed, When the member tries to cancel it, Then the request is refused.

### REQ-010 Join waiting list (must)

When a slot is booked, a member who does not hold it can join that slot's waiting list. A waiting list belongs to one court and one hour.

- Given a slot booked by someone else, When a member joins the waiting list, Then they are added at the end of the queue and see their position.
- Given a member already on the list or holding the booking, When they try to join, Then the request is refused.
- Given a free or blocked slot, When a member tries to join the waiting list, Then the request is refused.

### REQ-011 Leave waiting list (must)

A member can remove themselves from a waiting list.

- Given a member on a waiting list, When they leave it, Then they are removed and the positions of those behind them move up.

### REQ-012 Promote from waiting list (must)

When a booking is cancelled, the first eligible member in the waiting list for that slot automatically receives the booking. Eligibility is defined by the weekly booking limit. If no member on the list is eligible or the list is empty, the slot becomes free.

- Given a booked slot with two eligible members waiting, When the booking is cancelled, Then the first waiting member holds the booking and the second is now first in line.
- Given a booked slot with an empty waiting list, When the booking is cancelled, Then the slot is shown as free.

### REQ-013 Admin blocks a court (must)

An admin can block one court for a date and time range, with a reason such as maintenance. Blocked slots cannot be booked. Existing bookings in the range are cancelled and the waiting lists for those slots are cleared. The cancellation cutoff does not apply to admin blocks.

- Given an admin, When they block court 2 from 10:00 to 13:00 on a future date, Then those slots show as blocked for all users.
- Given a booking inside the blocked range, When the block is saved, Then the booking is cancelled with reason 'maintenance', even if it starts within 24 hours.
- Given a member (not admin), When they try to create a block, Then the request is refused.

### REQ-014 Admin removes a block (must)

An admin can list blocks and remove one, which makes its slots free again. Bookings cancelled by the block are not restored.

- Given an existing block, When an admin removes it, Then its slots show as free.
- Given bookings cancelled by that block, When it is removed, Then they stay cancelled.

### REQ-015 Court usage report (must)

An admin can choose a date range and see, per court, the booked hours, the bookable hours (opening hours minus blocked hours) and the utilisation as a percentage.

- Given a court with 7 booked hours out of 28 bookable hours in the range, When the admin runs the report, Then it shows 7, 28 and 25%.
- Given blocked hours in the range, When the report is run, Then those hours are excluded from the bookable hours.
- Given a member (not admin), When they request the report, Then the request is refused.

### REQ-016 Live availability updates by polling (must)

An open availability page asks a JSON endpoint for the state of the selected date every 5 seconds and updates the grid in place without a page reload. This shows bookings, cancellations, waiting-list changes and admin block changes made by any user. Server-sent events are not used.

- Given an availability page is open, When 5 seconds pass, Then the browser requests the availability JSON endpoint for the displayed date, repeatedly at that interval.
- Given two browsers viewing the same date, When member A books a slot, Then member B's grid shows it as booked within 6 seconds without a page reload.
- Given an admin adds or removes a block or a booking is cancelled, When an open view of that date polls next, Then the grid shows the new state within 6 seconds.
- Given the availability page is open, When its network traffic is inspected, Then no event-stream (server-sent events) connection is used.

### REQ-019 Weekly limit on active bookings (must)

A member can hold at most 3 active future bookings in the same calendar week (Monday to Sunday), counted by the week of the slot. A booking attempt that would make a fourth is refused with a clear message stating the limit. The limit is one configuration constant.

- Given a member with 3 active future bookings in one calendar week, When they try to book a free slot in that same week, Then the booking is refused with a message saying at most 3 bookings per week are allowed.
- Given a member with 3 active future bookings in one week, When they book a free slot in a different calendar week, Then the booking succeeds.
- Given a member with 3 active future bookings in one week, When they cancel one, Then they can book another slot in that week.

### REQ-020 Skip over-limit members on promotion (must)

When a booking is cancelled, a waiting member who would exceed the weekly limit by receiving it is skipped and the next member on the list is considered. A skipped member keeps their place on the list. If nobody on the list is eligible, the slot becomes free.

- Given the first waiting member already holds 2 active bookings in that slot's week and the second holds fewer, When the slot's booking is cancelled, Then the second member receives the booking and the first stays on the list.
- Given every waiting member already holds 2 active bookings in that week, When the booking is cancelled, Then the slot becomes free.
- Given a skipped member, When they view their waiting entries, Then the entry is still listed.

### REQ-021 Cancellation cutoff (must)

A member can cancel a booking only until 24 hours before the slot starts. Later cancellations are refused with a clear message stating the cutoff. The 24 hours are defined once as a configuration constant.

- Given a booking that starts in 30 hours, When the member cancels it, Then the cancellation succeeds.
- Given a booking that starts in 23 hours, When the member cancels it, Then the cancellation is refused with a message saying bookings can only be cancelled up to 24 hours before the start, and the booking is unchanged.
- Given the cutoff constant is changed to 12 hours, When a member cancels a booking that starts in 13 hours, Then the cancellation succeeds.

### REQ-022 Show promotion notice (must)

When a member is promoted from a waiting list into a booking, they see a notice in the app, naming the court, date and time, on every page they open until they dismiss it.

- Given a member is promoted from a waiting list, When they next open any page, Then a notice shows the court, date and time of the new booking.
- Given an undismissed notice, When the member opens further pages, Then the notice is shown on each of them.
- Given a member who was skipped or not promoted, When they open a page, Then no promotion notice is shown.

### REQ-023 Dismiss promotion notice (must)

A member can dismiss a promotion notice. A dismissed notice is not shown again.

- Given a member sees a promotion notice, When they dismiss it, Then it disappears and is not shown on later pages.
- Given a member has two undismissed notices, When they dismiss one, Then the other is still shown.

## Non-functional requirements

### REQ-017 Persistent storage (must)

Accounts, courts, bookings, waiting lists, blocks and undismissed promotion notices are stored in a SQLite file and survive a server restart.

- Given bookings and blocks exist, When the server is stopped and started again, Then all of them are still present with the same state and waiting-list order.
- Given a member has an undismissed promotion notice, When the server is restarted, Then the notice is still shown to that member.

### REQ-018 Responsiveness (should)

Booking a slot, cancelling a booking and loading one day's availability each respond in under 500 ms on a local machine, with a database of 500 members, 10 courts and 5,000 bookings.

- Given a database with 500 members, 10 courts and 5,000 bookings, When a member loads one day's availability, Then the server responds in under 500 ms.
- Given the same database, When a member books a free slot, Then the server responds in under 500 ms.
- Given the same database, When a member cancels a booking, Then the server responds in under 500 ms.

## Assumptions

- The system is a local web app (browser, served by Python on the local machine), not a mobile or desktop app and not hosted in the cloud.
- Members sign in with a self-chosen username and password; there is no e-mail verification or password reset.
- The club has 4 courts named 'Court 1' to 'Court 4', open daily 08:00 to 22:00. Courts and hours are set in a configuration constant, not editable in the UI. The performance test in REQ-018 uses 10 courts, so the court list must be configurable.
- Slots are exactly one hour, starting on the hour.
- Members can book up to 14 days ahead. The only limit on bookings per member is 3 active future bookings per calendar week.
- A calendar week runs Monday to Sunday and a booking counts toward the week its slot falls in. The weekly limit applies to admins booking as members too.
- Cancelled and past bookings do not count toward the weekly limit.
- A member at the weekly limit can still join a waiting list. The limit is checked only when a promotion would happen.
- A skipped member keeps their position on the waiting list and receives no notice about being skipped.
- The number '2' in REQ-020's example scenarios stands for the configured weekly limit; the value enforced is the single configuration constant, currently 3.
- A 'full slot' means one specific court at one specific hour; waiting lists are per court and hour, not across courts.
- A waiting member is promoted automatically on cancellation, with no confirmation step. They see an in-app notice the next time they open a page and the new booking appears in the grid; there is no notification outside the app.
- Promotion notices are stored in the SQLite database and stay until dismissed, even after the booking time has passed.
- The cancellation cutoff is inclusive: a member can cancel when the slot starts exactly 24 hours from now. It applies only to member cancellations, not to admin blocks, and not to leaving a waiting list.
- Waiting-list entries for a slot are deleted when the slot passes.
- Admin blocks cancel existing bookings in the range instead of being refused.
- Admins can also book and use the availability view like members, but there is no admin UI to manage member accounts.
- Times are the server's local time; there is no time-zone handling.
- Court utilisation counts only active bookings, not cancelled ones.
- The polling interval of 5 seconds is a fixed value, and the 6-second criteria allow for the request's response time.
