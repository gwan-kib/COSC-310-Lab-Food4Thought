// Drive Food4Thought's My Orders page: list the signed-in customer's saved orders as
// active or past and reopen any receipt from its saved snapshot (#154). The page only
// reads the customer order API, so the backend still decides ownership and status.

import { customerToken, customerRequest, customerError } from "./customer-session.js";
import "./session-navigation.js";
import { setStatus } from "./ui.js";

// Customer-facing labels from the M3 contract; legacy `placed` reads as Pending.
const STATUS_LABELS = {
  placed: "Pending", pending: "Pending", confirmed: "Confirmed", preparing: "Preparing",
  ready: "Ready", picked_up: "Out for delivery", delivered: "Delivered", cancelled: "Cancelled",
};
const PAST = new Set(["delivered", "cancelled"]);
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

// A network failure or timeout becomes an error response the page can show.
async function read(path) {
  try {
    return await customerRequest(path);
  } catch {
    return { ok: false, status: 0, body: { detail: "Could not reach the server. Try Refresh orders." } };
  }
}

function statusLabel(status) {
  return STATUS_LABELS[status] ?? "Unknown status";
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

function orderRow(order) {
  const row = document.createElement("li");
  const anchor = document.createElement("a");
  anchor.href = orderHref(order.id);
  anchor.textContent = order.restaurant_name;
  const status = document.createElement("span");
  status.className = "badge badge-available order-status";
  status.textContent = statusLabel(order.status);
  const summary = document.createElement("span");
  // Quantities arrive as exact strings (see api-client.js), so add them as BigInt.
  const count = order.items.reduce((total, item) => total + BigInt(item.quantity), 0n);
  summary.textContent = ` ${count} item${count === 1n ? "" : "s"} · $${order.total} · ${order.id}`;
  row.append(anchor, " ", status, summary);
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
  const response = await read("/customers/me/orders");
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
  el("detail-status").textContent = statusLabel(order.status);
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
}

async function loadDetail() {
  const request = ++detailRequest;
  const orderId = selectedOrderId();
  detail.hidden = orderId === null || !customerToken();
  if (detail.hidden) return;
  el("detail-body").hidden = true;
  setStatus(detailMessage, "Loading order…", "loading");
  const response = await read(`/customers/me/orders/${encodeURIComponent(orderId)}`);
  if (request !== detailRequest) return;
  if (!response.ok) {
    setStatus(detailMessage, customerError(response.status, response.body), "error");
    return;
  }
  setStatus(detailMessage, "");
  renderDetail(response.body);
}

function refresh() {
  loadOrders();
  loadDetail();
}

el("refresh-orders").addEventListener("click", refresh);
window.addEventListener("hashchange", loadDetail);
window.addEventListener("sessionchange", refresh);
refresh();
