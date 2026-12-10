// Page logic: availability grid with 5 s polling, bookings, notices, admin tools.
// Trace: REQ-005, REQ-006, REQ-008, REQ-009, REQ-010, REQ-011, REQ-013, REQ-014, REQ-015, REQ-016, REQ-022, REQ-023
(function () {
  "use strict";
  const $ = (id) => document.getElementById(id);
  let cfg = null;

  function el(tag, text, cls) {
    const e = document.createElement(tag);
    if (text !== undefined) { e.textContent = text; }
    if (cls) { e.className = cls; }
    return e;
  }
  function say(text, good) { $("msg").textContent = text || ""; $("msg").className = good ? "good" : "bad"; }
  function pad(n) { return String(n).padStart(2, "0"); }
  function today(offset) {
    const d = new Date(); d.setDate(d.getDate() + (offset || 0));
    return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());
  }
  function when(iso) { return iso.slice(0, 10) + " " + iso.slice(11, 16); }

  async function api(method, url, body) {
    const opt = { method: method, headers: {} };
    if (body !== undefined) { opt.headers["Content-Type"] = "application/json"; opt.body = JSON.stringify(body); }
    const r = await fetch(url, opt);
    let data = {};
    try { data = await r.json(); } catch (e) { /* no body */ }
    if (r.status === 401) { location.href = "/"; throw new Error("signed out"); }
    if (!r.ok) { throw new Error(data.error || ("Error " + r.status)); }
    return data;
  }

  // ---- availability ----
  function renderGrid(data) {
    const table = $("grid");
    const byKey = {};
    data.cells.forEach((c) => { byKey[c.courtId + "|" + c.hour] = c; });
    table.innerHTML = "";
    const head = table.insertRow();
    head.appendChild(el("th", "Time"));
    cfg.courts.forEach((c) => head.appendChild(el("th", c.name)));
    for (let h = cfg.openHour; h < cfg.closeHour; h++) {
      const row = table.insertRow();
      row.appendChild(el("th", pad(h) + ":00"));
      cfg.courts.forEach((court) => {
        const cell = byKey[court.id + "|" + h];
        const td = row.insertCell();
        if (!cell) { return; }
        const action = cellAction(cell);
        const btn = el("button", cellLabel(cell), "cell status-" + cell.status + (cell.past ? " past" : ""));
        btn.disabled = action === "none";
        btn.addEventListener("click", () => act(action, cell));
        td.appendChild(btn);
      });
    }
  }

  async function loadGrid() {
    const date = $("date").value;
    if (!date) { return; }
    const data = await api("GET", "/api/availability?date=" + encodeURIComponent(date));
    if ($("date").value === date) { renderGrid(data); }
  }

  async function act(action, cell) {
    try {
      if (action === "book") {
        await api("POST", "/api/bookings", { courtId: cell.courtId, start: cell.start });
        say("Booked " + cell.courtName + " at " + when(cell.start) + ".", true);
      } else if (action === "cancel") {
        if (!confirm("Cancel this booking?")) { return; }
        await api("DELETE", "/api/bookings/" + cell.myBookingId);
        say("Booking cancelled.", true);
      } else if (action === "join") {
        const r = await api("POST", "/api/waiting", { courtId: cell.courtId, start: cell.start });
        say("You are number " + r.position + " on the waiting list.", true);
      } else if (action === "leave") {
        await api("DELETE", "/api/waiting/" + cell.myWaitingId);
        say("You left the waiting list.", true);
      }
    } catch (e) { say(e.message, false); }
    refreshAll();
  }

  // ---- my bookings ----
  async function loadMine() {
    const data = await api("GET", "/api/mine");
    const list = $("mine");
    list.innerHTML = "";
    if (!data.items.length) { list.appendChild(el("li", "Nothing upcoming.")); }
    data.items.forEach((it) => {
      const li = el("li");
      let text = it.courtName + ", " + when(it.start);
      if (it.kind === "waiting") { text += " - waiting list, position " + it.position; }
      else if (it.status === "cancelled") { text += " - cancelled (" + it.cancelReason + ")"; }
      else { text += " - booked"; }
      li.appendChild(el("span", text));
      if (it.kind === "waiting" || it.status === "active") {
        const b = el("button", it.kind === "waiting" ? "Leave list" : "Cancel");
        b.addEventListener("click", async () => {
          try {
            await api("DELETE", (it.kind === "waiting" ? "/api/waiting/" : "/api/bookings/") + it.id);
            say(it.kind === "waiting" ? "You left the waiting list." : "Booking cancelled.", true);
          } catch (e) { say(e.message, false); }
          refreshAll();
        });
        li.appendChild(b);
      }
      list.appendChild(li);
    });
  }

  // ---- notices ----
  async function loadNotices() {
    const data = await api("GET", "/api/notices");
    const box = $("notices");
    box.innerHTML = "";
    data.notices.forEach((n) => {
      const div = el("div", undefined, "notice");
      div.appendChild(el("span", "You got a place from the waiting list: " + n.courtName + ", " + when(n.start) + "."));
      const b = el("button", "Dismiss");
      b.addEventListener("click", async () => {
        try { await api("POST", "/api/notices/" + n.id + "/dismiss"); } catch (e) { say(e.message, false); }
        loadNotices();
      });
      div.appendChild(b);
      box.appendChild(div);
    });
  }

  // ---- admin ----
  async function loadBlocks() {
    const data = await api("GET", "/api/blocks");
    const list = $("blocks");
    list.innerHTML = "";
    if (!data.blocks.length) { list.appendChild(el("li", "No blocks.")); }
    data.blocks.forEach((b) => {
      const li = el("li");
      li.appendChild(el("span", b.courtName + ": " + when(b.start) + " to " + when(b.end) + " (" + b.reason + ")"));
      const btn = el("button", "Remove");
      btn.addEventListener("click", async () => {
        try { await api("DELETE", "/api/blocks/" + b.id); say("Block removed.", true); } catch (e) { say(e.message, false); }
        refreshAll();
      });
      li.appendChild(btn);
      list.appendChild(li);
    });
  }

  async function runReport(ev) {
    ev.preventDefault();
    try {
      const data = await api("GET", "/api/report?from=" + $("repfrom").value + "&to=" + $("repto").value);
      const t = $("report");
      t.innerHTML = "";
      const head = t.insertRow();
      ["Court", "Booked hours", "Bookable hours", "Utilisation"].forEach((h) => head.appendChild(el("th", h)));
      data.rows.forEach((r) => {
        const row = t.insertRow();
        [r.court, r.bookedHours, r.bookableHours, r.utilisation + "%"].forEach((v) => row.insertCell().textContent = v);
      });
    } catch (e) { say(e.message, false); }
  }

  async function createBlock(ev) {
    ev.preventDefault();
    try {
      await api("POST", "/api/blocks", {
        courtId: Number($("blockcourt").value), start: $("blockstart").value,
        end: $("blockend").value, reason: $("blockreason").value });
      say("Court blocked.", true);
    } catch (e) { say(e.message, false); }
    refreshAll();
  }

  // ---- tabs, polling, start ----
  function showTab(id) {
    ["tab-avail", "tab-mine", "tab-admin"].forEach((t) => $(t).classList.toggle("hidden", t !== id));
    refreshAll();
  }
  function visible(id) { return !$(id).classList.contains("hidden"); }

  function refreshAll() {
    const jobs = [loadNotices()];
    if (visible("tab-avail")) { jobs.push(loadGrid()); }
    if (visible("tab-mine")) { jobs.push(loadMine()); }
    if (visible("tab-admin")) { jobs.push(loadBlocks()); }
    return Promise.all(jobs).catch(() => { /* shown by the next poll */ });
  }

  async function start() {
    cfg = await api("GET", "/api/me");
    $("who").textContent = cfg.username + " (" + cfg.role + ")";
    if (cfg.role === "admin") { $("admintab").classList.remove("hidden"); }
    cfg.courts.forEach((c) => { const o = el("option", c.name); o.value = c.id; $("blockcourt").appendChild(o); });
    $("date").value = today(0);
    $("repfrom").value = today(0);
    $("repto").value = today(6);
    $("date").addEventListener("change", loadGrid);
    $("reportform").addEventListener("submit", runReport);
    $("blockform").addEventListener("submit", createBlock);
    document.querySelectorAll("nav button").forEach((b) => b.addEventListener("click", () => showTab(b.dataset.tab)));
    $("signout").addEventListener("click", async () => {
      try { await api("POST", "/api/signout"); } catch (e) { /* ignore */ }
      location.href = "/";
    });
    await refreshAll();
    setInterval(refreshAll, cfg.pollSeconds * 1000);
  }
  start();
})();
