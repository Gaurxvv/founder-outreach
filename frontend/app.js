const state = {
  matches: [],
  selectedFounder: null,
  currentOutreachId: null,
  currentFounderId: null,
};

function switchView(viewName) {
  document.querySelectorAll(".view").forEach((el) => el.classList.remove("active"));
  document.querySelectorAll(".tab").forEach((el) => el.classList.remove("active"));
  document.getElementById(`view-${viewName}`).classList.add("active");
  document.querySelector(`.tab[data-view="${viewName}"]`).classList.add("active");
}

document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    const view = btn.dataset.view;
    switchView(view);
    if (view === "tracker") loadTracker();
  });
});

function splitCsv(val) {
  return val
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

async function api(url, options = {}) {
  const res = await fetch(url, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const msg = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail || data);
    throw new Error(msg || `HTTP ${res.status}`);
  }
  return data;
}

async function init() {
  try {
    const h = await api("/api/health");
    document.getElementById("db-badge").textContent = `${h.startups} startups · ${h.founders} founders`;
  } catch {
    document.getElementById("db-badge").textContent = "API offline";
  }

  try {
    const p = await api("/api/profile");
    if (p) {
      document.getElementById("inp-education").value = (p.education || []).join(", ");
      document.getElementById("inp-companies").value = (p.companies || []).join(", ");
      document.getElementById("inp-skills").value = (p.skills || []).join(", ");
      document.getElementById("inp-interests").value = (p.interests || []).join(", ");
      document.getElementById("inp-raw-cv").value = p.raw_cv_text || "";
    }
    const matches = await api("/api/matches");
    if (matches.length) {
      state.matches = matches;
      renderRanked();
    }
  } catch {
    // No saved profile yet
  }
}

document.getElementById("btn-upload-pdf").addEventListener("click", async () => {
  const fileInput = document.getElementById("cv-file");
  const statusEl = document.getElementById("upload-status");
  if (!fileInput.files.length) {
    statusEl.textContent = "Choose a PDF first.";
    return;
  }
  const fd = new FormData();
  fd.append("file", fileInput.files[0]);
  statusEl.textContent = "Extracting...";
  try {
    const parsed = await api("/api/profile/upload-pdf", { method: "POST", body: fd });
    document.getElementById("inp-education").value = (parsed.education || []).join(", ");
    document.getElementById("inp-companies").value = (parsed.companies || []).join(", ");
    document.getElementById("inp-skills").value = (parsed.skills || []).join(", ");
    document.getElementById("inp-interests").value = (parsed.interests || []).join(", ");
    document.getElementById("inp-raw-cv").value = parsed.raw_cv_text || "";
    statusEl.textContent = `Parsed via ${parsed.parser_used}. Review and save below.`;
  } catch (err) {
    statusEl.textContent = `Error: ${err.message}`;
  }
});

document.getElementById("profile-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    education: splitCsv(document.getElementById("inp-education").value),
    companies: splitCsv(document.getElementById("inp-companies").value),
    skills: splitCsv(document.getElementById("inp-skills").value),
    interests: splitCsv(document.getElementById("inp-interests").value),
    raw_cv_text: document.getElementById("inp-raw-cv").value,
  };
  await api("/api/profile", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  state.matches = await api("/api/matches/rank", { method: "POST" });
  renderRanked();
  switchView("ranked");
});

document.getElementById("btn-rerank").addEventListener("click", async () => {
  state.matches = await api("/api/matches/rank", { method: "POST" });
  renderRanked();
});

function renderRanked() {
  const container = document.getElementById("ranked-list");
  if (!state.matches.length) {
    container.innerHTML = `<p class="muted">No matches yet.</p>`;
    return;
  }
  container.innerHTML = state.matches
    .map((m, idx) => {
      const f = m.founder;
      const chips = (m.reasons || []).map((r) => `<span class="chip">${r}</span>`).join("");
      return `
        <div class="match-card">
          <div>
            <div><strong>#${idx + 1} ${f.name}</strong> · ${f.role} at <strong>${f.startup_name}</strong></div>
            <div class="muted">${f.sector} · ${f.stage} · ${f.city} · College: ${f.college}</div>
            <div class="chips">${chips}</div>
          </div>
          <div style="text-align:right; min-width:170px;">
            <div><span class="badge">Score: ${m.score}</span> <span class="badge ${f.email_status}">${f.email_status}</span></div>
            <div class="actions" style="justify-content:flex-end;">
              <button class="btn secondary" onclick="openFounder(${f.id})">View Profile</button>
              <button class="btn primary" onclick="draftEmail(${f.id})">Draft Email</button>
            </div>
          </div>
        </div>
      `;
    })
    .join("");
}

window.openFounder = async function (founderId) {
  const f = await api(`/api/founders/${founderId}`);
  state.selectedFounder = f;
  const el = document.getElementById("founder-detail");
  el.innerHTML = `
    <div class="section-header">
      <div>
        <h2>${f.name}</h2>
        <div class="muted">${f.role} at <strong>${f.startup_name}</strong> (${f.stage} · ${f.sector} · ${f.city})</div>
      </div>
      <button class="btn primary" onclick="draftEmail(${f.id})">Draft Outreach Email</button>
    </div>
    <p><strong>Bio:</strong> ${f.bio}</p>
    <p><strong>College:</strong> ${f.college} &nbsp;|&nbsp; <strong>Past Companies:</strong> ${(f.past_companies || []).join(", ") || "None listed"}</p>
    <p><strong>Skills:</strong> ${f.skills}</p>
    <p><strong>Email:</strong> ${f.email || "N/A"} <span class="badge ${f.email_status}">${f.email_status}</span> (${f.email_source || "n/a"})</p>
    <hr style="border-color:var(--border); margin:16px 0;" />
    <h3>About ${f.startup_name}</h3>
    <p>${f.description}</p>
    <p><strong>Why work here:</strong> ${f.why_work_here}</p>
    <p class="muted">Sources: <a href="${f.source_url}" target="_blank" style="color:#a5b4fc;">Founder source</a> · <a href="${f.startup_source_url}" target="_blank" style="color:#a5b4fc;">Startup source</a></p>
  `;
  switchView("founder");
};

window.draftEmail = async function (founderId) {
  const res = await api("/api/outreach/draft", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ founder_id: founderId, use_llm: true }),
  });
  state.currentOutreachId = res.id;
  state.currentFounderId = founderId;
  document.getElementById("editor-meta").textContent = `Outreach #${res.id} · Generator: ${res.generator}`;
  document.getElementById("editor-subject").value = res.subject;
  document.getElementById("editor-body").value = res.body;
  updateWordCount();
  showValidation(res.valid, res.violations);
  switchView("editor");
};

function updateWordCount() {
  const txt = document.getElementById("editor-body").value.trim();
  const count = txt ? txt.split(/\s+/).length : 0;
  document.getElementById("editor-word-count").textContent = `${count} words`;
}
document.getElementById("editor-body").addEventListener("input", updateWordCount);

function showValidation(valid, violations = []) {
  const banner = document.getElementById("validation-banner");
  banner.classList.remove("hidden", "ok", "err");
  if (valid) {
    banner.classList.add("ok");
    banner.textContent = "Fact-check passed: all mentioned companies/colleges exist in stored facts.";
  } else {
    banner.classList.add("err");
    banner.textContent = `Fact-check failed: ${violations.join(" | ")}`;
  }
}

document.getElementById("btn-validate").addEventListener("click", async () => {
  if (!state.currentFounderId) return;
  const res = await api("/api/outreach/validate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      founder_id: state.currentFounderId,
      body: document.getElementById("editor-body").value,
    }),
  });
  showValidation(res.valid, res.violations);
});

document.getElementById("btn-save-draft").addEventListener("click", async () => {
  if (!state.currentOutreachId) return;
  await api(`/api/outreach/${state.currentOutreachId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      subject: document.getElementById("editor-subject").value,
      body: document.getElementById("editor-body").value,
    }),
  });
  alert("Draft saved.");
});

async function handleSend(dryRun) {
  if (!state.currentOutreachId) return;
  await api(`/api/outreach/${state.currentOutreachId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      subject: document.getElementById("editor-subject").value,
      body: document.getElementById("editor-body").value,
    }),
  });
  try {
    const res = await api(`/api/outreach/${state.currentOutreachId}/send`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ dry_run: dryRun }),
    });
    alert(`Marked as SENT (delivered to: ${res.delivered_to}).`);
    await loadTracker();
    switchView("tracker");
  } catch (err) {
    alert(`Send failed: ${err.message}`);
  }
}

document.getElementById("btn-send-self").addEventListener("click", () => handleSend(false));
document.getElementById("btn-send-dry").addEventListener("click", () => handleSend(true));
document.getElementById("btn-refresh-tracker").addEventListener("click", loadTracker);

async function loadTracker() {
  const items = await api("/api/outreach");
  const statuses = ["drafted", "sent", "replied", "followup"];
  const board = document.getElementById("tracker-board");
  board.innerHTML = statuses
    .map((st) => {
      const colItems = items.filter((i) => i.status === st);
      const cards = colItems
        .map(
          (i) => `
          <div class="tracker-item">
            <div><strong>${i.founder_name}</strong> (${i.startup_name})</div>
            <div class="muted">${i.subject}</div>
            <select onchange="updateOutreachItem(${i.id}, this.value, null)">
              ${statuses.map((s) => `<option value="${s}" ${s === i.status ? "selected" : ""}>${s}</option>`).join("")}
            </select>
            <textarea rows="2" placeholder="Add notes..." onblur="updateOutreachItem(${i.id}, null, this.value)">${i.notes || ""}</textarea>
          </div>
        `
        )
        .join("");
      return `
        <div class="kanban-col">
          <h3>${st} (${colItems.length})</h3>
          ${cards || '<p class="muted">None</p>'}
        </div>
      `;
    })
    .join("");
}

window.updateOutreachItem = async function (id, status, notes) {
  const payload = {};
  if (status !== null) payload.status = status;
  if (notes !== null) payload.notes = notes;
  await api(`/api/outreach/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (status !== null) await loadTracker();
};

init();
