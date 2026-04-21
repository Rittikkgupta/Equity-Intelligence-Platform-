const API_BASE = window.location.origin;
const USER_ID = "default_user";

const dashboardElements = {
    total: document.getElementById("metric-total"),
    vested: document.getElementById("metric-vested"),
    unvested: document.getElementById("metric-unvested"),
    exercisable: document.getElementById("metric-exercisable"),
    exposureList: document.getElementById("exposure-list"),
    recommendationBox: document.getElementById("recommendation-box"),
    grantTable: document.getElementById("grant-table"),
    alertsList: document.getElementById("alerts-list"),
};

const chatHistory = document.getElementById("chat-history");
const queryInput = document.getElementById("query-input");
const sendBtn = document.getElementById("send-btn");
const refreshDashboardBtn = document.getElementById("refresh-dashboard");
const generateReportBtn = document.getElementById("generate-report");
const reportStatus = document.getElementById("report-status");

const dropZone = document.getElementById("drop-zone");
const fileInput = document.getElementById("file-input");
const uploadStatus = document.getElementById("upload-status");
const documentSummary = document.getElementById("document-summary");

const scenarioForm = document.getElementById("scenario-form");
const scenarioResult = document.getElementById("scenario-result");

function formatCurrency(value) {
    return new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: "USD",
        maximumFractionDigits: 0,
    }).format(value || 0);
}

function addMessage(text, role) {
    const message = document.createElement("div");
    message.className = `message ${role}`;
    message.textContent = text;
    chatHistory.appendChild(message);
    chatHistory.scrollTop = chatHistory.scrollHeight;
}

async function apiCall(endpoint, options = {}) {
    const response = await fetch(`${API_BASE}${endpoint}`, options);
    if (!response.ok) {
        const payload = await response.json().catch(() => ({}));
        throw new Error(payload.detail || "Request failed");
    }
    return response.json();
}

function renderExposure(exposure = {}) {
    const entries = Object.entries(exposure);
    dashboardElements.exposureList.innerHTML = "";

    if (!entries.length) {
        dashboardElements.exposureList.innerHTML = `<div class="list-item"><strong>No holdings yet</strong><span>Upload a statement or add grants to populate the dashboard.</span></div>`;
        return;
    }

    entries
        .sort((a, b) => b[1] - a[1])
        .forEach(([company, weight]) => {
            const item = document.createElement("div");
            item.className = "list-item";
            item.innerHTML = `<strong>${company}</strong><span>${weight.toFixed(1)}% of modeled holdings value</span>`;
            dashboardElements.exposureList.appendChild(item);
        });
}

function renderRecommendation(recommendation) {
    if (!recommendation) {
        dashboardElements.recommendationBox.textContent = "No recommendation available yet.";
        return;
    }

    const rationale = (recommendation.rationale || [])
        .map((reason) => `<li>${reason}</li>`)
        .join("");

    dashboardElements.recommendationBox.innerHTML = `
        <div class="badge">${recommendation.action.replaceAll("_", " ")}</div>
        <h3>${recommendation.summary}</h3>
        <p>Priority score: ${recommendation.priority_score}/100</p>
        <ul>${rationale}</ul>
    `;
}

function renderGrants(grants = []) {
    if (!grants.length) {
        dashboardElements.grantTable.innerHTML = `<div class="empty-state">No grants in this workspace yet.</div>`;
        return;
    }

    const rows = grants
        .map(
            (grant) => `
            <tr>
                <td>${grant.grant_id}</td>
                <td>${grant.company_name}</td>
                <td>${grant.grant_type}</td>
                <td>${grant.vested_shares.toLocaleString()}</td>
                <td>${grant.unvested_shares.toLocaleString()}</td>
                <td>${formatCurrency(grant.current_share_price)}</td>
                <td>${grant.next_vesting_date || "n/a"}</td>
            </tr>
        `
        )
        .join("");

    dashboardElements.grantTable.innerHTML = `
        <table>
            <thead>
                <tr>
                    <th>Grant ID</th>
                    <th>Company</th>
                    <th>Type</th>
                    <th>Vested</th>
                    <th>Unvested</th>
                    <th>Current Price</th>
                    <th>Next Vest</th>
                </tr>
            </thead>
            <tbody>${rows}</tbody>
        </table>
    `;
}

function renderAlerts(alerts = []) {
    dashboardElements.alertsList.innerHTML = "";
    if (!alerts.length) {
        dashboardElements.alertsList.innerHTML = `<div class="list-item"><strong>No alerts</strong><span>The workspace has no active alerts right now.</span></div>`;
        return;
    }

    alerts.forEach((alert) => {
        const item = document.createElement("div");
        item.className = `list-item severity-${alert.severity}`;
        item.innerHTML = `
            <strong>${alert.title}</strong>
            <span>${alert.message}</span>
            ${alert.due_date ? `<small>Due: ${alert.due_date}</small>` : ""}
        `;
        dashboardElements.alertsList.appendChild(item);
    });
}

let isDashboardLoading = false;

async function loadDashboard() {
    if (isDashboardLoading) return;
    isDashboardLoading = true;

    try {
        const [dashboard, recommendation] = await Promise.all([
            apiCall(`/equity/dashboard/${USER_ID}`),
            apiCall(`/equity/recommendation/${USER_ID}`),
        ]);

        dashboardElements.total.textContent = formatCurrency(dashboard.total_holdings_value);
        dashboardElements.vested.textContent = formatCurrency(dashboard.vested_value);
        dashboardElements.unvested.textContent = formatCurrency(dashboard.unvested_value);
        dashboardElements.exercisable.textContent = formatCurrency(dashboard.exercisable_value);

        renderExposure(dashboard.company_exposure);
        renderRecommendation(recommendation);
        renderGrants(dashboard.grants);
        renderAlerts(dashboard.alerts);
    } catch (error) {
        dashboardElements.recommendationBox.textContent = `Failed to load dashboard: ${error.message}`;
    } finally {
        isDashboardLoading = false;
    }
}

sendBtn.addEventListener("click", async () => {
    const query = queryInput.value.trim();
    if (!query) {
        return;
    }

    addMessage(query, "user");
    queryInput.value = "";
    addMessage("Working through your equity workspace...", "assistant pending");

    const pendingMessages = chatHistory.querySelectorAll(".pending");
    const loadingMessage = pendingMessages[pendingMessages.length - 1];

    try {
        const payload = await apiCall("/ask", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query, user_id: USER_ID }),
        });
        loadingMessage.classList.remove("pending");
        loadingMessage.textContent = payload.response;
    } catch (error) {
        loadingMessage.classList.remove("pending");
        loadingMessage.textContent = `Error: ${error.message}`;
    }
});

queryInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
        sendBtn.click();
    }
});

dropZone.addEventListener("click", () => fileInput.click());

fileInput.addEventListener("change", async (event) => {
    const file = event.target.files[0];
    if (!file) {
        return;
    }

    const formData = new FormData();
    formData.append("user_id", USER_ID);
    formData.append("file", file);
    uploadStatus.textContent = `Uploading ${file.name}...`;

    try {
        const payload = await apiCall("/documents/upload", {
            method: "POST",
            body: formData,
        });
        uploadStatus.textContent = `Imported ${payload.imported_grants} grant(s) and indexed ${payload.chunks_ingested} RAG chunks.`;
        documentSummary.innerHTML = `
            <h3>${payload.parsed_document.file_name}</h3>
            <p>${payload.parsed_document.summary}</p>
        `;
        await loadDashboard();
    } catch (error) {
        uploadStatus.textContent = `Upload failed: ${error.message}`;
    }
});

["dragenter", "dragover"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (event) => {
        event.preventDefault();
        dropZone.classList.add("active");
    });
});

["dragleave", "drop"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (event) => {
        event.preventDefault();
        dropZone.classList.remove("active");
    });
});

dropZone.addEventListener("drop", (event) => {
    const files = event.dataTransfer.files;
    if (!files.length) {
        return;
    }
    fileInput.files = files;
    fileInput.dispatchEvent(new Event("change"));
});

scenarioForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(scenarioForm);

    const payload = {
        user_id: USER_ID,
        scenario_name: formData.get("scenario_name"),
        sale_price: formData.get("sale_price") ? Number(formData.get("sale_price")) : null,
        shares_to_sell: formData.get("shares_to_sell") ? Number(formData.get("shares_to_sell")) : null,
    };

    scenarioResult.textContent = "Running scenario...";

    try {
        const result = await apiCall("/equity/scenarios/compare", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        scenarioResult.innerHTML = `
            <h3>${result.scenario_name}</h3>
            <p>${result.narrative}</p>
            <div class="scenario-metrics">
                <span>Gross: ${formatCurrency(result.estimated_gross_proceeds)}</span>
                <span>Tax: ${formatCurrency(result.estimated_tax)}</span>
                <span>Net: ${formatCurrency(result.estimated_net_proceeds)}</span>
                <span>Post-sale concentration: ${result.concentration_after_sale.toFixed(1)}%</span>
            </div>
        `;
    } catch (error) {
        scenarioResult.textContent = `Scenario failed: ${error.message}`;
    }
});

refreshDashboardBtn.addEventListener("click", loadDashboard);

generateReportBtn.addEventListener("click", async () => {
    reportStatus.textContent = "Generating report...";
    try {
        const payload = await apiCall("/equity/report", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ user_id: USER_ID, report_name: "equity_strategy_report" }),
        });
        reportStatus.innerHTML = `Report ready: <code>${payload.report_path}</code>`;
    } catch (error) {
        reportStatus.textContent = `Report failed: ${error.message}`;
    }
});

loadDashboard();
