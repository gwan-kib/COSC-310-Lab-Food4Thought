// Staff fulfillment UI for the existing M3 API. Render only authoritative order reads.
// Serialize mutations and refreshes; on any uncertain outcome, read before another action.
import "./session-navigation.js";
import { staffToken, staffRestriction, staffRequest, managementError } from "./staff-session.js";
import { setStatus } from "./ui.js";

const restaurantId = new URLSearchParams(location.search).get("id");
const root = "/restaurants/" + encodeURIComponent(restaurantId);
const queue = document.getElementById("staff-order-queue");
const active = document.getElementById("staff-active-orders");
const past = document.getElementById("staff-past-orders");
const access = document.getElementById("staff-orders-access");
const feedback = document.getElementById("staff-orders-feedback");
const loading = document.getElementById("staff-orders-load");
const refresh = document.getElementById("refresh-staff-orders");
const back = document.getElementById("back-to-editor");
const labels = {
  pending: "Pending", confirmed: "Confirmed", preparing: "Preparing", ready: "Ready",
  picked_up: "Picked Up", delivered: "Delivered", cancelled: "Cancelled",
};
const deliveryLabels = {pending: "Pending", driver_assigned: "Driver assigned", en_route: "En route", delivered: "Delivered"};
let busy = false;
let denied = false;
let generation = 0;
let orders = [];
let drivers = [];
let rosterError = "";

const isText = value => typeof value === "string" && value.length > 0;
const isMoney = value => typeof value === "string" && /^\d+\.\d{2}$/.test(value);
const terminal = order => ["delivered", "cancelled"].includes(order.status);
const validDriver = driver => driver && isText(driver.id) && isText(driver.name);
function validOrder(order) {
  if (!order || !isText(order.id) || order.restaurant_id !== restaurantId ||
      !isText(order.restaurant_name) || !isText(order.delivery_address) || !isMoney(order.total) ||
      !Object.hasOwn(labels, order.status) || !Array.isArray(order.items) || !order.items.length ||
      !order.items.every(item => item && isText(item.name) && typeof item.quantity === "string" &&
        /^[1-9]\d*$/.test(item.quantity) && isMoney(item.line_total))) return false;
  const stage = order.delivery_status;
  const driver = order.driver_name;
  if (stage === null || stage === "pending") {
    if (driver !== null) return false;
  } else if (!Object.hasOwn(deliveryLabels, stage) || !isText(driver)) return false;
  if (order.status === "ready") return [null, "pending", "driver_assigned"].includes(stage);
  if (order.status === "picked_up") return stage === "en_route";
  if (order.status === "delivered") return stage === "delivered";
  return stage === null;
}

// HTTP success alone is not evidence that the requested mutation was saved.
function confirmedMutation(response, order, suffix, payload) {
  const body = response.body;
  if (suffix === "/status") {
    return response.status === 200 && validOrder(body) && body.id === order.id &&
      body.status === payload.status;
  }
  if (!body || !isText(body.id) || body.order_id !== order.id) return false;
  const pair = (body.order_status === "ready" &&
      (body.status === "pending" ? body.driver === null :
        body.status === "driver_assigned" && validDriver(body.driver))) ||
    (body.order_status === "picked_up" && body.status === "en_route" && validDriver(body.driver)) ||
    (body.order_status === "delivered" && body.status === "delivered" && validDriver(body.driver));
  if (!pair) return false;
  // Creation and assignment may return an existing delivery that has since progressed.
  if (suffix === "/delivery") return response.status === 200 || response.status === 201;
  if (suffix === "/delivery/driver") {
    return response.status === 200 && body.driver?.id === payload.driver_id;
  }
  return suffix === "/delivery/status" && response.status === 200 && body.status === payload.status;
}

function agreesWithSavedOrder(body, suffix, orderId) {
  const saved = orders.find(order => order.id === orderId);
  if (!saved) return false;
  return suffix === "/status"
    ? saved.status === body.status && saved.delivery_status === body.delivery_status &&
      saved.driver_name === body.driver_name
    : saved.status === body.order_status && saved.delivery_status === body.status &&
      saved.driver_name === (body.driver?.name ?? null);
}

function restriction() {
  if (!restaurantId) return "Choose an assigned restaurant from Manage restaurant first.";
  if (denied) return "Operation not permitted. Check your restaurant assignment or sign in again.";
  return staffRestriction("restaurant_user", restaurantId) ?
    "Sign in as a manager assigned to this restaurant to manage orders." : "";
}

function clearQueue() {
  orders = [];
  drivers = [];
  rosterError = "";
  active.replaceChildren();
  past.replaceChildren();
  queue.hidden = true;
}

function updateAccess() {
  const message = restriction();
  setStatus(access, message, message ? "warning" : "");
  refresh.hidden = Boolean(message);
  refresh.disabled = busy || Boolean(message);
  back.hidden = !restaurantId;
  if (restaurantId) back.href = "edit-restaurant.html?id=" + encodeURIComponent(restaurantId);
  if (message) clearQueue();
  return !message;
}

// Reject responses belonging to a previous session or invalidated refresh.
function current(ticket, token) {
  return ticket === generation && token === staffToken() && updateAccess();
}

function rejectAccess(response) {
  if (response.status !== 401 && response.status !== 403) return false;
  denied = true;
  const message = managementError(response.status, response.body);
  clearQueue();
  updateAccess();
  setStatus(loading, "");
  setStatus(feedback, message + " Sign in again to reload the workspace.", "error");
  return true;
}

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function button(label, action) {
  const node = element("button", label);
  node.type = "button";
  node.addEventListener("click", action);
  return node;
}

function action(order, label, suffix, method, payload, confirm = false) {
  return button(label, () => {
    if (busy || !updateAccess()) return;
    if (confirm && !window.confirm("Cancel order " + order.id + "? This cannot be undone.")) return;
    mutate(order, suffix, method, payload);
  });
}

function renderOrder(order) {
  const row = element("li", undefined, "staff-order-card");
  row.dataset.orderId = order.id;
  const heading = element("h3", "Order " + order.id);
  heading.tabIndex = -1;
  row.append(heading, element("p", labels[order.status], "order-status badge"));
  row.append(element("p", "Delivery: " + (deliveryLabels[order.delivery_status] ?? "Not created"), "staff-delivery-status"));
  if (order.driver_name) row.append(element("p", "Driver: " + order.driver_name));
  row.append(element("p", "Address: " + order.delivery_address));
  const items = element("ul", undefined, "staff-purchased-items");
  for (const item of order.items) {
    items.append(element("li", item.name + " × " + item.quantity + " — $" + item.line_total));
  }
  row.append(items, element("p", "Total: $" + order.total));
  const controls = element("div", undefined, "order-actions");
  const transitions = {pending: ["Confirm order", "confirmed"], confirmed: ["Start preparing", "preparing"], preparing: ["Mark ready", "ready"]};
  if (Object.hasOwn(transitions, order.status)) {
    const [label, target] = transitions[order.status];
    controls.append(action(order, label, "/status", "PATCH", {status: target}));
  }
  if (["pending", "confirmed"].includes(order.status)) {
    controls.append(action(order, "Cancel order", "/status", "PATCH", {status: "cancelled"}, true));
  }
  if (order.status === "ready" && order.delivery_status === null) {
    controls.append(action(order, "Create delivery", "/delivery", "POST"));
  } else if (order.status === "ready" && order.delivery_status === "pending") {
    if (rosterError || !drivers.length) {
      controls.append(element("p", rosterError || "No drivers available. Refresh orders to check again.", "status warning"));
    } else {
      const select = element("select");
      select.setAttribute("aria-label", "Driver for order " + order.id);
      const placeholder = element("option", "Select driver");
      placeholder.value = "";
      select.append(placeholder);
      for (const driver of drivers) {
        const option = element("option", driver.name + " (" + driver.id + ")");
        option.value = driver.id;
        select.append(option);
      }
      const assign = button("Assign driver", () => {
        if (busy || !select.value || !updateAccess()) return;
        mutate(order, "/delivery/driver", "PATCH", {driver_id: select.value});
      });
      assign.disabled = true;
      select.addEventListener("change", () => { assign.disabled = busy || !select.value; });
      controls.append(select, assign);
    }
  } else if (order.status === "ready" && order.delivery_status === "driver_assigned") {
    controls.append(action(order, "Mark picked up", "/delivery/status", "PATCH", {status: "en_route"}));
  } else if (order.status === "picked_up" && order.delivery_status === "en_route") {
    controls.append(action(order, "Mark delivered", "/delivery/status", "PATCH", {status: "delivered"}));
  }
  row.append(controls);
  return row;
}

function renderQueue() {
  const ongoing = orders.filter(order => !terminal(order));
  const finished = orders.filter(terminal);
  active.replaceChildren(...ongoing.map(renderOrder));
  past.replaceChildren(...finished.map(renderOrder));
  document.getElementById("staff-active-empty").textContent = ongoing.length ? "" : "No active orders.";
  document.getElementById("staff-past-empty").textContent = finished.length ? "" : "No completed or cancelled orders.";
  queue.hidden = false;
}

function restoreOrderFocus(orderId) {
  // Do not steal focus if the user navigated to another control during the request.
  if (document.activeElement !== document.body && !queue.contains(document.activeElement)) return;
  const row = [...active.children, ...past.children].find(card => card.dataset.orderId === orderId);
  const target = row?.querySelector("button:not(:disabled), select:not(:disabled)") ??
    row?.querySelector("h3") ?? (!refresh.hidden ? refresh : null);
  target?.focus();
}

async function readQueue(ticket, token) {
  clearQueue();
  setStatus(loading, "Loading orders…", "loading");
  try {
    const result = await staffRequest(root + "/orders", {preserveQuantity: true});
    if (!current(ticket, token) || rejectAccess(result)) return;
    if (!result.ok) throw new Error(managementError(result.status, result.body));
    if (result.status !== 200 || !Array.isArray(result.body) || !result.body.every(validOrder) ||
        new Set(result.body.map(order => order.id)).size !== result.body.length) {
      throw new Error("Unexpected order data.");
    }
    const savedOrders = result.body;
    if (savedOrders.some(order => order.status === "ready" && order.delivery_status === "pending")) {
      try {
        const roster = await staffRequest(root + "/drivers");
        if (!current(ticket, token) || rejectAccess(roster)) return;
        if (roster.status !== 200 || !Array.isArray(roster.body) || !roster.body.every(validDriver) ||
            new Set(roster.body.map(driver => driver.id)).size !== roster.body.length) {
          throw new Error("Driver list unavailable.");
        }
        drivers = roster.body;
      } catch {
        if (!current(ticket, token)) return;
        rosterError = "Could not load drivers. Refresh orders before assigning one.";
      }
    }
    if (!current(ticket, token)) return;
    orders = savedOrders;
    renderQueue();
    setStatus(loading, "");
    return true;
  } catch (error) {
    if (!current(ticket, token)) return;
    clearQueue();
    setStatus(loading, "Could not load orders: " + (error.message || "Connection failed.") + " Select Refresh orders to try again.", "error");
  }
}

async function reload() {
  if (busy || !updateAccess()) return;
  busy = true;
  refresh.disabled = true;
  const ticket = ++generation;
  const token = staffToken();
  try {
    if (await readQueue(ticket, token) && current(ticket, token)) setStatus(feedback, "");
  } finally {
    if (ticket === generation) {
      busy = false;
      updateAccess();
    }
  }
}

async function mutate(order, suffix, method, payload) {
  if (busy || !updateAccess() || !orders.includes(order)) return;
  busy = true;
  refresh.disabled = true;
  const ticket = ++generation;
  const token = staffToken();
  let accepted = null;
  // Do not permit another action using the pre-write snapshot, even on another row.
  queue.querySelectorAll("button, select").forEach(control => { control.disabled = true; });
  setStatus(feedback, "Saving order " + order.id + "…", "loading");
  try {
    const response = await staffRequest(root + "/orders/" + encodeURIComponent(order.id) + suffix, {method, payload, preserveQuantity: true});
    if (!current(ticket, token) || rejectAccess(response)) return;
    if (response.status >= 500) throw new Error("Unconfirmed write");
    if (!response.ok) {
      setStatus(feedback, managementError(response.status, response.body) + " Refreshing saved orders; check the current status before retrying.", "error");
    } else if (confirmedMutation(response, order, suffix, payload)) {
      accepted = response.body;
      setStatus(feedback, "Request accepted for order " + order.id + ". Checking saved status.", "loading");
    } else {
      throw new Error("Unexpected write response");
    }
  } catch {
    if (!current(ticket, token)) return;
    setStatus(feedback, "Could not confirm the update. Checking saved orders; do not retry until you have checked the current status.", "warning");
  } finally {
    if (current(ticket, token)) {
      const refreshed = await readQueue(ticket, token);
      if (accepted && current(ticket, token)) {
        if (!refreshed) {
          setStatus(feedback, "Update accepted, but the saved orders could not be loaded. Refresh orders before taking another action.", "warning");
        } else if (agreesWithSavedOrder(accepted, suffix, order.id)) {
          setStatus(feedback, "Order " + order.id + " updated. Saved orders refreshed.", "success");
        } else {
          setStatus(feedback, "Update accepted, but the refreshed order differs from the response. Check the current saved status.", "warning");
        }
      }
    }
    if (ticket === generation) {
      busy = false;
      if (updateAccess()) restoreOrderFocus(order.id);
    }
  }
}

// Native Enter activation repeats on keydown. A refresh can focus a different
// fulfillment button while the original key is still held; ignore repeats on
// the stable queue container, not on buttons that are replaced during rendering.
queue.addEventListener("keydown", event => {
  if (event.key === "Enter" && event.repeat && event.target.closest("button")) {
    event.preventDefault();
  }
}, true);

refresh.addEventListener("click", reload);
// A restored page may contain a queue older than another tab's updates.
window.addEventListener("pageshow", event => { if (event.persisted) reload(); });
window.addEventListener("sessionchange", () => {
  ++generation;
  busy = false;
  clearQueue();
  setStatus(loading, "");
  setStatus(feedback, "");
  updateAccess();
});
reload();
