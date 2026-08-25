// ════════════════════════════════════════════════════════════════
//  STATE
// ════════════════════════════════════════════════════════════════
const state = {
  token:      localStorage.getItem("porter_token") || null,
  user:       null,
  filterType: "all",
  startDate:  null,
  endDate:    null,
};

// ════════════════════════════════════════════════════════════════
//  API HELPER
// ════════════════════════════════════════════════════════════════
async function apiRequest(endpoint, options = {}) {
  const headers = options.headers || {};
  if (state.token) headers["Authorization"] = `Bearer ${state.token}`;
  if (options.body && typeof options.body === "object" && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(options.body);
  }
  try {
    const res = await fetch(endpoint, { ...options, headers });
    if (res.status === 401) {
      state.token = null; state.user = null;
      localStorage.removeItem("porter_token");
      renderAuthView();
      showToast("Session expired. Please sign in again.", "error");
      throw new Error("Unauthorized");
    }
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(typeof err.detail === "string" ? err.detail : (err.message || "Request failed"));
    }
    return res;
  } catch (err) { console.error("API:", err); throw err; }
}

// ════════════════════════════════════════════════════════════════
//  UI HELPERS
// ════════════════════════════════════════════════════════════════
function showToast(msg, type = "info") {
  const c = document.getElementById("toast-container");
  const t = document.createElement("div");
  t.className = `toast ${type}`;
  t.textContent = msg;
  c.appendChild(t);
  setTimeout(() => { t.style.opacity = "0"; setTimeout(() => t.remove(), 300); }, 3500);
}

function fmt(val) {
  const n = Number(val) || 0;
  return `₹ ${n.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

function fmtN(val) { return (Number(val) || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }

function today() { return new Date().toISOString().split("T")[0]; }

function openModal(id)  { document.getElementById(id).classList.add("active"); }
function closeModal(id) { document.getElementById(id).classList.remove("active"); }

function setText(id, txt) {
  const el = document.getElementById(id);
  if (el) el.textContent = txt;
}

// ════════════════════════════════════════════════════════════════
//  LIVE CALCULATION PREVIEW (inside All-In-One modal)
// ════════════════════════════════════════════════════════════════
function calcAioPreview() {
  const porter    = parseFloat(document.getElementById("aio-porter")?.value)       || 0;
  const chai      = parseFloat(document.getElementById("aio-chai")?.value)         || 0;
  const petrol    = parseFloat(document.getElementById("aio-petrol")?.value)       || 0;
  const paytm     = parseFloat(document.getElementById("aio-paytm")?.value)        || 0;
  const paytmEmi  = parseFloat(document.getElementById("aio-paytm-emi")?.value)    || 0;
  const bp        = parseFloat(document.getElementById("aio-bharatpay")?.value)     || 0;
  const bpEmi     = parseFloat(document.getElementById("aio-bharatpay-emi")?.value) || 0;
  const saving    = parseFloat(document.getElementById("aio-daily-saving")?.value)  || 0;

  const porterNet  = porter - chai - petrol;
  const paytmNet   = paytm - paytmEmi;
  const bpNet      = bp - bpEmi - saving;
  const grandNet   = porterNet + paytmNet + bpNet;
  const totalEarned  = porter + paytm + bp;
  const totalDeduct  = chai + petrol + paytmEmi + bpEmi + saving;

  setText("prev-porter-net",   fmt(porterNet));
  setText("prev-paytm-net",    fmt(paytmNet));
  setText("prev-bharatpay-net",fmt(bpNet));
  setText("prev-total-earned", fmt(totalEarned));
  setText("prev-total-deduct", fmt(totalDeduct));
  setText("prev-grand-net",    fmt(grandNet));

  // colour grand net
  const netEl = document.getElementById("prev-grand-net");
  if (netEl) netEl.style.color = grandNet >= 0 ? "#34d399" : "#f87171";
}

// ════════════════════════════════════════════════════════════════
//  BOOT — EVENT LISTENERS
// ════════════════════════════════════════════════════════════════
document.addEventListener("DOMContentLoaded", async () => {
  const t = today();
  ["aio-date","exp-date","income-date"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = t;
  });

  // ── Auth Gate Tabs ──
  const tabLogin    = document.getElementById("auth-tab-login");
  const tabRegister = document.getElementById("auth-tab-register");
  const fLogin      = document.getElementById("form-gate-login");
  const fRegister   = document.getElementById("form-gate-register");

  tabLogin?.addEventListener("click",    () => { tabLogin.classList.add("active");    tabRegister.classList.remove("active"); fLogin.style.display="block"; fRegister.style.display="none"; });
  tabRegister?.addEventListener("click", () => { tabRegister.classList.add("active"); tabLogin.classList.remove("active");    fRegister.style.display="block"; fLogin.style.display="none"; });
  fLogin?.addEventListener("submit",    handleGateLogin);
  fRegister?.addEventListener("submit", handleGateRegister);
  document.getElementById("gate-link-demo")?.addEventListener("click", async e => {
    e.preventDefault();
    document.getElementById("gate-login-email").value    = "demo@porter.com";
    document.getElementById("gate-login-password").value = "porter123";
    await handleGateLogin(new Event("submit"));
  });

  // ── All-In-One modal triggers ──
  const openAio = () => {
    document.getElementById("allinone-edit-id").value = "";
    document.getElementById("form-add-allinone").reset();
    document.getElementById("aio-date").value = today();
    document.getElementById("aio-daily-saving").value = "50";
    document.getElementById("aio-submit-btn").textContent = "💾 Save All-In-One Day Entry";
    calcAioPreview();
    openModal("modal-allinone");
  };
  document.getElementById("btn-open-allinone-modal")?.addEventListener("click", openAio);
  document.getElementById("btn-open-allinone-card")?.addEventListener("click",  openAio);
  document.getElementById("mobile-btn-allinone")?.addEventListener("click",     openAio);

  // Live calc wiring
  document.querySelectorAll(".aio-calc").forEach(inp => inp.addEventListener("input", calcAioPreview));
  document.getElementById("aio-daily-saving")?.addEventListener("input", calcAioPreview);

  // ── Other modal triggers ──
  document.getElementById("btn-open-expense-modal")?.addEventListener("click", () => openModal("modal-expense"));
  document.getElementById("btn-open-income-modal")?.addEventListener("click",  () => openModal("modal-income"));
  document.getElementById("mobile-btn-expense")?.addEventListener("click",     () => openModal("modal-expense"));
  document.getElementById("mobile-btn-income")?.addEventListener("click",      () => openModal("modal-income"));

  // ── Mobile dock ──
  document.getElementById("mobile-btn-excel")?.addEventListener("click",   () => exportFile("excel"));
  document.getElementById("mobile-btn-refresh")?.addEventListener("click", () => { refreshAll(); showToast("Refreshed!", "info"); });

  // ── Close buttons ──
  document.querySelectorAll("[data-close-modal]").forEach(btn =>
    btn.addEventListener("click", e => closeModal(e.target.dataset.closeModal)));

  // ── Filter tabs ──
  document.querySelectorAll(".tab-btn").forEach(btn =>
    btn.addEventListener("click", e => {
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
      e.currentTarget.classList.add("active");
      state.filterType = e.currentTarget.dataset.filter;
      applyFilterTab(state.filterType);
    })
  );
  document.getElementById("btn-apply-filter")?.addEventListener("click", () => {
    state.startDate = document.getElementById("filter-start-date").value || null;
    state.endDate   = document.getElementById("filter-end-date").value   || null;
    refreshAll();
  });
  document.getElementById("btn-refresh-data")?.addEventListener("click", () => { refreshAll(); showToast("Refreshed!", "info"); });

  // ── Export ──
  document.getElementById("btn-export-excel")?.addEventListener("click", () => exportFile("excel"));
  document.getElementById("btn-export-pdf")?.addEventListener("click",   () => exportFile("pdf"));

  // ── Forms ──
  document.getElementById("form-add-allinone")?.addEventListener("submit", handleAddAllInOne);
  document.getElementById("form-add-expense")?.addEventListener("submit",  handleAddExpense);
  document.getElementById("form-add-income")?.addEventListener("submit",   handleAddIncome);

  // ── Search ──
  document.getElementById("search-transactions")?.addEventListener("input",  e => loadTransactions(e.target.value));
  document.getElementById("filter-tx-type")?.addEventListener("change",      () => loadTransactions());

  await checkAuth();
});

function refreshAll() {
  loadDashboard();
  loadDailyRecords();
  loadTransactions();
}

// ════════════════════════════════════════════════════════════════
//  AUTH VIEW SWITCHER
// ════════════════════════════════════════════════════════════════
function renderAuthView() {
  const gate  = document.getElementById("auth-gate-screen");
  const dash  = document.getElementById("main-dashboard-app");
  const auth  = document.getElementById("auth-section");

  if (state.token && state.user) {
    gate.style.display = "none";
    dash.style.display = "block";
    const ini = state.user.name.split(" ").map(n => n[0]).join("").toUpperCase().slice(0, 2);
    auth.innerHTML = `
      <div class="user-profile-badge">
        <div class="user-avatar">${ini}</div>
        <span class="user-name" title="${state.user.email}">${state.user.name}</span>
        <button class="btn btn-secondary btn-sm" id="btn-logout" style="margin-left:6px;padding:3px 8px;">Logout</button>
      </div>`;
    document.getElementById("btn-logout").addEventListener("click", logout);
  } else {
    gate.style.display = "flex";
    dash.style.display = "none";
    auth.innerHTML = "";
  }
}

async function checkAuth() {
  if (!state.token) { renderAuthView(); return; }
  try {
    const res = await apiRequest("/auth/me");
    state.user = await res.json();
    renderAuthView();
    refreshAll();
  } catch {
    state.token = null; state.user = null;
    localStorage.removeItem("porter_token");
    renderAuthView();
  }
}

function logout() {
  state.token = null; state.user = null;
  localStorage.removeItem("porter_token");
  renderAuthView();
  showToast("Logged out successfully.", "info");
}

// ════════════════════════════════════════════════════════════════
//  AUTH HANDLERS
// ════════════════════════════════════════════════════════════════
async function handleGateLogin(e) {
  if (e && e.preventDefault) e.preventDefault();
  const email    = document.getElementById("gate-login-email").value.trim();
  const password = document.getElementById("gate-login-password").value;
  try {
    const res = await fetch("/auth/login", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) {
      if (email === "demo@porter.com") { await autoSetupDemoUser(); return; }
      const err = await res.json();
      throw new Error(err.detail || "Incorrect email or password");
    }
    const d = await res.json();
    state.token = d.access_token; state.user = d.user;
    localStorage.setItem("porter_token", state.token);
    renderAuthView();
    showToast(`Welcome back, ${state.user.name}! 👋`, "success");
    refreshAll();
  } catch (err) { showToast(err.message, "error"); }
}

async function handleGateRegister(e) {
  if (e && e.preventDefault) e.preventDefault();
  const name     = document.getElementById("gate-reg-name").value.trim();
  const email    = document.getElementById("gate-reg-email").value.trim();
  const password = document.getElementById("gate-reg-password").value;
  try {
    const res = await fetch("/auth/register", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password }),
    });
    const d = await res.json();
    if (!res.ok) throw new Error(d.detail || "Registration failed");
    state.token = d.access_token; state.user = d.user;
    localStorage.setItem("porter_token", state.token);
    renderAuthView();
    showToast(`Account created! Welcome, ${state.user.name}! 🎉`, "success");
    refreshAll();
  } catch (err) { showToast(err.message, "error"); }
}

async function autoSetupDemoUser() {
  try {
    const res = await fetch("/auth/register", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: "Demo Driver", email: "demo@porter.com", password: "porter123" }),
    });
    const d = await res.json();
    state.token = d.access_token; state.user = d.user;
    localStorage.setItem("porter_token", state.token);
    renderAuthView();
    await seedDemoData();
    showToast("Demo account loaded with sample records! 🚚", "success");
    refreshAll();
  } catch (err) { showToast("Demo failed: " + err.message, "error"); }
}

async function seedDemoData() {
  try {
    await apiRequest("/records", {
      method: "POST",
      body: {
        date:          today(),
        total_porter:  2500,   porter_cash: 1200, porter_online: 1300,
        chai_nasto:    100,    petrol: 450,
        paytm:         800,    paytm_emi: 150,
        bharatpay:     600,    bharatpay_emi: 100,  daily_saving: 50,
        notes: "Sample day — 10 trips + shop collections",
      }
    });
  } catch(e) { console.log("Seed:", e); }
}

// ════════════════════════════════════════════════════════════════
//  ALL-IN-ONE DAILY RECORD CRUD
// ════════════════════════════════════════════════════════════════
async function handleAddAllInOne(e) {
  e.preventDefault();
  const editId = document.getElementById("allinone-edit-id").value;
  const payload = {
    date:          document.getElementById("aio-date").value,
    total_porter:  parseFloat(document.getElementById("aio-porter").value)        || 0,
    porter_cash:   parseFloat(document.getElementById("aio-porter-cash").value)   || 0,
    porter_online: parseFloat(document.getElementById("aio-porter-online").value) || 0,
    chai_nasto:    parseFloat(document.getElementById("aio-chai").value)           || 0,
    petrol:        parseFloat(document.getElementById("aio-petrol").value)         || 0,
    paytm:         parseFloat(document.getElementById("aio-paytm").value)          || 0,
    paytm_emi:     parseFloat(document.getElementById("aio-paytm-emi").value)      || 0,
    bharatpay:     parseFloat(document.getElementById("aio-bharatpay").value)      || 0,
    bharatpay_emi: parseFloat(document.getElementById("aio-bharatpay-emi").value)  || 0,
    daily_saving:  parseFloat(document.getElementById("aio-daily-saving").value)   ?? 50,
    notes:         document.getElementById("aio-notes").value.trim() || null,
  };

  try {
    if (editId) {
      await apiRequest(`/records/${editId}`, { method: "PUT", body: payload });
      showToast("Record updated successfully! ✅", "success");
    } else {
      await apiRequest("/records", { method: "POST", body: payload });
      showToast("Day entry saved! 💾", "success");
    }
    closeModal("modal-allinone");
    document.getElementById("form-add-allinone").reset();
    document.getElementById("aio-date").value = today();
    document.getElementById("aio-daily-saving").value = "50";
    calcAioPreview();
    refreshAll();
  } catch (err) { showToast(err.message, "error"); }
}

async function loadDailyRecords() {
  if (!state.token) return;
  const tbody = document.getElementById("daily-records-table-body");
  const qs = buildDateParams("&page_size=100");

  try {
    const res  = await apiRequest(`/records${qs}`);
    const data = await res.json();
    const rows = data.items || [];

    if (rows.length === 0) {
      tbody.innerHTML = `<tr><td colspan="17" style="text-align:center;color:var(--text-dim);padding:28px;">No daily records yet. Click <strong>+ New Day</strong> to start!</td></tr>`;
      return;
    }

    tbody.innerHTML = rows.map(r => `
      <tr>
        <td style="font-weight:600;white-space:nowrap;">${r.date}</td>
        <td style="color:var(--porter-yellow);font-weight:700;">${fmt(r.total_porter)}</td>
        <td>${fmt(r.porter_cash)}</td>
        <td>${fmt(r.porter_online)}</td>
        <td style="color:#f87171;">${fmt(r.chai_nasto)}</td>
        <td style="color:#f87171;">${fmt(r.petrol)}</td>
        <td class="col-net">${fmt(r.porter_net)}</td>
        <td style="color:#60a5fa;">${fmt(r.paytm)}</td>
        <td style="color:#f87171;">${fmt(r.paytm_emi)}</td>
        <td class="col-net">${fmt(r.paytm_net)}</td>
        <td style="color:#fb923c;">${fmt(r.bharatpay)}</td>
        <td style="color:#f87171;">${fmt(r.bharatpay_emi)}</td>
        <td style="color:#c084fc;">${fmt(r.daily_saving)}</td>
        <td class="col-net">${fmt(r.bharatpay_net)}</td>
        <td class="col-net" style="font-size:1rem;font-weight:800;">${fmt(r.net_total)}</td>
        <td style="color:var(--text-muted);font-size:0.8rem;">${r.notes || "—"}</td>
        <td style="white-space:nowrap;">
          <button class="btn btn-secondary btn-sm" onclick="editDailyRecord(${r.id})" title="Edit">✏️</button>
          <button class="btn btn-danger btn-sm"    onclick="deleteDailyRecord(${r.id})" title="Delete">🗑️</button>
        </td>
      </tr>`).join("");
  } catch (err) { console.error("loadDailyRecords:", err); }
}

window.editDailyRecord = async function(id) {
  try {
    const res = await apiRequest(`/records/${id}`);
    const r   = await res.json();
    document.getElementById("allinone-edit-id").value     = r.id;
    document.getElementById("aio-date").value             = r.date;
    document.getElementById("aio-porter").value           = r.total_porter  || "";
    document.getElementById("aio-porter-cash").value      = r.porter_cash   || "";
    document.getElementById("aio-porter-online").value    = r.porter_online || "";
    document.getElementById("aio-chai").value             = r.chai_nasto    || "";
    document.getElementById("aio-petrol").value           = r.petrol        || "";
    document.getElementById("aio-paytm").value            = r.paytm         || "";
    document.getElementById("aio-paytm-emi").value        = r.paytm_emi     || "";
    document.getElementById("aio-bharatpay").value        = r.bharatpay     || "";
    document.getElementById("aio-bharatpay-emi").value    = r.bharatpay_emi || "";
    document.getElementById("aio-daily-saving").value     = r.daily_saving  ?? 50;
    document.getElementById("aio-notes").value            = r.notes || "";
    document.getElementById("aio-submit-btn").textContent = "💾 Update Day Record";
    calcAioPreview();
    openModal("modal-allinone");
  } catch (err) { showToast("Could not load record: " + err.message, "error"); }
};

window.deleteDailyRecord = async function(id) {
  if (!confirm("Delete this full day record?")) return;
  try {
    await apiRequest(`/records/${id}`, { method: "DELETE" });
    showToast("Record deleted.", "info");
    refreshAll();
  } catch (err) { showToast(err.message, "error"); }
};

// ════════════════════════════════════════════════════════════════
//  SINGLE EXPENSE / INCOME HANDLERS
// ════════════════════════════════════════════════════════════════
async function handleAddExpense(e) {
  e.preventDefault();
  try {
    await apiRequest("/expense", { method: "POST", body: {
      category:       document.getElementById("exp-category").value,
      amount:         parseFloat(document.getElementById("exp-amount").value),
      payment_method: document.getElementById("exp-payment-method").value,
      date:           document.getElementById("exp-date").value,
      description:    document.getElementById("exp-desc").value.trim(),
    }});
    closeModal("modal-expense");
    document.getElementById("form-add-expense").reset();
    document.getElementById("exp-date").value = today();
    showToast("Expense saved!", "success");
    refreshAll();
  } catch (err) { showToast(err.message, "error"); }
}

async function handleAddIncome(e) {
  e.preventDefault();
  try {
    await apiRequest("/income", { method: "POST", body: {
      amount:      parseFloat(document.getElementById("income-amount").value),
      source:      document.getElementById("income-source").value.trim(),
      date:        document.getElementById("income-date").value,
      description: document.getElementById("income-desc").value.trim(),
    }});
    closeModal("modal-income");
    document.getElementById("form-add-income").reset();
    document.getElementById("income-date").value = today();
    showToast("Income saved!", "success");
    refreshAll();
  } catch (err) { showToast(err.message, "error"); }
}

// ════════════════════════════════════════════════════════════════
//  DASHBOARD METRICS
// ════════════════════════════════════════════════════════════════
async function loadDashboard() {
  if (!state.token) return;
  const qs = buildDateParams("");
  try {
    const res = await apiRequest(`/dashboard${qs}`);
    const d   = await res.json();

    // ── KPI Banner ──
    setText("kpi-porter-net", fmt(d.porter_net));
    setText("kpi-porter-sub", `Total ${fmt(d.total_porter)} − Chai ${fmt(d.chai_nasto)} − Petrol ${fmt(d.petrol)}`);

    const shopNet = (d.paytm_net || 0) + (d.bharatpay_net || 0);
    setText("kpi-shop-net",  fmt(shopNet));
    setText("kpi-shop-sub",  `Paytm Net ${fmt(d.paytm_net)} + BharatPe Net ${fmt(d.bharatpay_net)}`);

    const emiSaving = (d.paytm_emi || 0) + (d.bharatpay_emi || 0) + (d.daily_saving || 0);
    setText("kpi-emi-saving", fmt(emiSaving));
    setText("kpi-emi-sub",    `Paytm EMI ${fmt(d.paytm_emi)} + BP EMI ${fmt(d.bharatpay_emi)} + Saving ${fmt(d.daily_saving)}`);

    const grandNet = d.net_total ?? d.net_earnings ?? 0;
    setText("kpi-net-total", fmt(grandNet));
    setText("kpi-net-sub",   `Porter Net + Paytm Net + BharatPe Net`);
    const netEl = document.getElementById("kpi-net-total");
    if (netEl) netEl.style.color = grandNet >= 0 ? "#34d399" : "#f87171";

    // ── Porter section card ──
    setText("tag-porter-total",  fmt(d.total_porter));
    setText("val-porter-cash",   fmt(d.porter_cash));
    setText("val-porter-online", fmt(d.porter_online));
    setText("val-total-porter",  fmt(d.total_porter));
    setText("val-chai-nasto",    `− ${fmt(d.chai_nasto)}`);
    setText("val-petrol",        `− ${fmt(d.petrol)}`);
    setText("val-porter-net",    fmt(d.porter_net));

    // ── Shop Paytm card ──
    setText("val-paytm",     fmt(d.paytm));
    setText("val-paytm-emi", `− ${fmt(d.paytm_emi)}`);
    setText("val-paytm-net", fmt(d.paytm_net));

    // ── Shop BharatPe card ──
    setText("val-bharatpay",     fmt(d.bharatpay));
    setText("val-bharatpay-emi", `− ${fmt(d.bharatpay_emi)}`);
    setText("val-daily-saving",  `− ${fmt(d.daily_saving)}`);
    setText("val-bharatpay-net", fmt(d.bharatpay_net));

    // ── Grand Summary card ──
    setText("val-sum-porter",   fmt(d.porter_net));
    setText("val-sum-paytm",    fmt(d.paytm_net));
    setText("val-sum-bharatpay",fmt(d.bharatpay_net));
    setText("val-sum-net",      fmt(grandNet));

  } catch (err) { console.error("loadDashboard:", err); }
}

// ════════════════════════════════════════════════════════════════
//  TRANSACTIONS TABLE
// ════════════════════════════════════════════════════════════════
async function loadTransactions(keyword = "") {
  if (!state.token) return;
  const tbody  = document.getElementById("tx-table-body");
  const txType = document.getElementById("filter-tx-type").value;
  const qs     = buildDateParams("&page_size=50");

  try {
    let items = [];

    if (txType === "all" || txType === "income") {
      const r = await apiRequest(`/income${qs}`);
      const d = await r.json();
      items.push(...d.items.map(i => ({ ...i, _type: "Income", _cat: i.source, _pay: "—" })));
    }
    if (txType === "all" || txType === "expense") {
      const r = await apiRequest(`/expense${qs}`);
      const d = await r.json();
      items.push(...d.items.map(e => ({ ...e, _type: "Expense", _cat: e.category, _pay: e.payment_method })));
    }
    if (txType === "all" || txType === "emi") {
      const r = await apiRequest(`/emi${qs}`);
      const d = await r.json();
      items.push(...d.items.map(m => ({ ...m, _type: "EMI", _cat: m.platform, _pay: "Bank" })));
    }

    if (keyword.trim()) {
      const kw = keyword.toLowerCase();
      items = items.filter(tx =>
        (tx.description && tx.description.toLowerCase().includes(kw)) ||
        (tx._cat && tx._cat.toLowerCase().includes(kw)) ||
        tx._type.toLowerCase().includes(kw)
      );
    }

    items.sort((a, b) => new Date(b.date) - new Date(a.date));

    if (!items.length) {
      tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;color:var(--text-dim);padding:25px;">No individual entries yet.</td></tr>`;
      return;
    }

    tbody.innerHTML = items.map(tx => {
      const tagCls = tx._type === "Income" ? "tag-income" : tx._type === "EMI" ? "tag-emi" : "tag-expense";
      const sign   = tx._type === "Income" ? "+" : "−";
      const col    = tx._type === "Income" ? "var(--porter-yellow)" : "#f87171";
      return `<tr>
        <td style="font-weight:500;">${tx.date}</td>
        <td><span class="tag ${tagCls}">${tx._type}</span></td>
        <td style="text-transform:capitalize;font-weight:600;">${tx._cat.replace(/_/g," ")}</td>
        <td style="font-weight:700;color:${col};">${sign} ${fmt(tx.amount)}</td>
        <td style="text-transform:capitalize;">${tx._pay.replace(/_/g," ")}</td>
        <td style="color:var(--text-muted);">${tx.description || "—"}</td>
        <td><button class="btn btn-danger btn-sm" onclick="deleteTransaction('${tx._type.toLowerCase()}',${tx.id})">🗑️</button></td>
      </tr>`;
    }).join("");

  } catch (err) { console.error("loadTransactions:", err); }
}

window.deleteTransaction = async function(type, id) {
  if (!confirm("Delete this record?")) return;
  const ep = type === "income" ? `/income/${id}` : type === "expense" ? `/expense/${id}` : `/emi/${id}`;
  try {
    await apiRequest(ep, { method: "DELETE" });
    showToast("Deleted.", "info");
    loadDashboard(); loadTransactions();
  } catch (err) { showToast(err.message, "error"); }
};

// ════════════════════════════════════════════════════════════════
//  FILTER HELPERS
// ════════════════════════════════════════════════════════════════
function applyFilterTab(tab) {
  const t = today();
  if (tab === "today") {
    state.startDate = t; state.endDate = t;
  } else if (tab === "month") {
    const d = new Date();
    state.startDate = new Date(d.getFullYear(), d.getMonth(), 1).toISOString().split("T")[0];
    state.endDate   = t;
  } else {
    state.startDate = null; state.endDate = null;
  }
  document.getElementById("filter-start-date").value = state.startDate || "";
  document.getElementById("filter-end-date").value   = state.endDate   || "";
  refreshAll();
}

function buildDateParams(extra = "") {
  const parts = [];
  if (state.startDate) parts.push(`start_date=${state.startDate}`);
  if (state.endDate)   parts.push(`end_date=${state.endDate}`);
  return parts.length ? `?${parts.join("&")}${extra}` : extra ? `?${extra.slice(1)}` : "";
}

// ════════════════════════════════════════════════════════════════
//  EXPORT
// ════════════════════════════════════════════════════════════════
async function exportFile(format) {
  if (!state.token) return;
  const ep  = format === "excel" ? "/reports/export-excel" : "/reports/export-pdf";
  const qs  = buildDateParams("");
  showToast(`Generating ${format.toUpperCase()}...`, "info");
  try {
    const res  = await fetch(`${ep}${qs}`, { headers: { Authorization: `Bearer ${state.token}` } });
    if (!res.ok) throw new Error("Export failed");
    const blob = await res.blob();
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement("a");
    a.href     = url;
    a.download = `porter_report_${today()}.${format === "excel" ? "xlsx" : "pdf"}`;
    document.body.appendChild(a); a.click(); a.remove();
    URL.revokeObjectURL(url);
    showToast(`${format.toUpperCase()} downloaded! 📥`, "success");
  } catch (err) { showToast(err.message, "error"); }
}
