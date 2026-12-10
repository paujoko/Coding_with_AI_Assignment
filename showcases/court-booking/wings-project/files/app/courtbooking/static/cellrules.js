// Pure rules for one availability cell; no page access, no timers. Trace: REQ-005, REQ-010, REQ-016
"use strict";

function cellAction(cell) {
  if (cell.past || cell.status === "blocked") { return "none"; }
  if (cell.status === "free") { return "book"; }
  if (cell.status === "mine") { return "cancel"; }
  if (cell.status === "booked") { return cell.myWaitingId ? "leave" : "join"; }
  return "none";
}

function cellLabel(cell) {
  let text = { free: "Free", booked: "Booked", mine: "Booked by me", blocked: "Blocked (maintenance)" }[cell.status] || cell.status;
  if (cell.waitingCount > 0) { text += " - " + cell.waitingCount + " waiting"; }
  if (cell.myWaitingPosition) { text += " (you are #" + cell.myWaitingPosition + ")"; }
  return text;
}

if (typeof module !== "undefined" && module.exports) { module.exports = { cellAction, cellLabel }; }
