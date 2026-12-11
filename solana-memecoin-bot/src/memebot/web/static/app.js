"use strict";
// Dashboard – reines JavaScript ohne Build. Alle Fremdtexte (Token-Namen!) werden escaped.

let CSRF = "";
let current = "overview";

const $ = (id) => document.getElementById(id);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const eur = (v) => (v === null || v === undefined ? "–" : Number(v).toLocaleString("de-DE",
  { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " €");
const pct = (v) => (v === null || v === undefined ? "–" : Number(v).toLocaleString("de-DE",
  { maximumFractionDigits: 2 }) + " %");
const num = (v, d = 2) => (v === null || v === undefined ? "–" : Number(v).toLocaleString("de-DE",
  { maximumFractionDigits: d }));
const sign = (v) => (v > 0 ? "pos" : v < 0 ? "neg" : "");
const time = (iso) => (iso ? new Date(iso).toLocaleString("de-DE", { dateStyle: "short", timeStyle: "short" }) : "–");
const short = (m) => (m ? esc(m.slice(0, 4) + "…" + m.slice(-4)) : "");
const tokenName = (r) => (r.symbol ? esc(r.symbol) : short(r.mint));

async function api(path, opts = {}) {
  const init = { credentials: "same-origin", headers: {} };
  if (opts.body !== undefined) {
    init.method = "POST";
    init.headers["Content-Type"] = "application/json";
    init.headers["X-CSRF-Token"] = CSRF;
    init.body = JSON.stringify(opts.body);
  }
  const r = await fetch(path, init);
  const ct = r.headers.get("content-type") || "";
  const data = ct.includes("json") ? await r.json() : await r.text();
  if (!r.ok) throw new Error((data && data.detail) || r.statusText);
  return data;
}

function table(cols, rows, onClick) {
  if (!rows.length) return '<p class="muted">Keine Einträge.</p>';
  const head = cols.map((c) => `<th>${esc(c[0])}</th>`).join("");
  const body = rows.map((r, i) => `<tr ${onClick ? `class="click" data-i="${i}"` : ""}>` +
    cols.map((c) => `<td>${c[1](r)}</td>`).join("") + "</tr>").join("");
  return `<table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table>`;
}

function bindRows(el, rows, fn) {
  el.querySelectorAll("tr.click").forEach((tr) => tr.addEventListener("click", () => fn(rows[+tr.dataset.i])));
}

const posCols = [
  ["Token", tokenName], ["Strategie", (r) => esc(r.strategy)], ["Einstand", (r) => eur(r.cost_remaining_eur)],
  ["Wert", (r) => eur(r.value_eur)], ["G/V", (r) => `<span class="${sign(r.unrealized_eur)}">${eur(r.unrealized_eur)}</span>`],
  ["Kurs Δ", (r) => `<span class="${sign(r.change_pct)}">${pct(r.change_pct)}</span>`],
  ["Stop", (r) => num(r.stop_price_usd, 10)], ["TP-Stufe", (r) => esc(r.tp_stage)],
  ["Trailing", (r) => (r.trailing_active ? "ja" : "–")], ["Rest", (r) => pct(r.remaining_share * 100)],
  ["Seit", (r) => time(r.opened_at)],
];

// ------------------------------------------------------------------ Seiten
const pages = {
  async overview() {
    const o = await api("/api/overview");
    $("mode").textContent = o.mode === "live" ? "LIVE" : "PAPER";
    $("mode").className = "badge " + o.mode;
    const state = o.kill_switch ? "NOTFALL-STOPP" : !o.trading_enabled ? "pausiert" : o.buys_blocked ? "Käufe blockiert" : "aktiv";
    $("status-line").textContent = `Status: ${state} · Regime: ${o.regime}`;
    $("kill-banner").classList.toggle("hidden", !o.kill_switch);
    $("kill-banner").textContent = o.kill_switch ? `NOTFALL-STOPP: ${o.kill_reason || ""} – keine neuen Käufe. Quittieren unter „Steuerung“.` : "";
    $("ack-box").classList.toggle("hidden", !o.kill_switch);
    const ac = $("approval-count");
    ac.classList.toggle("hidden", !o.pending_approvals);
    ac.textContent = o.pending_approvals || "";
    const cards = [["Kapital gesamt", eur(o.equity_eur)], ["Frei (USDC)", eur(o.cash_eur)], ["In Positionen", eur(o.positions_eur)],
      ["Realisiert heute", `<span class="${sign(o.realized_today_eur)}">${eur(o.realized_today_eur)}</span>`],
      ["Realisiert gesamt", `<span class="${sign(o.realized_total_eur)}">${eur(o.realized_total_eur)}</span>`],
      ["Offene Positionen", esc(o.open_positions.length)], ["Freigaben offen", esc(o.pending_approvals)],
      ["Vorfälle (24 h)", esc(o.open_incidents)]];
    $("cards").innerHTML = cards.map(([k, v]) => `<div class="card"><div class="k">${esc(k)}</div><div class="v">${v}</div></div>`).join("")
      + (o.rates_error ? `<div class="card"><div class="k">Hinweis</div><div>${esc(o.rates_error)}</div></div>` : "");
    $("ov-positions").innerHTML = table(posCols, o.open_positions);
    $("events").innerHTML = o.events.map((e) => `<li><span class="t">${time(e.ts)}</span>${esc(e.text)}</li>`).join("")
      || '<li class="muted">Noch keine Ereignisse.</li>';
    $("regime").innerHTML = `<p><b>${esc(o.regime)}</b></p><ul>${(o.regime_reasons || []).map((r) => `<li>${esc(r)}</li>`).join("")}</ul>`;
    $("loops").innerHTML = table([["Dienst", (r) => esc(r[0])], ["Läufe", (r) => esc(r[1].runs)],
      ["Fehler", (r) => (r[1].errors ? `<span class="neg">${esc(r[1].errors)}</span>` : "0")],
      ["Zuletzt ok", (r) => time(r[1].last_ok)], ["Letzter Fehler", (r) => esc(r[1].last_error || "")]],
      Object.entries(o.loops || {}));
  },
  async scanner() {
    const rows = await api("/api/scanner");
    $("scanner").innerHTML = table([["Token", tokenName], ["Status", (r) => esc(r.status)], ["Score", (r) => num(r.score, 1)],
      ["Datenqualität", (r) => num(r.data_quality)], ["Sicherheit", (r) => `<span class="cls-${esc(r.security_class)}">${esc(r.security_class || "–")}</span>`],
      ["Risk", (r) => esc(r.risk_score ?? "–")], ["Roundtrip", (r) => pct(r.roundtrip_loss_pct)], ["Seit", (r) => time(r.first_seen_at)]], rows);
  },
  async active() {
    $("active").innerHTML = table(posCols, await api("/api/positions?status=open"));
  },
  async analytics() {
    const a = await api("/api/analytics");
    $("paper-note").classList.toggle("hidden", !a.paper_hinweis);
    const mcols = [["Gruppe", (r) => esc(r[0])], ["Trades", (r) => esc(r[1].trades)], ["Treffer", (r) => pct(r[1].win_rate * 100)],
      ["Profit-Faktor", (r) => num(r[1].profit_factor)], ["Ø je Trade", (r) => eur(r[1].expectancy_eur)],
      ["Summe", (r) => `<span class="${sign(r[1].total_pnl_eur)}">${eur(r[1].total_pnl_eur)}</span>`],
      ["Max. DD", (r) => pct(r[1].max_drawdown_pct)], ["Ø MAE/MFE", (r) => `${pct(r[1].avg_mae_pct)} / ${pct(r[1].avg_mfe_pct)}`]];
    let html = "<h3>Gesamt</h3>" + table(mcols, [["alle", a.gesamt]]);
    for (const [g, d] of Object.entries(a.gruppen)) html += `<h3>Nach ${esc(g)}</h3>` + table(mcols, Object.entries(d));
    $("analytics").innerHTML = html;
    drawEquity(a.equity);
  },
  async trades() {
    const rows = await api("/api/positions?status=closed");
    const el = $("closed");
    el.innerHTML = table([["Token", tokenName], ["Strategie", (r) => esc(r.strategy)], ["Status", (r) => esc(r.status)],
      ["Ergebnis", (r) => `<span class="${sign(r.realized_pnl_eur)}">${eur(r.realized_pnl_eur)}</span>`],
      ["Ausstieg", (r) => esc(r.exit_reason)], ["Geschlossen", (r) => time(r.closed_at)]], rows, true);
    bindRows(el, rows, showTrade);
  },
  async security() {
    const rows = await api("/api/security");
    $("security").innerHTML = table([["Zeit", (r) => time(r.ts)], ["Token", (r) => short(r.mint)],
      ["Klasse", (r) => `<span class="cls-${esc(r.classification)}">${esc(r.classification)}</span>`], ["Risk", (r) => esc(r.risk_score)],
      ["Holder", (r) => esc(r.total_holders ?? "–")], ["Top 10", (r) => pct(r.top10_pct)],
      ["Harte Flags", (r) => esc((r.hard_flags || []).join(", "))],
      ["Faktoren", (r) => esc((r.factors || []).map((f) => `${f.name} +${f.points}`).join(", "))],
      ["Fehlend", (r) => esc((r.missing || []).join(", "))]], rows);
  },
  async smart() {
    const d = await api("/api/smart-money");
    $("smart").innerHTML = `<p>${esc(d.wallets_gesamt)} Wallets, davon ${esc(d.bots)} Bots, ${esc(d.trades_gesamt)} Trades erfasst.</p>`
      + "<h3>Beste Wallets</h3>" + table([["Wallet", (r) => short(r.wallet)], ["Score", (r) => num(r.score, 1)],
        ["Tokens", (r) => esc(r.tokens)], ["Treffer", (r) => esc(r.hits)], ["Fehlgriffe", (r) => esc(r.misses)],
        ["Median danach", (r) => pct(r.median_fwd_pct)], ["Trades/Tag", (r) => num(r.trades_per_day, 1)]], d.top.slice(0, 50))
      + "<h3>Letzte Aktivität dieser Wallets</h3>" + table([["Zeit", (r) => time(r.ts)], ["Wallet", (r) => short(r.wallet)],
        ["Token", (r) => short(r.mint)], ["Art", (r) => esc(r.kind)], ["USD", (r) => num(r.usd)]], d.aktivitaet);
  },
  async learning() {
    const d = await api("/api/learning");
    const run = d.lernlauf;
    let html = `<p>Lernlauf: ${run.laeuft ? "läuft …" : "bereit"}${run.fehler ? ` – <span class="neg">${esc(run.fehler)}</span>` : ""}</p>`;
    if (run.ergebnis) html += `<pre>${esc(JSON.stringify(run.ergebnis, null, 2))}</pre>`;
    html += "<h3>Zustand je Strategie-Version</h3>" + table([["Strategie", (r) => esc(r.strategy)], ["Version", (r) => esc(r.version)],
      ["Status", (r) => `<span class="${r.status === "degradiert" ? "neg" : r.status === "warnung" ? "cls-WARNING" : ""}">${esc(r.status)}</span>`],
      ["Ø letzte Trades", (r) => eur(r.recent_expectancy_eur)], ["PF", (r) => num(r.recent_profit_factor)],
      ["Gründe", (r) => esc((r.reasons || []).join("; "))]], d.health);
    const cats = Object.entries(d.fehler.kategorien);
    html += `<h3>Fehlermuster (${esc(d.fehler.analysiert)} analysierte Trades)</h3>` + table([["Kategorie", (r) => esc(r[0])],
      ["Anzahl", (r) => esc(r[1].anzahl)], ["Summe", (r) => `<span class="${sign(r[1].summe_eur)}">${eur(r[1].summe_eur)}</span>`]], cats);
    html += "<h3>Versionen</h3>" + table([["Strategie", (r) => esc(r.name)], ["Version", (r) => esc(r.version)],
      ["Status", (r) => esc(r.status)], ["Von", (r) => esc(r.created_by)], ["Basis", (r) => esc(r.parent || "")],
      ["", (r) => (r.status === "retired" ? `<button data-rb="${esc(r.version)}">Reaktivieren</button>`
        : r.status === "shadow" ? `<button data-rj="${esc(r.version)}" class="danger">Verwerfen</button>` : "")]], d.versions);
    $("learning").innerHTML = html;
    $("learning").querySelectorAll("button[data-rb]").forEach((b) => b.addEventListener("click", () => versionAction("rollback", b.dataset.rb)));
    $("learning").querySelectorAll("button[data-rj]").forEach((b) => b.addEventListener("click", async () => {
      try { await api("/api/learning/reject", { body: { version: b.dataset.rj, confirmation: "" } }); } catch (e) { alert(e.message); }
      refresh();
    }));
  },
  async strategies() {
    const d = await api("/api/strategies");
    $("strategies").innerHTML = "<h3>Versionen</h3>" + table([["Strategie", (r) => esc(r.name)], ["Version", (r) => esc(r.version)],
      ["Status", (r) => esc(r.status)], ["Von", (r) => esc(r.created_by)], ["Erstellt", (r) => time(r.created_at)]], d.versions)
      + "<h3>Backtests</h3>" + table([["Zeit", (r) => time(r.ts)], ["Gate", (r) => (r.gate_passed ? '<span class="pos">bestanden</span>' : '<span class="neg">nicht bestanden</span>')],
        ["OOS-Trades", (r) => esc(r.metrics?.oos?.trades ?? "–")], ["Gründe", (r) => esc((r.gate_reasons || []).join("; "))],
        ["Bericht", (r) => esc(r.report_path || "")]], d.backtests);
  },
  async control() {
    const [ap, risk, lim, inc, mob] = await Promise.all([api("/api/approvals"), api("/api/risk-decisions"), api("/api/limits"), api("/api/incidents"), api("/api/mobile")]);
    renderMobile(mob);
    const pend = ap.filter((r) => r.status === "pending");
    $("approvals").innerHTML = table([["Token", tokenName], ["Strategie", (r) => esc(r.strategy)], ["Risk", (r) => esc(r.risk_score)],
      ["Verfällt", (r) => time(r.expires_at)], ["Status", (r) => esc(r.status)],
      ["", (r) => (r.status === "pending" ? `<button class="ok" data-ap="${r.id}" data-v="1">Freigeben</button> <button class="danger" data-ap="${r.id}" data-v="0">Ablehnen</button>` : esc(r.note || ""))]],
      ap) + (pend.length ? "" : '<p class="note">Keine offenen Freigaben. WARNING-Signale verfallen nach 10 Minuten.</p>');
    $("approvals").querySelectorAll("button[data-ap]").forEach((b) => b.addEventListener("click", async () => {
      try { await api(`/api/approvals/${b.dataset.ap}`, { body: { approve: b.dataset.v === "1" } }); } catch (e) { alert(e.message); }
      refresh();
    }));
    $("risk").innerHTML = table([["Zeit", (r) => time(r.ts)], ["Token", (r) => short(r.mint)], ["Strategie", (r) => esc(r.strategy)],
      ["OK", (r) => (r.approved ? '<span class="pos">ja</span>' : '<span class="neg">nein</span>')], ["Größe", (r) => eur(r.size_eur)],
      ["Gründe", (r) => esc((r.reasons || []).join("; "))]], risk.slice(0, 30));
    $("limits").innerHTML = `<p class="note">${esc(lim.hinweis)}</p><pre>${esc(JSON.stringify(lim.konfiguration, null, 2))}</pre>`;
    $("incidents").innerHTML = table([["Zeit", (r) => time(r.ts)], ["Stufe", (r) => esc(r.severity)], ["Art", (r) => esc(r.kind)],
      ["Meldung", (r) => esc(r.message)]], inc.incidents.slice(0, 30))
      + table([["Zeit", (r) => time(r.ts)], ["Wer", (r) => esc(r.actor)], ["Aktion", (r) => esc(r.action)]], inc.audit.slice(0, 30));
  },
};

async function versionAction(kind, version) {
  const c = prompt(`Version ${version} aktivieren? Tippe VERSION AKTIVIEREN zur Bestätigung:`);
  if (c === null) return;
  try { await api(`/api/learning/${kind}`, { body: { version, confirmation: c } }); } catch (e) { alert(e.message); }
  refresh();
}

$("learn-btn").addEventListener("click", async () => {
  try { await api("/api/learning/propose", { body: { reason: "" } }); } catch (e) { alert(e.message); }
  refresh();
});
$("shadow-btn").addEventListener("click", async () => {
  $("shadow").innerHTML = '<p class="muted">Prüfe Shadow-Versionen …</p>';
  try {
    const rows = await api("/api/learning/shadow");
    $("shadow").innerHTML = "<h3>Shadow-Versionen</h3>" + table([["Strategie", (r) => esc(r.strategy)], ["Version", (r) => esc(r.version)],
      ["Seit", (r) => time(r.since)], ["Shadow-Trades", (r) => esc(r.candidate.trades)], ["Ø Kandidat", (r) => eur(r.candidate.expectancy_eur)],
      ["Ø aktiv", (r) => eur(r.current.expectancy_eur)], ["Bereit", (r) => (r.ready ? '<span class="pos">ja</span>' : esc(r.reasons.join("; ")))],
      ["", (r) => (r.ready ? `<button class="ok" data-ap="${esc(r.version)}">Aktivieren</button>` : "")]], rows);
    $("shadow").querySelectorAll("button[data-ap]").forEach((b) => b.addEventListener("click", () => versionAction("approve", b.dataset.ap)));
  } catch (e) { $("shadow").textContent = "Fehler: " + e.message; }
});

async function showTrade(r) {
  const d = await api(`/api/trades/${r.id}`);
  $("trade-detail").innerHTML = `<h3>${tokenName(d.position)} – ${esc(d.position.strategy)}</h3>
    <p>Ergebnis <b class="${sign(d.position.realized_pnl_eur)}">${eur(d.position.realized_pnl_eur)}</b>,
    Ausstieg: ${esc(d.position.exit_reason)}, MAE ${pct(d.position.mae_pct)}, MFE ${pct(d.position.mfe_pct)}, Regime ${esc(d.position.regime)}</p>
    ${d.analysis ? `<h4>Analyse</h4><p>${d.analysis.categories.map((c) => `<code>${esc(c)}</code>`).join(" ")}</p><p>${esc(d.analysis.explanation)}</p>`
      : '<p class="muted">Analyse folgt 2 h nach dem Ausstieg.</p>'}
    <h4>Warum gekauft</h4><pre>${esc(JSON.stringify(d.entry_context, null, 2))}</pre>
    <h4>Orders</h4>${table([["Seite", (o) => esc(o.side)], ["Stufe", (o) => esc(o.stage)], ["Status", (o) => esc(o.state)],
      ["Wert", (o) => eur(o.value_eur)], ["Gebühr", (o) => esc(o.fee_eur)], ["Fehler", (o) => esc(o.error || "")]], d.orders)}`;
}

function drawEquity(points) {
  const c = $("equity"), g = c.getContext("2d");
  const w = (c.width = c.clientWidth * devicePixelRatio), h = (c.height = 220 * devicePixelRatio);
  g.clearRect(0, 0, w, h);
  if (points.length < 2) { g.fillStyle = "#8a93a6"; g.font = `${13 * devicePixelRatio}px sans-serif`; g.fillText("Noch keine Kapitalkurve.", 12, 24 * devicePixelRatio); return; }
  const ys = points.map((p) => p.equity_eur), lo = Math.min(...ys), hi = Math.max(...ys), pad = 10 * devicePixelRatio;
  g.strokeStyle = "#5dade2"; g.lineWidth = 2 * devicePixelRatio; g.beginPath();
  ys.forEach((y, i) => { const x = pad + (i / (ys.length - 1)) * (w - 2 * pad); const yy = h - pad - ((y - lo) / ((hi - lo) || 1)) * (h - 2 * pad); i ? g.lineTo(x, yy) : g.moveTo(x, yy); });
  g.stroke();
  g.fillStyle = "#8a93a6"; g.font = `${12 * devicePixelRatio}px sans-serif`;
  g.fillText(eur(hi), pad, pad + 12 * devicePixelRatio); g.fillText(eur(lo), pad, h - pad);
}

// ------------------------------------------------------------------ Steuerung
document.querySelectorAll("button[data-act]").forEach((b) => b.addEventListener("click", async () => {
  if (b.dataset.act === "kill_switch" && !confirm("Notfall-Stopp auslösen? Neue Käufe werden gesperrt, nichts wird automatisch verkauft.")) return;
  try { await api(`/api/control/${b.dataset.act}`, { body: { reason: "" } }); } catch (e) { alert(e.message); }
  refresh();
}));
$("ack-btn").addEventListener("click", async () => {
  try { await api("/api/kill-switch/ack", { body: { confirmation: $("ack-input").value } }); $("ack-input").value = ""; } catch (e) { alert(e.message); }
  refresh();
});
function renderMobile(m) {
  const head = !m.enabled
    ? '<p class="note">Handy-App ist aus. In <code>config/trading.yaml</code> <code>mobile.enabled: true</code> setzen und den Bot neu starten. Anleitung: docs/11_mobile_app.md</p>'
    : !m.running
      ? `<p class="neg">Handy-App ist aktiviert, konnte aber nicht starten (Port ${esc(m.port)} belegt?). Siehe Vorfälle.</p>`
      : `<p class="note">Handy-App läuft lokal auf Port ${esc(m.port)}. Fernzugriff nur über Tailscale: <code>${esc(m.serve_command)}</code>` +
        (m.hostname ? ` → <code>https://${esc(m.hostname)}/m/</code>` : " (Adresse: <code>mobile.hostname</code> eintragen)") + "</p>";
  $("mobile").innerHTML = head + table([["Gerät", (r) => esc(r.name)], ["Tailscale", (r) => esc(r.tailscale_login || "–")],
    ["Zuletzt", (r) => time(r.last_seen_at)], ["Läuft ab", (r) => time(r.expires_at)],
    ["", (r) => (r.active ? `<button class="danger" data-rev="${r.id}">Entfernen</button>` : '<span class="muted">inaktiv</span>')]], m.devices);
  $("mobile").querySelectorAll("button[data-rev]").forEach((b) => b.addEventListener("click", async () => {
    if (!confirm("Gerät entfernen? Es muss danach neu gekoppelt werden.")) return;
    try { await api(`/api/mobile/devices/${b.dataset.rev}/revoke`, { body: { reason: "" } }); } catch (e) { alert(e.message); }
    refresh();
  }));
  $("pair-btn").disabled = !m.running;
}
$("pair-btn").addEventListener("click", async () => {
  const box = $("pair-box");
  try {
    const d = await api("/api/mobile/pairing", { body: { reason: "" } });
    box.innerHTML = `<p>Code: <code class="code">${esc(d.code.slice(0, 4) + "-" + d.code.slice(4))}</code> (gültig ${Math.round(d.expires_sec / 60)} Min., einmalig)</p>` +
      (d.qr ? `<img class="qr" alt="QR-Code zum Koppeln" src="${d.qr}"><p class="note">Mit der Handy-Kamera scannen (Tailscale muss auf dem Handy aktiv sein).</p>`
            : '<p class="note">Kein QR-Code: <code>mobile.hostname</code> ist nicht eingetragen. Code in der Handy-App eingeben.</p>');
    box.classList.remove("hidden");
  } catch (e) { alert(e.message); }
});
$("tax-btn").addEventListener("click", () => {
  const y = $("tax-year").value;
  window.location.href = `/api/export/tax.csv?mode=${encodeURIComponent($("tax-mode").value)}${y ? "&year=" + encodeURIComponent(y) : ""}`;
});

// ------------------------------------------------------------------ Beenden (Option A)
async function showShutdownDialog() {
  const d = await api("/api/shutdown");
  $("shutdown").classList.remove("hidden");
  $("leave-box").classList.add("hidden");
  $("shutdown-msg").textContent = "";
  const n = d.open_positions.length;
  const btns = $("shutdown-buttons");
  if (!n) {
    $("shutdown-body").innerHTML = "<p>Keine offenen Positionen. Bot wird sauber beendet.</p>";
    btns.innerHTML = '<button id="sd-none" class="ok">Beenden</button><button id="sd-cancel">Abbrechen</button>';
    $("sd-none").onclick = () => doShutdown("none", "");
  } else {
    $("shutdown-body").innerHTML = `<p><b>${n} offene Position(en).</b> Ohne laufende App gibt es keinen Stop-Loss.</p>` +
      table([["Token", tokenName], ["Wert", (r) => eur(r.value_eur)], ["G/V", (r) => eur(r.unrealized_eur)]], d.open_positions);
    btns.innerHTML = '<button id="sd-sell" class="ok">Alle verkaufen und beenden</button>' +
      '<button id="sd-leave" class="danger">Ungeschützt offen lassen</button><button id="sd-cancel">Abbrechen</button>';
    $("sd-sell").onclick = () => doShutdown("sell_all", "");
    $("sd-leave").onclick = () => $("leave-box").classList.remove("hidden");
  }
  $("sd-cancel").onclick = () => $("shutdown").classList.add("hidden");
}
$("leave-btn").addEventListener("click", () => doShutdown("leave", $("leave-input").value));

async function doShutdown(choice, confirmation) {
  $("shutdown-msg").textContent = choice === "sell_all" ? "Verkaufe … bitte warten." : "Beende …";
  try {
    const r = await api("/api/shutdown", { body: { choice, confirmation } });
    $("shutdown-msg").textContent = r.not_sold && r.not_sold.length
      ? `${r.not_sold.length} Position(en) konnten nicht verkauft werden (siehe Vorfälle). App wird beendet.` : "Fertig. App wird beendet.";
  } catch (e) { $("shutdown-msg").textContent = "Fehler: " + e.message; }
}
window.showShutdownDialog = showShutdownDialog;   // vom Desktop-Fenster beim Schließen aufgerufen

// ------------------------------------------------------------------ Navigation / Live
document.querySelectorAll("#tabs button").forEach((b) => b.addEventListener("click", () => {
  document.querySelectorAll("#tabs button").forEach((x) => x.classList.toggle("active", x === b));
  document.querySelectorAll(".tab").forEach((t) => t.classList.add("hidden"));
  current = b.dataset.tab;
  $("tab-" + current).classList.remove("hidden");
  refresh();
}));

async function refresh() {
  try { if (current !== "overview") await pages.overview(); await pages[current](); }
  catch (e) { $("status-line").textContent = "Verbindungsfehler: " + e.message; }
}

function connectWs() {
  const ws = new WebSocket(`ws://${location.host}/ws`);
  ws.onmessage = () => refresh();
  ws.onclose = () => setTimeout(connectWs, 3000);
}

(async () => {
  try { CSRF = (await api("/api/session")).csrf; } catch (e) { document.body.textContent = "Nicht angemeldet. Bitte über die App öffnen."; return; }
  refresh();
  connectWs();
  setInterval(refresh, 10000);
})();
