const API = "";
let token = localStorage.getItem("campus_token") || "";
let currentUser = JSON.parse(localStorage.getItem("campus_user") || "null");

function showToast(msg, isError = false) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.className = isError ? "toast error" : "toast";
  setTimeout(() => el.classList.add("hidden"), 4500);
}

async function apiFetch(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const res = await fetch(`${API}${path}`, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `Request failed (${res.status})`);
  return data;
}

function saveSession(authData) {
  token = authData.access_token;
  currentUser = authData.user;
  localStorage.setItem("campus_token", token);
  localStorage.setItem("campus_user", JSON.stringify(currentUser));
  renderUI();
}

function logout() {
  token = "";
  currentUser = null;
  localStorage.removeItem("campus_token");
  localStorage.removeItem("campus_user");
  renderUI();
}

function renderUI() {
  const pill = document.getElementById("user-pill");
  const authSection = document.getElementById("auth-section");
  const adminSection = document.getElementById("admin-section");
  const notifSection = document.getElementById("notifications-section");

  if (currentUser) {
    pill.classList.remove("hidden");
    pill.innerHTML = `<span>${currentUser.name} (${currentUser.role})</span><button class="secondary small" id="logout-btn">Logout</button>`;
    document.getElementById("logout-btn").onclick = logout;
    authSection.classList.add("hidden");
    notifSection.classList.remove("hidden");
    adminSection.classList.toggle("hidden", currentUser.role !== "admin");
    loadNotifications();
    if (currentUser.role === "admin") loadStats();
  } else {
    pill.classList.add("hidden");
    authSection.classList.remove("hidden");
    adminSection.classList.add("hidden");
    notifSection.classList.add("hidden");
  }
  loadEvents();
}

async function loadEvents() {
  const list = document.getElementById("events-list");
  try {
    const events = await apiFetch("/events");
    if (!events.length) {
      list.innerHTML = "<p style='color:#64748b'>No events yet. Log in as an admin to create one.</p>";
      return;
    }
    list.innerHTML = events.map(ev => `
      <div class="event-card">
        <div>
          <strong>${ev.title}</strong>
          <div class="event-meta">
            ${ev.location} &bull;
            <span class="badge ok">${ev.confirmed_count}/${ev.capacity} Confirmed</span>
            <span class="badge warn">${ev.waitlist_count} Waitlisted</span>
            <span>${ev.seats_remaining} seats left</span>
          </div>
        </div>
        <div>
          ${currentUser ? `
            <button class="small" onclick="registerEvent(${ev.id})">Register</button>
            <button class="small danger" onclick="cancelEvent(${ev.id})">Cancel</button>
          ` : "<span class='event-meta'>Log in to register</span>"}
        </div>
      </div>
    `).join("");
  } catch (err) {
    showToast(err.message, true);
  }
}

async function registerEvent(id) {
  try {
    const r = await apiFetch(`/events/${id}/register`, { method: "POST" });
    const pos = r.waitlist_position ? ` (Waitlist #${r.waitlist_position})` : "";
    showToast(`Status: ${r.status}${pos}`);
    renderUI();
  } catch (err) {
    showToast(err.message, true);
  }
}

async function cancelEvent(id) {
  try {
    const r = await apiFetch(`/events/${id}/register`, { method: "DELETE" });
    const extra = r.promoted_student ? ` Promoted: ${r.promoted_student.student_email}` : "";
    showToast(`${r.message}${extra}`);
    renderUI();
  } catch (err) {
    showToast(err.message, true);
  }
}

async function loadStats() {
  try {
    const s = await apiFetch("/admin/stats");
    document.getElementById("stats-grid").innerHTML = `
      <div class="stat-box"><div class="stat-value">${s.total_users}</div><div class="stat-label">Users</div></div>
      <div class="stat-box"><div class="stat-value">${s.total_events}</div><div class="stat-label">Events</div></div>
      <div class="stat-box"><div class="stat-value">${s.total_confirmed}</div><div class="stat-label">Confirmed</div></div>
      <div class="stat-box"><div class="stat-value">${s.total_waitlisted}</div><div class="stat-label">Waitlisted</div></div>
      <div class="stat-box"><div class="stat-value">${s.total_notifications}</div><div class="stat-label">Notifications</div></div>
    `;
  } catch (err) {
    showToast(err.message, true);
  }
}

async function loadNotifications() {
  try {
    const items = await apiFetch("/notifications/me");
    const ul = document.getElementById("notif-list");
    if (!items.length) {
      ul.innerHTML = "<li class='event-meta'>No notifications yet.</li>";
      return;
    }
    ul.innerHTML = items.map(n => `
      <li class="notif-item">
        <strong>[${n.kind}]</strong> ${n.message}
        <span class="event-meta">(${n.dispatch_mode})</span>
      </li>
    `).join("");
  } catch (err) {
    showToast(err.message, true);
  }
}

document.getElementById("register-form").onsubmit = async (e) => {
  e.preventDefault();
  const payload = Object.fromEntries(new FormData(e.target).entries());
  try {
    const data = await apiFetch("/auth/register", { method: "POST", body: JSON.stringify(payload) });
    saveSession(data);
    showToast(`Welcome, ${data.user.name}!`);
  } catch (err) { showToast(err.message, true); }
};

document.getElementById("login-form").onsubmit = async (e) => {
  e.preventDefault();
  const payload = Object.fromEntries(new FormData(e.target).entries());
  try {
    const data = await apiFetch("/auth/login", { method: "POST", body: JSON.stringify(payload) });
    saveSession(data);
    showToast(`Logged in as ${data.user.name}`);
  } catch (err) { showToast(err.message, true); }
};

document.getElementById("create-event-form").onsubmit = async (e) => {
  e.preventDefault();
  const raw = Object.fromEntries(new FormData(e.target).entries());
  raw.capacity = Number(raw.capacity);
  try {
    await apiFetch("/events", { method: "POST", body: JSON.stringify(raw) });
    e.target.reset();
    showToast("Event created!");
    renderUI();
  } catch (err) { showToast(err.message, true); }
};

document.getElementById("refresh-events-btn").onclick = loadEvents;
document.getElementById("refresh-stats-btn").onclick = loadStats;
document.getElementById("refresh-notif-btn").onclick = loadNotifications;

renderUI();
