// Load and render Food4Thought's three administrator reports (#157). Each report is read
// separately so one failure does not hide the others; permission and session errors from
// the API apply to the whole page. Nothing here changes data.

import "./session-navigation.js";
import { managementError, staffRequest, staffToken } from "./staff-session.js";
import { setStatus } from "./ui.js";

const STATUS_LABELS = {
  pending: "Pending", confirmed: "Confirmed", preparing: "Preparing", ready: "Ready",
  picked_up: "Picked Up", delivered: "Delivered", cancelled: "Cancelled",
};

const REPORTS = [
  {
    path: "/admin/reports/restaurant-revenue", table: "revenue-table", status: "revenue-status",
    empty: "No delivered orders yet, so there is no revenue to report.",
    cells: row => [row.restaurant_name, row.restaurant_id, `$${row.revenue}`],
  },
  {
    path: "/admin/reports/most-ordered-items", table: "items-table", status: "items-status",
    empty: "No orders yet.",
    cells: row => [row.item_name, row.restaurant_name, String(row.quantity)],
  },
  {
    path: "/admin/reports/order-counts-by-status", table: "counts-table", status: "counts-status",
    empty: "No orders yet.",
    cells: row => [STATUS_LABELS[row.status] ?? row.status, String(row.count)],
  },
];

const pageStatus = document.getElementById("reports-status");
let generation = 0;

function body(report) {
  return document.querySelector(`#${report.table} tbody`);
}

function renderRows(report, rows) {
  body(report).replaceChildren(...rows.map(row => {
    const tr = document.createElement("tr");
    report.cells(row).forEach((text, index) => {
      // The first column labels the row, which helps screen readers read each cell.
      const cell = document.createElement(index === 0 ? "th" : "td");
      if (index === 0) cell.scope = "row";
      cell.textContent = text;
      tr.append(cell);
    });
    return tr;
  }));
}

async function fetchReport(report) {
  try {
    // Quantities can exceed safe JavaScript integers; keep them as exact strings.
    return await staffRequest(report.path, { preserveQuantity: true });
  } catch {
    return { ok: false, status: 0, body: { detail: "Could not reach the server. Try Refresh reports." } };
  }
}

async function loadReports() {
  const current = ++generation;
  for (const report of REPORTS) {
    body(report).replaceChildren();
    setStatus(document.getElementById(report.status), "");
  }
  if (!staffToken()) {
    setStatus(pageStatus, "Sign in with an administrator account from Staff sign in to see reports.", "warning");
    return;
  }
  setStatus(pageStatus, "Loading reports…", "loading");
  const responses = await Promise.all(REPORTS.map(fetchReport));
  if (current !== generation) return;

  // A missing session or the wrong role applies to every report.
  const denied = responses.find(response => response.status === 401 || response.status === 403);
  if (denied) {
    setStatus(pageStatus, managementError(denied.status, denied.body), "error");
    return;
  }
  setStatus(pageStatus, "");
  REPORTS.forEach((report, index) => {
    const response = responses[index];
    const status = document.getElementById(report.status);
    if (!response.ok) {
      setStatus(status, managementError(response.status, response.body), "error");
      return;
    }
    renderRows(report, response.body);
    const empty = report.table === "counts-table"
      ? response.body.every(row => row.count === 0) : response.body.length === 0;
    if (empty) setStatus(status, report.empty, "empty");
  });
}

document.getElementById("refresh-reports").addEventListener("click", loadReports);
window.addEventListener("sessionchange", loadReports);
loadReports();
