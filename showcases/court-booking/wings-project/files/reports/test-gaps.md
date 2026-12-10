# Requirements the tests do not fully check

- REQ-001: The CLI path (`python -m courtbooking` printing the local URL) is not run; the test starts the HTTP server through create_server instead.
- REQ-016: The 5-second polling loop, in-place grid updates and the absence of server-sent events are browser behaviour that cannot be exercised here; only the availability JSON endpoint is covered (under REQ-005).
- REQ-018: Response times with 500 members, 10 courts and 5,000 bookings are not measured by these functional tests.
- REQ-022: The notice banner rendering in the browser is done by app.js, which Node cannot import; only the notice data and its persistence across requests are tested.
- REQ-023: The dismiss button in the page is driven by app.js; the dismissal API and that only the dismissed notice disappears are tested, the DOM behaviour is not.