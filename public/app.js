const queueEl = document.getElementById("queue");
const detailEl = document.getElementById("detail");
const healthEl = document.getElementById("health");
let currentId = null;

async function api(path, options) {
  const response = await fetch(path, options);
  const body = await response.json();
  if (!response.ok) {
    throw new Error(body.error || "Request failed");
  }
  return body;
}

function pill(text) {
  return `<span class="pill">${text}</span>`;
}

async function loadHealth() {
  const health = await api("/api/health");
  healthEl.textContent = health.watchman
    ? `Watchman ready. PEP ${health.pep}. Submit path absent.`
    : `Live Watchman is off. Screening uses the recorded run. PEP ${health.pep}.`;
}

async function loadQueue() {
  const data = await api("/api/cases");
  queueEl.innerHTML = data.cases
    .map((item) => {
      const state = item.decision ? item.decision.latest.action : item.screened ? "screened" : "open";
      return `<button data-id="${item.id}" class="${item.id === currentId ? "active" : ""}">
        <strong>${item.id}</strong><br />
        ${item.alertEn}<br />
        <span class="muted">${item.institution} · ${state}</span>
      </button>`;
    })
    .join("");
  queueEl.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => openCase(button.dataset.id));
  });
}

function screeningTable(screening) {
  if (!screening) {
    return `<p class="muted">No screening run yet for this case.</p>`;
  }
  const rows = screening.sanctions
    .map(
      (row) => `<tr>
        <td>${row.partyId}</td>
        <td>${row.queryName}</td>
        <td>${row.topScore.toFixed(3)}</td>
        <td>${row.nearestName}</td>
        <td>${row.sourceList || "—"}</td>
        <td>${row.hitsAtLine}</td>
      </tr>`
    )
    .join("");
  const pepRows = screening.pep
    .map((row) => `<tr><td>${row.partyId}</td><td>${row.status}</td><td>${row.reason || row.nearestName || "—"}</td><td>${row.creditsUsed}</td></tr>`)
    .join("");
  return `
    <p class="muted">Source: ${screening.source || "live-watchman"}. Queried ${screening.queriedAt}. Lists OFAC/EU/UK/UN. Line 0.80. PEP mode: ${screening.pepMode}.</p>
    <table>
      <thead><tr><th>Party</th><th>Query</th><th>Score</th><th>Nearest row</th><th>List</th><th>Hits</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>
    <h3>PEP</h3>
    <table>
      <thead><tr><th>Party</th><th>Status</th><th>Result</th><th>Credits</th></tr></thead>
      <tbody>${pepRows}</tbody>
    </table>
  `;
}

async function openCase(id) {
  currentId = id;
  await loadQueue();
  const data = await api(`/api/cases/${id}`);
  const item = data.case;
  const decision = data.decision && data.decision.latest;
  detailEl.innerHTML = `
    <div class="meta">
      ${pill("SYNTHETIC")}
      ${pill(item.institution)}
      ${pill(item.expectedPath)}
      ${pill(item.draft.kind)}
    </div>
    <h2>${item.id} · ${item.alertEn}</h2>
    <p>${item.alertEs}</p>
    <div class="grid">
      <div class="block">
        <h3>Evidence pack / Paquete</h3>
        <p><strong>${item.subject.id}</strong> · ${item.subject.name}</p>
        <p>${item.subject.profile}</p>
        <p>${item.alertDetail}</p>
        <p><strong>Customer statement.</strong> ${item.customerStatement}</p>
        <p><strong>Gap.</strong> ${item.gap}</p>
        <p><strong>Cash report.</strong> ${item.cashReport}</p>
        <p class="muted">${item.clock}</p>
      </div>
      <div class="block">
        <h3>${item.draft.kind} draft / Borrador</h3>
        <p>${item.draft.summary}</p>
        <p>${item.draft.why}</p>
        <p>${item.draft.recommendation}</p>
        <p class="warn">Status: ${item.draft.status}. Submit path is absent.</p>
      </div>
    </div>
    <div class="block" style="margin-top:12px">
      <h3>Screening / Listas</h3>
      <div class="actions">
        <button class="primary" id="screen-btn">Run private screening</button>
      </div>
      <div id="screening">${screeningTable(data.screening)}</div>
    </div>
    <div class="block" style="margin-top:12px">
      <h3>Human decision / Decision humana</h3>
      <p class="muted">Close, escalate, and return cannot save without a reason. Customer questions ask for source of funds and never say a report is under review.</p>
      <label for="role">Role</label>
      <select id="role">
        <option value="analyst">Analyst</option>
        <option value="officer">Compliance officer</option>
      </select>
      <label for="action">Action</label>
      <select id="action">
        <option value="recommend-file">Recommend file</option>
        <option value="recommend-close">Recommend close</option>
        <option value="approve">Officer approve draft</option>
        <option value="return">Officer return draft</option>
      </select>
      <label for="rationale">Reason</label>
      <textarea id="rationale" rows="3" placeholder="Required rationale"></textarea>
      <div class="actions">
        <button class="primary" id="decide-btn">Save decision</button>
      </div>
      <p id="decision-state">${decision ? `${decision.role} ${decision.action}: ${decision.rationale}` : "No decision yet."}</p>
    </div>
    <div class="block" style="margin-top:12px">
      <h3>Audit log / Bitacora</h3>
      <table>
        <thead><tr><th>Time</th><th>Actor</th><th>Action</th><th>Detail</th></tr></thead>
        <tbody>
          ${
            data.audit
              .map((event) => `<tr><td>${event.timestamp}</td><td>${event.actor}</td><td>${event.action}</td><td>${event.detail}</td></tr>`)
              .join("") || `<tr><td colspan="4">No events yet.</td></tr>`
          }
        </tbody>
      </table>
    </div>
  `;

  document.getElementById("screen-btn").addEventListener("click", async () => {
    try {
      await api(`/api/cases/${id}/screen`, { method: "POST" });
      await openCase(id);
    } catch (error) {
      document.getElementById("screening").innerHTML = `<p class="warn">${error.message}</p>`;
    }
  });

  document.getElementById("decide-btn").addEventListener("click", async () => {
    try {
      const saved = await api(`/api/cases/${id}/decision`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          role: document.getElementById("role").value,
          action: document.getElementById("action").value,
          rationale: document.getElementById("rationale").value,
        }),
      });
      document.getElementById("decision-state").textContent = `${saved.latest.role} ${saved.latest.action}: ${saved.latest.rationale}`;
      await openCase(id);
    } catch (error) {
      document.getElementById("decision-state").textContent = error.message;
    }
  });
}

loadHealth().catch((error) => {
  healthEl.textContent = error.message;
});
loadQueue().catch((error) => {
  queueEl.textContent = error.message;
});
