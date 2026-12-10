# Design review

Applied F1, F2, F3 and F4 to the design. 2 findings are still open.

The reviewer's summary before applying: The design is small and consistent: the tools found no mismatched names and all requirements are covered. The main gaps are that the validation and error contract is vague, the settle-up logic has no home, and the cent-split rule has no stated ordering source.

## F1 [medium] Record expense (applied)

Validation is ambiguous. The sequence passes `amountCents` to Ledger, so parsing text like '10.005' or 'abc' into cents must happen in WebServer. Only Ledger is shown returning errors. Ledger also returns a single `error (field, message)`, but REQ-005 and REQ-019 need every missing or invalid field reported at once.

Suggestion: State where text-to-cents parsing and amount rules live (for example a small `Money` parse function used by WebServer, with Ledger enforcing > 0). Have Ledger return a list of (field, message) errors.

## F2 [medium] Class diagram (applied)

`suggestPayments()` and `balances()` sit on Ledger, and the settle-up algorithm (exact partition search plus greedy matching) is its own piece of logic. Ledger already handles validation, state, persistence and queries. The return types, such as a suggested payment, are not modelled.

Suggestion: Extract a `SettlementPlanner` (or `Settlement`) class with `plan(balances)`, returning `Payment(from, to, amountCents)` items. Ledger delegates to it. This can then be tested on its own against the REQ-012 examples.

## F3 [medium] Class diagram (applied)

REQ-007 gives leftover cents to participants in the order members were added. `Expense.shares()` is the only place that applies the rule, but Member has no order attribute and Expense has no stated way to know the order. Participants are associations only.

Suggestion: Add an ordering key to Member (for example a monotonically increasing `id` or `position`). Note that `shares()` sorts participants by it. Say what `shares()` returns, for example a map of memberId to cents.

## F4 [medium] Record expense (applied)

The sequence calls `Expense.shares()` on an Expense that is never created, and saving does not need the shares unless they are persisted. It is unclear whether shares are stored or recomputed when balances are calculated. Balances are what actually use them.

Suggestion: Add the step where Ledger creates the Expense. Say whether shares are derived on demand (the simpler choice, with only integer cents stored) and have `balances()` call `shares()`. Otherwise show them being saved.

## F5 [low] Class diagram

Startup and persistence responsibilities are unclear. Nothing shows who calls `Store.loadAll()` to restore the Ledger (REQ-017), or how WebServer is bound to 127.0.0.1 (REQ-002). `delete(kind, id)` takes a stringly-typed kind. Ledger depends directly on a concrete Store, which makes it hard to test without a disk.

Suggestion: Add a `Ledger.load()` or a constructor that takes the Store. Give `start()` a host/port parameter that defaults to 127.0.0.1. Replace `delete(kind, id)` with `deleteExpense` and `deleteRepayment`, or an enum. Let tests inject an in-memory Store.

## F6 [low] Record expense

Failure handling is only shown for invalid input. If `saveExpense` fails (REQ-019, 'an action fails'), the expense may already be in Ledger's in-memory list. The memory state and the disk then disagree. A threaded standard-library server also shares one Ledger between requests.

Suggestion: Save first and update memory only on success, or roll back. Return a plain-language error to the user. Guard Ledger with a lock if the server is threaded.
