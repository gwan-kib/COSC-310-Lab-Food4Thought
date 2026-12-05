// Drive Food4Thought's My Orders page: list the signed-in customer's saved orders as
// active or past, reopen any receipt from its saved snapshot, and let an active customer
// cancel a Pending or Confirmed order (#154, using the #151 API). The backend still decides
// ownership, eligibility and status; the page always reloads from it after a change.

import { customerToken, customerRequest, customerError } from "./customer-session.js";
import "./session-navigation.js";
import { orderStatusLabel, setStatus } from "./ui.js";

const PAST = new Set(["delivered", "cancelled"]);
// Customers may cancel only before preparation starts (M3 contract); the API enforces it.
const CANCELLABLE = new Set(["pending", "confirmed"]);
// Customer wording for the saved delivery stage; staff-only details are never shown.
const DELIVERY_LABELS = {
  pending: "Waiting for a driver", driver_assigned: "Driver assigned", en_route: "On the way",
  delivered: "Delivered",
};

const el = id => document.getElementById(id);
const ordersStatus = el("orders-status");
const cancelStatus = el("cancel-status");
const eligibilityStatus = el("cancel-check-status");
const detail = el("order-detail");
const detailMessage = el("detail-status-message");
let listRequest = 0;
let detailRequest = 0;

// "active", "inactive", or "unknown" when the profile could not be read. Only an active
// customer is offered cancel controls; inactive customers keep read-only access.
let profileState = "unknown";
let profileGeneration = 0;
let profileRequest = Promise.resolve();
// Orders with a cancellation in flight, so neither view nor a refresh can send another.
const pendingCancels = new Set();

// A network failure or timeout becomes an error response the page can show.
async function read(path) {
  try {
    return await customerRequest(path);
  } catch {
    return { ok: false, status: 0, body: { detail: "Could not reach the server. Try Refresh orders." } };
  }
}

function loadProfile() {
  const generation = ++profileGeneration;
  profileRequest = read("/customers/me").then(response => {
    if (generation !== profileGeneration) return;
    if (response.ok && (response.body?.status === "active" || response.body?.status === "inactive")) {
      profileState = response.body.status;
      setStatus(eligibilityStatus, "");
    } else {
      // Not knowing is different from inactive: say so, and keep the history readable.
      profileState = "unknown";
      setStatus(eligibilityStatus,
        "Couldn't check whether your orders can be cancelled. Use Refresh orders to try again.", "warning");
    }
  });
  return profileRequest;
}

export function orderHref(orderId) {
  return `orders.html#/orders/${encodeURIComponent(orderId)}`;
}

function selectedOrderId() {
  const match = window.location.hash.match(/^#\/orders\/(.+)$/);
  if (!match) return null;
  try {
    return decodeURIComponent(match[1]);
  } catch {
    return null;
  }
}

function canCancel(order) {
  return profileState === "active" && CANCELLABLE.has(order.status);
}

function disableCancelControls(orderId) {
  for (const control of document.querySelectorAll(".order-actions")) {
    if (control.dataset.orderId !== orderId) continue;
    for (const button of control.querySelectorAll("button")) button.disabled = true;
  }
}

// A two-step control: the first click asks for confirmation, the second sends the request.
// The same order can show a control in the list and in the receipt; both share one guard.
function cancelControl(order, { id } = {}) {
  const wrapper = document.createElement("span");
  wrapper.className = "order-actions";
  wrapper.dataset.orderId = order.id;
  const start = document.createElement("button");
  start.type = "button";
  start.className = "order-cancel";
  start.textContent = "Cancel order";
  if (id) start.id = id;
  const confirm = document.createElement("button");
  confirm.type = "button";
  confirm.className = "order-cancel-confirm";
  confirm.textContent = "Yes, cancel order";
  const keep = document.createElement("button");
  keep.type = "button";
  keep.textContent = "Keep order";
  confirm.hidden = keep.hidden = true;
  if (pendingCancels.has(order.id)) start.disabled = true;
  start.addEventListener("click", () => {
    start.hidden = true;
    confirm.hidden = keep.hidden = false;
    confirm.focus();
  });
  keep.addEventListener("click", () => {
    start.hidden = false;
    confirm.hidden = keep.hidden = true;
    start.focus();
  });
  confirm.addEventListener("click", () => void cancelOrder(order.id));
  wrapper.append(start, confirm, keep);
  return wrapper;
}

async function cancelOrder(orderId) {
  if (pendingCancels.has(orderId)) return;
  pendingCancels.add(orderId);
  disableCancelControls(orderId);
  setStatus(cancelStatus, `Cancelling order ${orderId}…`, "loading");
  let response;
  try {
    response = await customerRequest(`/customers/me/orders/${encodeURIComponent(orderId)}/status`, {
      method: "PATCH", payload: { status: "cancelled" },
    });
  } catch {
    response = { ok: false, status: 0, body: { detail: "Could not reach the server. The order may not have been cancelled; use Refresh orders to check." } };
  } finally {
    pendingCancels.delete(orderId);
  }

  // Always reload from the backend. Any reload error stays in its own status line; this
  // message only reports the cancellation, and never claims a reload that failed.
  loadProfile();
  const [listLoaded, detailLoaded] = await Promise.all([loadOrders(), loadDetail()]);
  const reloaded = listLoaded && detailLoaded;
  if (response.ok) {
    setStatus(cancelStatus, reloaded
      ? `Order ${orderId} was cancelled.`
      : `Order ${orderId} was cancelled, but the latest details could not be loaded. Use Refresh orders.`,
    "success");
  } else if (response.status === 409) {
    setStatus(cancelStatus, reloaded
      ? "This order can no longer be cancelled. Showing its latest status."
      : "This order can no longer be cancelled. Use Refresh orders to see its latest status.",
    "error");
  } else {
    setStatus(cancelStatus, customerError(response.status, response.body), "error");
  }
}

function orderRow(order) {
  const row = document.createElement("li");
  const anchor = document.createElement("a");
  anchor.href = orderHref(order.id);
  anchor.textContent = order.restaurant_name;
  const status = document.createElement("span");
  status.className = "badge badge-available order-status";
  status.textContent = orderStatusLabel(order.status);
  const summary = document.createElement("span");
  // Quantities arrive as exact strings (see api-client.js), so add them as BigInt.
  const count = order.items.reduce((total, item) => total + BigInt(item.quantity), 0n);
  summary.textContent = ` ${count} item${count === 1n ? "" : "s"} · $${order.total} · ${order.id}`;
  row.append(anchor, " ", status, summary);
  if (canCancel(order)) row.append(" ", cancelControl(order));
  return row;
}

// Resolves true when the list is showing fresh data from the backend.
async function loadOrders() {
  const request = ++listRequest;
  const active = el("active-orders");
  const past = el("past-orders");
  if (!customerToken()) {
    active.replaceChildren();
    past.replaceChildren();
    ordersStatus.textContent = "Sign in from ";
    const account = document.createElement("a");
    account.href = "account.html";
    account.textContent = "My account";
    ordersStatus.append(account, " to see your orders.");
    ordersStatus.className = "status empty";
    return false;
  }
  setStatus(ordersStatus, "Loading your orders…", "loading");
  const [response] = await Promise.all([read("/customers/me/orders"), profileRequest]);
  if (request !== listRequest) return false;
  if (!response.ok) {
    active.replaceChildren();
    past.replaceChildren();
    setStatus(ordersStatus, customerError(response.status, response.body), "error");
    return false;
  }
  const orders = response.body;
  active.replaceChildren(...orders.filter(o => !PAST.has(o.status)).map(orderRow));
  past.replaceChildren(...orders.filter(o => PAST.has(o.status)).map(orderRow));
  setStatus(ordersStatus, orders.length ? "" : "You have no orders yet.", orders.length ? "" : "empty");
  return true;
}

function renderDetail(order) {
  el("detail-body").hidden = false;
  el("detail-status").textContent = orderStatusLabel(order.status);
  const delivery = el("detail-delivery");
  const stage = DELIVERY_LABELS[order.delivery_status];
  delivery.hidden = !stage;
  delivery.textContent = stage ? `Delivery: ${stage}` : "";
  // Only the saved driver display name is customer-facing (M3 contract).
  const driver = el("detail-driver");
  driver.hidden = !order.driver_name;
  driver.textContent = order.driver_name ? `Driver: ${order.driver_name}` : "";
  el("detail-order-id").textContent = order.id;
  el("detail-restaurant").textContent = order.restaurant_name;
  el("detail-address").textContent = order.delivery_address;
  el("detail-items").replaceChildren(...order.items.map(item => {
    const row = document.createElement("li");
    row.textContent = `${item.name} × ${item.quantity} — $${item.line_total}`;
    return row;
  }));
  el("detail-total").textContent = `$${order.total}`;
  const actions = el("detail-actions");
  actions.replaceChildren();
  actions.hidden = !canCancel(order);
  if (canCancel(order)) actions.append(cancelControl(order, { id: "cancel-order" }));
}

// Resolves true when no receipt is selected or the receipt shows fresh data.
async function loadDetail() {
  const request = ++detailRequest;
  const orderId = selectedOrderId();
  detail.hidden = orderId === null || !customerToken();
  if (detail.hidden) return true;
  el("detail-body").hidden = true;
  setStatus(detailMessage, "Loading order…", "loading");
  const [response] = await Promise.all([
    read(`/customers/me/orders/${encodeURIComponent(orderId)}`), profileRequest]);
  if (request !== detailRequest) return false;
  if (!response.ok) {
    setStatus(detailMessage, customerError(response.status, response.body), "error");
    return false;
  }
  setStatus(detailMessage, "");
  renderDetail(response.body);
  return true;
}

function refresh() {
  setStatus(cancelStatus, "");
  if (customerToken()) {
    loadProfile();
  } else {
    ++profileGeneration;
    profileState = "unknown";
    profileRequest = Promise.resolve();
    setStatus(eligibilityStatus, "");
  }
  loadOrders();
  loadDetail();
}

el("refresh-orders").addEventListener("click", refresh);
window.addEventListener("hashchange", loadDetail);
window.addEventListener("sessionchange", refresh);
refresh();
