// Sign-in and registration form logic. Trace: REQ-002, REQ-003
(function () {
  "use strict";
  const msg = document.getElementById("msg");
  function say(text, good) { msg.textContent = text; msg.className = good ? "good" : "bad"; }
  async function post(url, form) {
    const body = { username: form.username.value, password: form.password.value };
    const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    let data = {};
    try { data = await r.json(); } catch (e) { /* no body */ }
    return { ok: r.ok, data: data };
  }
  document.getElementById("signin").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const res = await post("/api/signin", ev.target);
    if (res.ok) { location.href = "/app.html"; } else { say(res.data.error || "Sign-in failed.", false); }
  });
  document.getElementById("register").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const form = ev.target;
    const res = await post("/api/register", form);
    if (res.ok) { say("Account created. You can sign in now.", true); form.reset(); } else { say(res.data.error || "Registration failed.", false); }
  });
  fetch("/api/me").then((r) => { if (r.ok) { location.href = "/app.html"; } });
})();
