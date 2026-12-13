let pollingTimer = null;
let pollingActive = true;
const POLL_INTERVAL_MS = 10000;

async function postJson(url, data = {}) {
  const response = await fetch(url, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(data)
  });
  const result = await response.json();
  if (!response.ok && !result.message) throw new Error(result.error || "Request failed");
  return result;
}

async function setMockStatus(status) {
  try {
    const result = await postJson("/mock/control", {status});
    document.getElementById("actionMessage").textContent = result.message;
    await checkNow();
  } catch (error) {
    document.getElementById("actionMessage").textContent = error.message;
  }
}

async function checkNow() {
  try {
    const result = await postJson("/api/check");
    document.getElementById("actionMessage").textContent =
      `${result.message} (Attempts: ${result.attempts}; HTTP: ${result.response_code})`;
    await refreshDashboard();
  } catch (error) {
    document.getElementById("actionMessage").textContent = error.message;
  }
}

function startPolling() {
  if (pollingTimer) clearInterval(pollingTimer);
  pollingTimer = setInterval(checkNow, POLL_INTERVAL_MS);
  pollingActive = true;
  document.getElementById("pollButton").textContent = "Pause polling";
}
function togglePolling() {
  if (pollingActive) {
    clearInterval(pollingTimer);
    pollingTimer = null;
    pollingActive = false;
    document.getElementById("pollButton").textContent = "Resume polling";
  } else {
    startPolling();
  }
}

async function sendInvalidEvent() {
  const result = await postJson("/api/test-event", {endpoint: "missing-fields"});
  document.getElementById("validationMessage").textContent = result.message;
  await refreshDashboard();
}

async function decideAlert(alertId, decision) {
  try {
    const result = await postJson(`/api/alerts/${alertId}/${decision}`);
    document.getElementById("actionMessage").textContent =
      decision === "approve" ? "Approved. Mock notification printed locally; nothing was sent." : "Alert rejected.";
    await refreshDashboard();
  } catch (error) {
    document.getElementById("actionMessage").textContent = error.message;
  }
}

function makeText(tag, text, className) {
  const element = document.createElement(tag);
  element.textContent = text ?? "";
  if (className) element.className = className;
  return element;
}

async function refreshDashboard() {
  const response = await fetch("/api/status");
  const data = await response.json();

  const status = document.getElementById("statusValue");
  status.textContent = data.website_status;
  status.className = "status-value " + data.website_status.toLowerCase();
  document.getElementById("lastCheck").textContent =
    data.last_check ? `Last check: ${data.last_check}` : "No check performed yet";
  document.getElementById("incidentValue").textContent =
    data.incident_active ? "Active failure incident" : "No active incident";

  const alerts = document.getElementById("alertsList");
  alerts.replaceChildren();
  if (!data.alerts.length) {
    alerts.textContent = "No alerts yet. Simulate a failure to create one.";
    alerts.className = "empty";
  } else {
    alerts.className = "";
    data.alerts.forEach(alert => {
      const card = makeText("div", "", "alert-card");
      card.append(makeText("span", alert.status, "alert-status"));
      card.append(makeText("p", alert.message));
      if (alert.status === "PENDING_APPROVAL") {
        const actions = makeText("div", "", "alert-actions");
        const approve = makeText("button", "Approve (simulate)");
        approve.className = "success";
        approve.onclick = () => decideAlert(alert.id, "approve");
        const reject = makeText("button", "Reject");
        reject.className = "danger";
        reject.onclick = () => decideAlert(alert.id, "reject");
        actions.append(approve, reject);
        card.append(actions);
      }
      alerts.append(card);
    });
  }

  const body = document.getElementById("logsBody");
  body.replaceChildren();
  if (!data.logs.length) {
    body.append(makeText("tr", ""));
    const row = body.firstChild;
    const cell = makeText("td", "No logs yet.");
    cell.colSpan = 4;
    row.append(cell);
  } else {
    data.logs.forEach(log => {
      const row = document.createElement("tr");
      [log.timestamp_utc, log.event, log.status, log.details].forEach(value => {
        row.append(makeText("td", value));
      });
      body.append(row);
    });
  }
}

window.addEventListener("load", async () => {
  await refreshDashboard();
  await checkNow();
  startPolling();
});
