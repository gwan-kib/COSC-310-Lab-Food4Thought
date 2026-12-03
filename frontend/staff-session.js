// Keep a staff session and its navigation context in this browser tab.
// Assignment metadata guides the UI. The backend checks every management write.
import { requestJson } from "./api-client.js";
import { forgetCustomerToken } from "./customer-session.js";

const TOKEN_KEY = "food4thought.staff.token";
const ROLE_KEY = "food4thought.staff.role";
const ASSIGNMENTS_KEY = "food4thought.staff.restaurantIds";
const EDIT_PAGE = "edit-restaurant.html";

export function staffToken() {
  return sessionStorage.getItem(TOKEN_KEY);
}

export function staffRole() {
  const role = sessionStorage.getItem(ROLE_KEY);
  return staffToken() && ["restaurant_user", "administrator"].includes(role) ? role : null;
}

function staffAssignments() {
  try {
    const ids = JSON.parse(sessionStorage.getItem(ASSIGNMENTS_KEY));
    return Array.isArray(ids) ? ids : null;
  } catch {
    return null;
  }
}

export function staffCanManage(restaurantId) {
  return staffRole() === "restaurant_user" && Boolean(staffAssignments()?.includes(restaurantId));
}

export function validLoginResponse(response) {
  const body = response.body;
  return response.status === 200 && typeof body?.access_token === "string" &&
    Boolean(body.access_token) && body.token_type === "bearer" &&
    ["customer", "restaurant_user", "administrator"].includes(body.role);
}

export function staffWorkspace() {
  if (staffRole() === "administrator") return "create-restaurant.html";
  const id = staffAssignments()?.[0];
  return id ? `${EDIT_PAGE}?id=${encodeURIComponent(id)}` : EDIT_PAGE;
}

export function openStaffWorkspace({ access_token, role, restaurant_ids }, next = null, { replace = false } = {}) {
  forgetCustomerToken();
  sessionStorage.setItem(TOKEN_KEY, access_token);
  sessionStorage.setItem(ROLE_KEY, role);
  sessionStorage.removeItem(ASSIGNMENTS_KEY);
  if (Array.isArray(restaurant_ids) && restaurant_ids.every(id => typeof id === "string" && id)) {
    sessionStorage.setItem(ASSIGNMENTS_KEY, JSON.stringify(restaurant_ids));
  }
  let destination = staffWorkspace();
  if (next && role === "restaurant_user") {
    const editor = new URL(EDIT_PAGE, window.location.href);
    try {
      const target = new URL(next, window.location.href);
      const id = target.searchParams.get("id");
      if (target.origin === editor.origin && target.pathname === editor.pathname && staffCanManage(id)) {
        destination = `${EDIT_PAGE}?id=${encodeURIComponent(id)}`;
      }
    } catch {
      // A malformed return target falls back to the default workspace.
    }
  }
  if (replace) {
    window.location.replace(destination);
  } else {
    window.location.assign(destination);
  }
}

export function staffRestriction(requiredRole, restaurantId = null) {
  const role = staffRole();
  if (!role) return "Sign in with a staff account to make changes.";
  if (role !== requiredRole) {
    return requiredRole === "administrator"
      ? "Only an administrator can create restaurants."
      : "Only a restaurant manager can change restaurant details and availability.";
  }
  if (role === "administrator") return "";
  const ids = staffAssignments();
  if (!ids) return "Sign in again to load your restaurant assignments.";
  if (!ids.length) return "No restaurant is assigned to this account. Contact an administrator.";
  if (!restaurantId) return "";
  return ids.includes(restaurantId) ? "" : "This is read-only. Only a manager assigned to this restaurant can make changes.";
}

export function forgetStaffToken() {
  sessionStorage.removeItem(TOKEN_KEY);
  sessionStorage.removeItem(ROLE_KEY);
  sessionStorage.removeItem(ASSIGNMENTS_KEY);
  window.dispatchEvent(new Event("sessionchange"));
}

export function staffRequest(path, options = {}) {
  const token = staffToken();
  const headers = { ...options.headers };
  if (token) headers.Authorization = `Bearer ${token}`;
  return requestJson(path, { ...options, headers });
}

export function managementError(status, body) {
  if (status === 401) {
    forgetStaffToken();
    return "Your staff session is missing or expired; sign in again.";
  }
  if (status === 403) return "Operation not permitted.";
  return typeof body?.detail === "string" && body.detail
    ? body.detail : `Request failed (HTTP ${status}).`;
}

export function staffSignInHref() {
  const current = window.location.pathname.split("/").pop();
  const destination = ["create-restaurant.html", "edit-restaurant.html"].includes(current)
    ? current + window.location.search : null;
  return destination ? `staff-sign-in.html?next=${encodeURIComponent(destination)}` : "staff-sign-in.html";
}
