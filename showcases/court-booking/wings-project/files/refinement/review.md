# Design review

Applied F1, F2, F3, F4 and F5 to the design. 3 findings are still open.

The reviewer's summary before applying: The design is coherent and the class and sequence diagrams agree. Eight requirements have no diagram at all, including waiting-list joining and the usage report. The cancel-and-promote flow reads and checks outside its transaction, which risks wrong results under concurrency.

## F1 [high] Cancel and promote (applied)

findBooking and checkCutoff run before transaction(), and the owner, active and not-started checks are not shown in the sequence. Two concurrent cancels, or a cancel racing an admin block, could both pass the checks and promote twice or cancel an already cancelled booking.

Suggestion: Open the transaction first. Then run findBooking, the owner, active and cutoff checks, markCancelled and promoteFirstEligible inside it. Make markCancelled conditional on status = active so the second caller is refused. Name the owner and started refusals (403 and 409) explicitly.

## F2 [medium] all (applied)

The coverage check shows REQ-002, 003, 008, 010, 011, 014, 015 and 018 have no diagram. REQ-010 has several refusal rules (booked by someone else, not holder, no duplicate, not free or blocked, position). REQ-015 computes bookable hours from opening hours minus blocked hours.

Suggestion: Add a sequence for joining the waiting list showing the rule checks and the returned position. Add one for the usage report showing where bookable hours are computed. For that, ReportService and AvailabilityService need an association to Config (courts, hours), which the class diagram lacks. Add a short sign-in sequence that shows how ApiHandler rejects unauthenticated requests.

## F3 [medium] Book a slot (applied)

Double-booking safety rests on a 'unique index', but cancelled bookings stay as rows, so a plain unique index on (court, start) would block rebooking after a cancel. The weekly-limit count and the insert only avoid a race if transaction() takes the write lock up front. The promotion insert can hit the same conflict.

Suggestion: State that the unique constraint is partial (active bookings only). Define transaction() as BEGIN IMMEDIATE on one serialised connection, so the limit check and insert are atomic for the same member as well. Handle the conflict in promotion too.

## F4 [medium] Admin blocks a court (applied)

The class diagram says Block cancels Booking (0..1 to many), but Booking has no blockId, and markCancelled(bookingId, 'maintenance') does not record which block did it. createBlock has no validation of end > start, hour alignment, past ranges, overlap with existing blocks or a valid court. Overlaps would also double-count blocked hours in the report.

Suggestion: Add cancelledByBlockId to Booking and pass blockId to markCancelled. Add a validation step in createBlock, either in a BlockPolicy or in the service.

## F5 [medium] Poll availability (applied)

Every poll from every open browser calls purgePast(), which deletes rows. This is a write inside a GET, and it runs every 5 s per client. It hides cleanup in a read path and adds write contention.

Suggestion: Make getGrid ignore past slots, since a grid for a past date has no waiting entries to show. Run purgePast from a periodic task or at start-up, or inside the write operations.

## F6 [low] Domain classes

BookingPolicy mixes pure time rules (window, cutoff) with a database-backed limit check. Nothing provides the current time, so the cutoff, window and week rules are hard to test. The REQ-021 case 'starts in 23 hours' needs a controllable clock.

Suggestion: Add a Clock abstraction injected into BookingPolicy, or pass 'now' in. Keep the pure rules free of Database and give checkWeeklyLimit a count as input.

## F7 [low] Book a slot

checkWeeklyLimit returns boolean in the class diagram, while checkWindow and checkCutoff return nothing. The sequences treat all of them as raising errors with a reason. How errors map to 400, 403 and 409 is not defined, and the cancel diagram says '403 or 409' without saying which case is which.

Suggestion: Define a small error contract: rule violations raise typed errors such as BookingRuleError, SlotTakenError and NotOwnerError. Make all policy checks raise them, and have ApiHandler map each type to one status code.

## F8 [low] Domain classes

Database has about 30 operations spanning users, sessions, bookings, blocks, waiting lists, notices and reports, so every service depends on one large class. This makes it hard to fake in tests and hard to change.

Suggestion: Split it into focused repositories (UserRepo, BookingRepo, WaitingRepo, BlockRepo, NoticeRepo) that share a connection and transaction. Keep the Database class for connection and schema.
