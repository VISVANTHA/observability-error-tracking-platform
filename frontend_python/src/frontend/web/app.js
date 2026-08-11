(function () {
  const cfg = window.OBSERVABILITY_CONFIG || {};
  const API = (cfg.apiBase !== undefined && cfg.apiBase !== null) ? cfg.apiBase : "http://127.0.0.1:8080";
  document.getElementById("api-url").textContent = cfg.backendDirect || API || "http://127.0.0.1:8080";
  // Populate header immediately from config so versions are visible before API responds.
  document.getElementById("branch-name").textContent = cfg.branch || "—";
  document.getElementById("fe-version").textContent = cfg.frontendPython || "—";
  document.getElementById("be-version").textContent = cfg.backendPython || "—";
  document.getElementById("app-status").textContent = "starting";
  document.getElementById("backend-status").textContent = "connecting";

  const state = {
    errors: [],
    logs: [],
    metrics: [],
    metricSummary: [],
    traces: [],
    events: [],
    alerts: [],
    incidents: [],
    projects: [],
    overview: {},
  };

  async function api(path) {
    const base = API || "";
    const res = await fetch(base + path, { headers: { Accept: "application/json" } });
    if (!res.ok) throw new Error(path + " -> " + res.status);
    return res.json();
  }

  function badge(text) {
    return '<span class="badge ' + String(text) + '">' + text + "</span>";
  }

  function setActiveTab(name) {
    document.querySelectorAll(".tab").forEach((t) => t.classList.toggle("active", t.dataset.tab === name));
    document.querySelectorAll(".panel").forEach((p) => p.classList.toggle("active", p.id === "panel-" + name));
  }

  document.getElementById("tabs").addEventListener("click", (e) => {
    const btn = e.target.closest(".tab");
    if (btn) setActiveTab(btn.dataset.tab);
  });

  function renderHeader(root, health) {
    document.getElementById("app-status").textContent = root.status || "running";
    document.getElementById("backend-status").textContent = health.status || "unknown";
    document.getElementById("backend-status").className = health.status === "healthy" ? "ok" : "";
    document.getElementById("branch-name").textContent = root.branch || cfg.branch || "—";
    document.getElementById("fe-version").textContent = cfg.frontendPython || root.frontend_python || "—";
    document.getElementById("be-version").textContent =
      root.backend_python_full || root.backend_python || cfg.backendPython || "—";
  }

  function card(label, value, cls) {
    return '<div class="card ' + (cls || "") + '"><div class="label">' + label + '</div><div class="value">' + value + "</div></div>";
  }

  function renderOverview() {
    const o = state.overview || {};
    document.getElementById("overview-cards").innerHTML = [
      card("Total Errors", o.total_errors || 0, o.total_errors ? "critical" : "ok"),
      card("Open Errors", o.open_errors || 0),
      card("Critical Errors", o.critical_errors || 0, o.critical_errors ? "critical" : ""),
      card("Total Logs", o.total_logs || 0),
      card("Error Logs", o.error_logs || 0),
      card("Active Alerts", o.active_alerts || 0),
      card("Open Incidents", o.open_incidents || 0),
      card("Projects", o.projects || 0),
    ].join("");
    document.getElementById("overview-rates").innerHTML = [
      card("Events/min", o.events_per_min || 0),
      card("Errors/min", o.errors_per_min || 0),
      card("Request count", o.request_count || 0),
      card("Avg response (ms)", Number(o.average_response_time || 0).toFixed(2)),
    ].join("");
  }

  function fillTable(tableId, headers, rows, onClick) {
    const table = document.getElementById(tableId);
    table.querySelector("thead").innerHTML = "<tr>" + headers.map((h) => "<th>" + h + "</th>").join("") + "</tr>";
    const tbody = table.querySelector("tbody");
    tbody.innerHTML = rows
      .map((r, idx) => "<tr data-idx='" + idx + "'>" + r.map((c) => "<td>" + c + "</td>").join("") + "</tr>")
      .join("");
    Array.from(tbody.querySelectorAll("tr")).forEach((tr) => {
      tr.addEventListener("click", () => {
        tbody.querySelectorAll("tr").forEach((x) => x.classList.remove("selected"));
        tr.classList.add("selected");
        onClick(Number(tr.dataset.idx));
      });
    });
  }

  function renderErrors(list) {
    fillTable(
      "errors-table",
      ["Error ID", "Type", "Message", "Project", "Env", "Severity", "Occurrences", "First Seen", "Last Seen", "Status"],
      list.map((e) => [
        e.id,
        e.error_type,
        (e.message || "").slice(0, 60),
        e.project,
        e.environment,
        badge(e.severity),
        e.occurrences || 1,
        e.first_seen || "",
        e.last_seen || "",
        e.status,
      ]),
      (idx) => {
        const e = list[idx];
        document.getElementById("error-detail").textContent = [
          "Error ID: " + e.id,
          "Fingerprint: " + e.fingerprint,
          "Type: " + e.error_type,
          "Message: " + e.message,
          "Project: " + e.project,
          "Environment: " + e.environment,
          "Severity: " + e.severity,
          "Occurrences: " + (e.occurrences || 1),
          "First Seen: " + (e.first_seen || ""),
          "Last Seen: " + (e.last_seen || ""),
          "Status: " + e.status,
          "Request: " + JSON.stringify(e.request || {}, null, 2),
          "Related Events: " + JSON.stringify(e.related_events || []),
          "Related Traces: " + JSON.stringify(e.related_traces || []),
          "",
          "Stack Trace:",
          e.stack_trace || "(none)",
        ].join("\n");
      }
    );
  }

  function renderLogs(list) {
    fillTable(
      "logs-table",
      ["Timestamp", "Level", "Service", "Message", "Project", "Trace ID", "Request ID"],
      list.map((l) => [
        l.timestamp || "",
        badge(l.level),
        l.service,
        (l.message || "").slice(0, 80),
        l.project,
        l.trace_id || "",
        l.request_id || "",
      ]),
      () => {}
    );
  }

  function renderMetrics() {
    const max = Math.max.apply(
      null,
      state.metricSummary.map((m) => m.maximum || 0).concat([1])
    );
    document.getElementById("metric-summary").innerHTML = state.metricSummary
      .map(
        (m) =>
          '<div class="card"><div class="label">' +
          m.name +
          '</div><div class="value">' +
          Number(m.current).toFixed(2) +
          '</div><div class="bar"><span style="width:' +
          Math.round((m.current / max) * 100) +
          '%"></span></div></div>'
      )
      .join("");
    fillTable(
      "metrics-table",
      ["Metric Name", "Current", "Average", "Min", "Max", "Timestamp", "Service"],
      state.metrics.map((m) => [
        m.name,
        m.value,
        "",
        "",
        "",
        m.timestamp || "",
        m.service || "",
      ]),
      () => {}
    );
    // enrich averages from summary when available
    const byName = {};
    state.metricSummary.forEach((s) => (byName[s.name] = s));
    const rows = state.metrics.map((m) => {
      const s = byName[m.name] || {};
      return [
        m.name,
        m.value,
        s.average != null ? Number(s.average).toFixed(2) : "",
        s.minimum != null ? s.minimum : "",
        s.maximum != null ? s.maximum : "",
        m.timestamp || "",
        m.service || "",
      ];
    });
    fillTable(
      "metrics-table",
      ["Metric Name", "Current Value", "Average", "Minimum", "Maximum", "Timestamp", "Service"],
      rows,
      () => {}
    );
  }

  function renderTraces() {
    fillTable(
      "traces-table",
      ["Trace ID", "Request", "Service", "Duration", "Status", "Start", "End"],
      state.traces.map((t) => [
        t.trace_id,
        t.request,
        t.service,
        t.duration,
        badge(t.status),
        t.start_time || "",
        t.end_time || "",
      ]),
      (idx) => {
        const t = state.traces[idx];
        document.getElementById("trace-detail").textContent = JSON.stringify(
          { trace_id: t.trace_id, spans: t.spans || [], status: t.status, duration: t.duration },
          null,
          2
        );
      }
    );
  }

  function renderEvents() {
    fillTable(
      "events-table",
      ["Event ID", "Type", "Timestamp", "Project", "Service", "Severity", "Source"],
      state.events.map((e) => [
        e.id,
        e.event_type,
        e.timestamp || "",
        e.project,
        e.service,
        badge(e.severity),
        e.source,
      ]),
      (idx) => {
        document.getElementById("event-detail").textContent = JSON.stringify(state.events[idx], null, 2);
      }
    );
  }

  function renderAlerts() {
    fillTable(
      "alerts-table",
      ["Alert ID", "Rule", "Severity", "Status", "Triggered At", "Project", "Condition"],
      state.alerts.map((a) => [
        a.id,
        a.rule,
        badge(a.severity),
        badge(a.status),
        a.triggered_at || "",
        a.project,
        a.condition,
      ]),
      () => {}
    );
  }

  function renderIncidents() {
    fillTable(
      "incidents-table",
      ["Incident ID", "Title", "Severity", "Status", "Project", "Created", "Updated", "Owner"],
      state.incidents.map((i) => [
        i.id,
        i.title,
        badge(i.severity),
        badge(i.status),
        i.project,
        i.created || "",
        i.updated || "",
        i.owner || "",
      ]),
      (idx) => {
        const i = state.incidents[idx];
        document.getElementById("incident-detail").textContent = [
          "Timeline:",
          JSON.stringify(i.timeline || [], null, 2),
          "",
          "Remediation:",
          JSON.stringify(i.remediation || [], null, 2),
        ].join("\n");
      }
    );
  }

  function renderProjects() {
    fillTable(
      "projects-table",
      ["Project Name", "Project ID", "Environment", "Status", "Errors", "Alerts", "Incidents"],
      state.projects.map((p) => [
        p.name,
        p.id,
        p.environment,
        p.status,
        p.errors || 0,
        p.alerts || 0,
        p.incidents || 0,
      ]),
      () => {}
    );
  }

  function applyErrorFilters() {
    const project = document.getElementById("filter-error-project").value.trim().toLowerCase();
    const env = document.getElementById("filter-error-env").value.trim().toLowerCase();
    const severity = document.getElementById("filter-error-severity").value;
    const status = document.getElementById("filter-error-status").value;
    const filtered = state.errors.filter((e) => {
      if (project && String(e.project || "").toLowerCase().indexOf(project) === -1) return false;
      if (env && String(e.environment || "").toLowerCase().indexOf(env) === -1) return false;
      if (severity && String(e.severity) !== severity) return false;
      if (status && String(e.status) !== status) return false;
      return true;
    });
    renderErrors(filtered);
  }

  function applyLogFilters() {
    const q = document.getElementById("filter-log-q").value.trim().toLowerCase();
    const level = document.getElementById("filter-log-level").value;
    const filtered = state.logs.filter((l) => {
      if (level && String(l.level) !== level) return false;
      if (q && String(l.message || "").toLowerCase().indexOf(q) === -1) return false;
      return true;
    });
    renderLogs(filtered);
  }

  document.getElementById("apply-error-filters").addEventListener("click", applyErrorFilters);
  document.getElementById("apply-log-filters").addEventListener("click", applyLogFilters);

  async function refresh() {
    try {
      const [root, health, overview, errors, logs, metrics, traces, events, alerts, incidents, projects] =
        await Promise.all([
          api("/"),
          api("/health"),
          api("/overview"),
          api("/errors"),
          api("/logs"),
          api("/metrics"),
          api("/traces"),
          api("/events"),
          api("/alerts"),
          api("/incidents"),
          api("/projects"),
        ]);
      renderHeader(root, health);
      state.overview = overview.overview || {};
      state.errors = errors.errors || [];
      state.logs = logs.logs || [];
      state.metrics = metrics.metrics || [];
      state.metricSummary = metrics.summary || [];
      state.traces = traces.traces || [];
      state.events = events.events || [];
      state.alerts = alerts.alerts || [];
      state.incidents = incidents.incidents || [];
      state.projects = projects.projects || [];
      renderOverview();
      renderErrors(state.errors);
      renderLogs(state.logs);
      renderMetrics();
      renderTraces();
      renderEvents();
      renderAlerts();
      renderIncidents();
      renderProjects();
      document.getElementById("last-refresh").textContent = new Date().toLocaleTimeString();
      document.getElementById("backend-status").textContent = health.status || "connected";
    } catch (err) {
      document.getElementById("backend-status").textContent = "disconnected";
      document.getElementById("app-status").textContent = "degraded";
      console.error(err);
    }
  }

  refresh();
  setInterval(refresh, 5000);
})();
