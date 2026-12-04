// Drive Food4Thought's My Orders page: list the signed-in customer's saved orders as
// active or past, reopen any receipt from its saved snapshot, and let an active customer
// cancel a Pending or Confirmed order (#154, using the #151 API). The backend still decides
// ownership, eligibility and status; the page always refreshes from it after a change.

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
const detail = el("order-detail");
const detailMessage = el("detail-status-message");
let listRequest = 0;
let detailRequest = 0;
// Inactive customers keep read-only access, so they are offered no cancel controls.
let customerActive = false;
let profileRequest = Promise.resolve();

function loadProfile() {
  profileRequest = read("/customers/me").then(response => {
    customerActive = response.ok && response.body?.status === "active";
  });
  return profileRequest;
}

// A network failure or timeout becomes an error response the page can show.
async function read(path) {
  try {
    return await customerRequest(path);
  } catch {
    return { ok: false, status: 0, body: { detail: "Could not reach the server. Try Refresh orders." } };
  }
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
  return customerActive && CANCELLABLE.has(order.status);
}

// A two-step control: the first click asks for confirmation, the second sends the request.
function cancelControl(order, onCancel) {
  const wrapper = document.createElement("span");
  wrapper.className = "order-actions";
  const start = document.createElement("button");
  start.type = "button";
  start.className = "order-cancel";
  start.textContent = "Cancel order";
  const confirm = document.createElement("button");
  confirm.type = "button";
  confirm.className = "order-cancel-confirm";
  confirm.textContent = "Yes, cancel order";
  const keep = document.createElement("button");
  keep.type = "button";

  keep.textContent = "Keep order";
  confirm.hidden = keep.hidden = true;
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
  confirm.addEventListener("click", () => {
    confirm.disabled = keep.disabled = true;
    onCancel(order.id);
  });
  wrapper.append(start, confirm, keep);
  return wrapper;
}

async function cancelOrder(orderId, messageEl) {
  setStatus(messageEl, "Cancelling order…", "loading");
  let response;
  try {
    response = await customerRequest(`/customers/me/orders/${encodeURIComponent(orderId)}/status`, {
      method: "PATCH", payload: { status: "cancelled" },
    });
  } catch {
    response = { ok: false, status: 0, body: { detail: "Could not reach the server. Try again." } };
  }
  if (response.ok) {
    loadProfile();
    await Promise.all([loadOrders(), loadDetail()]);
    setStatus(messageEl, `Order ${orderId} was cancelled.`, "success");
    return;
  }
  const message = response.status === 409
    ? "This order can no longer be cancelled. It may have just moved on; showing its latest status."
    : customerError(response.status, response.body);
  // Show the backend's current view of the order, whatever went wrong.
  loadProfile();
  await Promise.all([loadOrders(), loadDetail()]);
  setStatus(messageEl, message, "error");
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
  if (canCancel(order)) row.append(" ", cancelControl(order, id => cancelOrder(id, ordersStatus)));
  return row;
}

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
    return;
  }
  setStatus(ordersStatus, "Loading your orders…", "loading");
  const [response] = await Promise.all([read("/customers/me/orders"), profileRequest]);
  if (request !== listRequest) return;
  if (!response.ok) {
    active.replaceChildren();
    past.replaceChildren();
    setStatus(ordersStatus, customerError(response.status, response.body), "error");
    return;
  }
  const orders = response.body;
  active.replaceChildren(...orders.filter(o => !PAST.has(o.status)).map(orderRow));
  past.replaceChildren(...orders.filter(o => PAST.has(o.status)).map(orderRow));
  setStatus(ordersStatus, orders.length ? "" : "You have no orders yet.", orders.length ? "" : "empty");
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
  if (canCancel(order)) {
    const control = cancelControl(order, id => cancelOrder(id, detailMessage));
    control.querySelector("button").id = "cancel-order";
    actions.append(control);
  }
}

async function loadDetail() {
  const request = ++detailRequest;
  const orderId = selectedOrderId();
  detail.hidden = orderId === null || !customerToken();
  if (detail.hidden) return;
  el("detail-body").hidden = true;
  setStatus(detailMessage, "Loading order…", "loading");
  const [response] = await Promise.all([
    read(`/customers/me/orders/${encodeURIComponent(orderId)}`), profileRequest]);
  if (request !== detailRequest) return;
  if (!response.ok) {
    setStatus(detailMessage, customerError(response.status, response.body), "error");
    return;
  }
  setStatus(detailMessage, "");
  renderDetail(response.body);
}

function refresh() {
  if (customerToken()) loadProfile();
  loadOrders();
  loadDetail();
}

el("refresh-orders").addEventListener("click", refresh);
window.addEventListener("hashchange", loadDetail);
window.addEventListener("sessionchange", refresh);
refresh();
