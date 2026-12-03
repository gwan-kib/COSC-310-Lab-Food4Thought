// Load and render Food4Thought's three administrator reports (#157). Each report is
// requested at the same time and drawn as soon as its own response arrives, so a slow, failed
// or unreadable report never hides the others; permission and session errors from the API
// apply to the whole page. Nothing here changes data.

import "./session-navigation.js";
import { managementError, staffRequest, staffToken } from "./staff-session.js";
import { setStatus } from "./ui.js";

const STATUS_LABELS = {
  pending: "Pending", confirmed: "Confirmed", preparing: "Preparing", ready: "Ready",
  picked_up: "Picked Up", delivered: "Delivered", cancelled: "Cancelled",
};
const UNREADABLE = "This report returned data the page could not read. Try Refresh reports.";

const isText = value => typeof value === "string" && value.length > 0;
const isMoney = value => typeof value === "string" && /^\d+\.\d{2}$/.test(value);
// Quantities arrive as exact digit strings (see preserveQuantity below).
const isQuantity = value => typeof value === "string" && /^\d+$/.test(value);
const isCount = value => Number.isSafeInteger(value) && value >= 0;

// A name with its stable ID underneath, so rows whose saved names match stay distinguishable.
function labelled(name, id) {
  const fragment = document.createDocumentFragment();
  const note = document.createElement("span");
  note.className = "report-id";
  note.textContent = id;
  fragment.append(name, note);
  return fragment;
}

const REPORTS = [
  {
    path: "/admin/reports/restaurant-revenue", table: "revenue-table", status: "revenue-status",
    empty: "No delivered orders yet, so there is no revenue to report.",
    valid: row => isText(row.restaurant_id) && isText(row.restaurant_name) && isMoney(row.revenue),
    cells: row => [row.restaurant_name, row.restaurant_id, `$${row.revenue}`],
    isEmpty: rows => rows.length === 0,
  },
  {
    path: "/admin/reports/most-ordered-items", table: "items-table", status: "items-status",
    empty: "No orders yet.",
    valid: row => isText(row.restaurant_id) && isText(row.restaurant_name)
      && isText(row.item_id) && isText(row.item_name) && isQuantity(row.quantity),
    cells: row => [labelled(row.item_name, row.item_id),
      labelled(row.restaurant_name, row.restaurant_id), row.quantity],
    isEmpty: rows => rows.length === 0,
  },
  {
    path: "/admin/reports/order-counts-by-status", table: "counts-table", status: "counts-status",
    empty: "No orders yet.",
    valid: row => Object.hasOwn(STATUS_LABELS, row.status) && isCount(row.count),
    cells: row => [STATUS_LABELS[row.status], String(row.count)],
    isEmpty: rows => rows.every(row => row.count === 0),
  },
];

const pageStatus = document.getElementById("reports-status");
let generation = 0;
let denied = false;

function body(report) {
  return document.querySelector(`#${report.table} tbody`);
}

function clearReport(report) {
  body(report).replaceChildren();
  setStatus(document.getElementById(report.status), "");
}

function renderRows(report, rows) {
  body(report).replaceChildren(...rows.map(row => {
    const tr = document.createElement("tr");
    report.cells(row).forEach((content, index) => {
      // The first column labels the row, which helps screen readers read each cell.
      const cell = document.createElement(index === 0 ? "th" : "td");
      if (index === 0) cell.scope = "row";
      cell.append(content);
      tr.append(cell);
    });
    return tr;
  }));
}

// A successful response is only drawn when it is an array of well-formed rows; anything
// else (empty or invalid JSON, an object, a malformed row) is an error for that report alone.
function readableRows(report, response) {
  if (!Array.isArray(response.body)) return null;
  const rows = response.body;
  return rows.every(row => row !== null && typeof row === "object" && report.valid(row)) ? rows : null;
}

function showReport(report, response) {
  const status = document.getElementById(report.status);
  if (!response.ok) {
    setStatus(status, managementError(response.status, response.body), "error");
    return;
  }
  const rows = readableRows(report, response);
  if (rows === null) {
    setStatus(status, UNREADABLE, "error");
    return;
  }
  renderRows(report, rows);
  setStatus(status, report.isEmpty(rows) ? report.empty : "", report.isEmpty(rows) ? "empty" : "");
}

async function fetchReport(report) {
  try {
    // Quantities can exceed safe JavaScript integers; keep them as exact strings.
    return await staffRequest(report.path, { preserveQuantity: true });
  } catch {
    return { ok: false, status: 0, body: { detail: "Could not reach the server. Try Refresh reports." } };
  }
}

async function loadReport(report, current) {
  setStatus(document.getElementById(report.status), "Loading…", "loading");
  const response = await fetchReport(report);
  // Ignore answers from an earlier load, or after the page has already been refused.
  if (current !== generation || denied) return;

  // A missing session or the wrong role applies to every report, so it replaces them all.
  if (response.status === 401 || response.status === 403) {
    denied = true;
    REPORTS.forEach(clearReport);
    setStatus(pageStatus, managementError(response.status, response.body), "error");
    return;
  }
  showReport(report, response);
}

async function loadReports() {
  const current = ++generation;
  denied = false;
  REPORTS.forEach(clearReport);
  if (!staffToken()) {
    setStatus(pageStatus, "Sign in with an administrator account from Staff sign in to see reports.", "warning");
    return;
  }
  setStatus(pageStatus, "Loading reports…", "loading");
  await Promise.all(REPORTS.map(report => loadReport(report, current)));
  if (current === generation && !denied) setStatus(pageStatus, "");
}

document.getElementById("refresh-reports").addEventListener("click", loadReports);
window.addEventListener("sessionchange", loadReports);
loadReports();
