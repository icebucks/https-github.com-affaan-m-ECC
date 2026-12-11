"use strict";
// Handy-App: nur lesen + eng begrenzte Aktionen. Alle Daten kommen vom Bot auf dem PC (über Tailscale).
const $ = (id) => document.getElementById(id);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const eur = (v) => (v === null || v === undefined ? "–" : Number(v).toLocaleString("de-DE", { style: "currency", currency: "EUR" }));
const pct = (v) => (v === null || v === undefined ? "" : `${v > 0 ? "+" : ""}${Number(v).toLocaleString("de-DE", { maximumFractionDigits: 1 })} %`);
const sign = (v) => (v > 0 ? "pos" : v < 0 ? "neg" : "");
const time = (iso) => (iso ? new Date(iso).toLocaleString("de-DE", { dateStyle: "short", timeStyle: "short" }) : "–");
const name = (r) => esc(r.symbol || (r.mint ? r.mint.slice(0, 4) + "…" + r.mint.slice(-4) : "?"));
const POLL_MS = 5000;

class HttpError extends Error {
  constructor(status, msg) { super(msg); this.status = status; }
}

async function api(path, body) {
  const init = { credentials: "same-origin", cache: "no-store", headers: {} };
  if (body !== undefined) {
    init.method = "POST";
    init.headers["Content-Type"] = "application/json";
    init.headers["x-memebot"] = "1";
    init.body = JSON.stringify(body);
  }
  let r;
  try { r = await fetch(path, init); } catch (e) { throw new HttpError(0, "PC nicht erreichbar"); }
  const ct = r.headers.get("content-type") || "";
  const data = ct.includes("json") ? await r.json() : null;
  if (!r.ok) throw new HttpError(r.status, (data && data.detail) || r.statusText || "Fehler");
  return data;
}

// ------------------------------------------------------------------ Ansichten
let tab = "home";
let lastOk = null;
function show(view) {
  for (const id of ["pair", "offline"]) $(id).classList.toggle("hidden", view !== id);
  $("app").classList.toggle("hidden", view !== "app");
  $("nav").classList.toggle("hidden", view !== "app");
}
function setTab(t) {
  tab = t;
  document.querySelectorAll("#app > section").forEach((s) => s.classList.toggle("hidden", s.id !== `tab-${t}`));
  document.querySelectorAll("nav button").forEach((b) => b.classList.toggle("active", b.dataset.tab === t));
  refresh();
}
document.querySelectorAll("nav button").forEach((b) => b.addEventListener("click", () => setTab(b.dataset.tab)));

function pill(text, cls) { const p = $("pill"); p.textContent = text; p.className = `pill ${cls}`; }

// ------------------------------------------------------------------ Laden
function renderStatus(d) {
  $("equity").textContent = eur(d.equity_eur);
  $("today").textContent = eur(d.realized_today_eur); $("today").className = sign(d.realized_today_eur);
  $("total").textContent = eur(d.realized_total_eur); $("total").className = sign(d.realized_total_eur);
  $("inpos").textContent = eur(d.positions_eur);
  const tags = [`<span class="tag">${d.mode === "live" ? "LIVE" : "Paper"}</span>`];
  if (d.kill_switch) tags.push('<span class="tag bad">NOTFALL-STOPP</span>');
  else if (!d.trading_enabled) tags.push('<span class="tag warn">pausiert</span>');
  else tags.push('<span class="tag ok">handelt</span>');
  if (d.buys_blocked) tags.push('<span class="tag warn">Käufe gesperrt</span>');
  if (d.regime) tags.push(`<span class="tag">Markt: ${esc(d.regime)}</span>`);
  if (d.started_at) tags.push(`<span class="tag">läuft seit ${esc(time(d.started_at))}</span>`);
  $("state").innerHTML = tags.join("");

  const warn = [];
  if (d.kill_switch) warn.push(`Notfall-Stopp aktiv${d.kill_reason ? ": " + esc(d.kill_reason) : ""}. Quittieren nur am PC.`);
  if (d.rates_error) warn.push(esc(d.rates_error) + " – Werte unvollständig.");
  if (d.loop_errors && d.loop_errors.length) warn.push("Fehler in: " + d.loop_errors.map(esc).join(", "));
  const b = $("banner");
  b.innerHTML = warn.join("<br>");
  b.classList.toggle("hidden", !warn.length);
  b.classList.toggle("warn", !d.kill_switch);

  pill(d.kill_switch ? "NOTFALL-STOPP" : !d.trading_enabled ? "pausiert" : "aktiv", d.kill_switch ? "bad" : !d.trading_enabled ? "warn" : "ok");
  const ap = $("ap-badge"); ap.textContent = d.pending_approvals; ap.classList.toggle("hidden", !d.pending_approvals);
  const ev = $("ev-badge"); ev.textContent = d.open_incidents; ev.classList.toggle("hidden", !d.open_incidents);
  $("device").textContent = `Angemeldet als „${d.device}“.`;

  const pos = d.open_positions || [];
  $("positions").innerHTML = pos.length ? pos.map((p) => `<div class="item">
      <div class="row"><b>${name(p)}</b><b class="${sign(p.unrealized_eur)}">${eur(p.unrealized_eur)}</b></div>
      <div class="row sub"><span>${esc(p.strategy)} · seit ${esc(time(p.opened_at))}</span><span class="${sign(p.change_pct)}">${pct(p.change_pct)}</span></div>
      <div class="row sub"><span>Einsatz ${eur(p.cost_remaining_eur)}</span><span>Wert ${eur(p.value_eur)}</span></div>
    </div>`).join("") : '<p class="muted">Keine offenen Positionen.</p>';
}

const loaders = {
  async home() { renderStatus(await api("/api/m/status")); },
  async approvals() {
    const rows = await api("/api/m/approvals");
    $("approvals").innerHTML = rows.length ? rows.map((r) => `<div class="item">
        <div class="row"><b>${name(r)}</b><span class="sub">Risk ${esc(r.risk_score)}</span></div>
        <div class="row sub"><span>${esc(r.strategy)} · ${esc(r.security_class)}</span><span>bis ${esc(time(r.expires_at))}</span></div>
        <div class="btns gap"><button class="ok" data-ap="${r.id}" data-v="1">Freigeben</button><button class="danger" data-ap="${r.id}" data-v="0">Ablehnen</button></div>
      </div>`).join("") : '<p class="muted">Keine offenen Freigaben.</p>';
    $("approvals").querySelectorAll("button[data-ap]").forEach((b) => b.addEventListener("click", async () => {
      const yes = b.dataset.v === "1";
      if (yes && !confirm("Diesen WARNING-Token wirklich freigeben? Der Bot kauft dann nach seinen normalen Regeln.")) return;
      try { await api(`/api/m/approvals/${b.dataset.ap}`, { approve: yes }); } catch (e) { alert(e.message); }
      refresh();
    }));
  },
  async trades() {
    const rows = await api("/api/m/trades");
    $("trades").innerHTML = rows.length ? rows.map((p) => `<div class="item">
        <div class="row"><b>${name(p)}</b><b class="${sign(p.realized_pnl_eur)}">${eur(p.realized_pnl_eur)}</b></div>
        <div class="row sub"><span>${esc(p.strategy)} · ${esc(p.exit_reason || "")}</span><span>${esc(time(p.closed_at))}</span></div>
      </div>`).join("") : '<p class="muted">Noch keine abgeschlossenen Trades.</p>';
  },
  async events() {
    const d = await api("/api/m/events");
    $("incidents").innerHTML = d.incidents.length ? d.incidents.map((i) => `<div class="item">
        <div class="row"><b class="${i.severity === "critical" || i.severity === "error" ? "neg" : ""}">${esc(i.kind)}</b><span class="sub">${esc(time(i.ts))}</span></div>
        <div class="sub">${esc(i.message)}</div></div>`).join("") : '<p class="muted">Keine Vorfälle.</p>';
    $("events").innerHTML = d.events.length ? d.events.map((e) => `<div class="item">
        <div class="row"><span>${esc(e.text)}</span><span class="sub">${esc(time(e.ts))}</span></div></div>`).join("")
      : '<p class="muted">Seit dem Start keine Ereignisse.</p>';
  },
  async control() { renderStatus(await api("/api/m/status")); },
};

let busy = false;
async function refresh() {
  if (busy) return;
  busy = true;
  try {
    if (tab !== "home" && tab !== "control") renderStatus(await api("/api/m/status"));
    await loaders[tab]();
    lastOk = new Date();
    show("app");
  } catch (e) {
    if (e.status === 401) { show("pair"); pill("nicht gekoppelt", "warn"); }
    else if (e.status === 0 || e.status === 502 || e.status === 503 || e.status === 504) {
      show("offline"); pill("offline", "warn");
      $("offline-since").textContent = lastOk ? `Zuletzt erreicht: ${time(lastOk.toISOString())}` : "";
    } else { pill("Fehler", "bad"); $("banner").textContent = e.message; $("banner").classList.remove("hidden"); }
  } finally { busy = false; }
}

// ------------------------------------------------------------------ Kopplung
const hashCode = new URLSearchParams(location.hash.slice(1)).get("c");
if (hashCode) { $("pair-code").value = hashCode; history.replaceState(null, "", location.pathname); }
$("pair-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  $("pair-msg").textContent = "";
  try {
    await api("/api/m/pair", { code: $("pair-code").value, name: $("pair-name").value });
    $("pair-code").value = "";
    refresh();
  } catch (e) { $("pair-msg").textContent = e.message; }
});

// ------------------------------------------------------------------ Aktionen
document.querySelectorAll("button[data-act]").forEach((b) => b.addEventListener("click", async () => {
  $("ctl-msg").textContent = "";
  try { await api(`/api/m/control/${b.dataset.act}`, { confirmation: "" }); $("ctl-msg").textContent = "Erledigt."; }
  catch (e) { $("ctl-msg").textContent = e.message; }
  refresh();
}));
$("kill").addEventListener("click", () => { $("kill-input").value = ""; $("kill-dlg").showModal(); });
$("kill-dlg").addEventListener("close", async () => {
  if ($("kill-dlg").returnValue !== "ok") return;
  try { await api("/api/m/control/kill_switch", { confirmation: $("kill-input").value }); $("ctl-msg").textContent = "Notfall-Stopp ausgelöst."; }
  catch (e) { $("ctl-msg").textContent = e.message; }
  refresh();
});
$("logout").addEventListener("click", async () => {
  if (!confirm("Dieses Gerät abmelden? Danach ist eine neue Kopplung am PC nötig.")) return;
  try { await api("/api/m/logout", {}); } catch (e) { alert(e.message); }
  refresh();
});
$("retry").addEventListener("click", refresh);

// ------------------------------------------------------------------ Abfrage nur bei sichtbarer App
setInterval(() => { if (document.visibilityState === "visible") refresh(); }, POLL_MS);
document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") refresh(); });
if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js", { scope: "/" }).catch(() => {});
refresh();
