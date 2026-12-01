"use strict";
/* Browser UI for Fairshare. Trace: REQ-003, REQ-005, REQ-008, REQ-010, REQ-011, REQ-012, REQ-013, REQ-015, REQ-016, REQ-019, REQ-020 */

let state = { members: [], expenses: [], repayments: [], balances: [], suggestions: [], total: "0.00" };

async function call(method, url, body) {
  const options = { method, headers: { "Content-Type": "application/json" } };
  if (body !== undefined) options.body = JSON.stringify(body);
  const res = await fetch(url, options);
  let data = {};
  try { data = await res.json(); } catch (e) { data = {}; }
  return { ok: res.ok, data };
}

function add(parent, tag, text, cls) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  parent.appendChild(node);
  return node;
}

function empty(node) { while (node.firstChild) node.removeChild(node.firstChild); }

function today() {
  const d = new Date();
  const p = (n) => String(n).padStart(2, "0");
  return d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate());
}

function showErrors(form, errors) {
  form.querySelectorAll(".error").forEach((n) => { n.textContent = ""; });
  (errors || []).forEach((err) => {
    const target = form.querySelector('.error[data-field="' + err.field + '"]') || form.querySelector('.error[data-field="_"]');
    if (target) target.textContent = (target.textContent ? target.textContent + " " : "") + err.message;
  });
}

function fillSelect(select, placeholder) {
  const keep = select.value;
  empty(select);
  const first = add(select, "option", placeholder);
  first.value = "";
  state.members.forEach((m) => { const o = add(select, "option", m.name); o.value = String(m.id); });
  select.value = keep;
}

function renderForms() {
  fillSelect(document.querySelector("#expense-form [name=payer]"), "Choose...");
  fillSelect(document.querySelector("#repayment-form [name=payer]"), "Choose...");
  fillSelect(document.querySelector("#repayment-form [name=receiver]"), "Choose...");
  const box = document.getElementById("expense-participants");
  const checked = new Set(Array.from(box.querySelectorAll("input:checked")).map((i) => i.value));
  empty(box);
  state.members.forEach((m) => {
    const label = add(box, "label");
    const input = add(label, "input");
    input.type = "checkbox";
    input.value = String(m.id);
    input.checked = checked.has(String(m.id));
    add(label, "span", " " + m.name);
  });
}

function render() {
  document.getElementById("total-spent").textContent = state.total || "0.00";

  const members = document.getElementById("member-list");
  empty(members);
  state.members.forEach((m) => add(members, "li", m.name));
  renderForms();

  const body = document.querySelector("#expense-table tbody");
  empty(body);
  state.expenses.forEach((e) => {
    const tr = add(body, "tr");
    add(tr, "td", e.description);
    add(tr, "td", e.amount, "num");
    add(tr, "td", e.payer);
    add(tr, "td", e.date);
    add(tr, "td", e.shares.map((s) => s.name + " " + s.amount).join(", "));
    const cell = add(tr, "td");
    const btn = add(cell, "button", "Delete");
    btn.addEventListener("click", () => removeItem("expenses", e.id, "Delete expense '" + e.description + "'?"));
  });

  const balances = document.getElementById("balance-list");
  empty(balances);
  state.balances.forEach((b) => {
    const li = add(balances, "li");
    add(li, "span", b.name + ": ");
    add(li, "strong", b.amount, b.cents > 0 ? "pos" : (b.cents < 0 ? "neg" : ""));
  });

  const list = document.getElementById("settle-list");
  empty(list);
  state.suggestions.forEach((s) => add(list, "li", s.from + " pays " + s.to + " " + s.amount));
  document.getElementById("settle-empty").style.display = state.suggestions.length ? "none" : "";

  const rbody = document.querySelector("#repayment-table tbody");
  empty(rbody);
  state.repayments.forEach((r) => {
    const tr = add(rbody, "tr");
    add(tr, "td", r.payer);
    add(tr, "td", r.receiver);
    add(tr, "td", r.amount, "num");
    add(tr, "td", r.date);
    const cell = add(tr, "td");
    const btn = add(cell, "button", "Delete");
    btn.addEventListener("click", () => removeItem("repayments", r.id, "Delete this repayment from " + r.payer + " to " + r.receiver + "?"));
  });
}

async function removeItem(kind, id, question) {
  if (!window.confirm(question)) return;
  const res = await call("DELETE", "/api/" + kind + "/" + id);
  if (res.ok) { state = res.data; render(); } else { window.alert("Could not delete."); }
}

async function submitForm(form, url, payload, onSuccess) {
  const res = await call("POST", url, payload);
  if (res.ok) {
    showErrors(form, []);
    state = res.data;
    onSuccess();
    render();
  } else {
    showErrors(form, res.data.errors || [{ field: "_", message: "The action failed." }]);
  }
}

function setup() {
  const memberForm = document.getElementById("member-form");
  const expenseForm = document.getElementById("expense-form");
  const repaymentForm = document.getElementById("repayment-form");
  expenseForm.elements.date.value = today();
  repaymentForm.elements.date.value = today();

  memberForm.addEventListener("submit", (ev) => {
    ev.preventDefault();
    submitForm(memberForm, "/api/members", { name: memberForm.elements.name.value }, () => { memberForm.elements.name.value = ""; });
  });
  expenseForm.addEventListener("submit", (ev) => {
    ev.preventDefault();
    const ids = Array.from(document.querySelectorAll("#expense-participants input:checked")).map((i) => i.value);
    submitForm(expenseForm, "/api/expenses", {
      description: expenseForm.elements.description.value,
      amount: expenseForm.elements.amount.value,
      payerId: expenseForm.elements.payer.value,
      date: expenseForm.elements.date.value,
      participantIds: ids,
    }, () => { expenseForm.elements.description.value = ""; expenseForm.elements.amount.value = ""; });
  });
  repaymentForm.addEventListener("submit", (ev) => {
    ev.preventDefault();
    submitForm(repaymentForm, "/api/repayments", {
      payerId: repaymentForm.elements.payer.value,
      receiverId: repaymentForm.elements.receiver.value,
      amount: repaymentForm.elements.amount.value,
      date: repaymentForm.elements.date.value,
    }, () => { repaymentForm.elements.amount.value = ""; });
  });

  call("GET", "/api/state").then((res) => { if (res.ok) { state = res.data; render(); } });
}

setup();
