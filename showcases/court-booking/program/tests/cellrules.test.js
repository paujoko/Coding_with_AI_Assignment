"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");

const { cellAction, cellLabel } = require("../courtbooking/static/cellrules.js");

function cell(overrides) {
  return Object.assign(
    { status: "free", past: false, waitingCount: 0, myWaitingId: null, myWaitingPosition: null },
    overrides
  );
}

test("REQ-005 availability cell statuses map to the right action and label", () => {
  assert.equal(cellAction(cell({ status: "free" })), "book");
  assert.equal(cellLabel(cell({ status: "free" })), "Free");
  assert.equal(cellAction(cell({ status: "mine" })), "cancel");
  assert.equal(cellLabel(cell({ status: "mine" })), "Booked by me");
  assert.equal(cellAction(cell({ status: "blocked" })), "none");
  assert.equal(cellLabel(cell({ status: "blocked" })), "Blocked (maintenance)");
  assert.equal(cellAction(cell({ status: "free", past: true })), "none");
  assert.equal(cellAction(cell({ status: "mine", past: true })), "none");
  assert.equal(cellLabel(cell({ status: "booked", waitingCount: 1 })), "Booked - 1 waiting");
  const queued = cell({ status: "booked", waitingCount: 2, myWaitingId: 7, myWaitingPosition: 2 });
  assert.equal(cellAction(queued), "leave");
  assert.equal(cellLabel(queued), "Booked - 2 waiting (you are #2)");
});
