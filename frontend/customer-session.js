// Share the customer bearer session between Food4Thought's menu and cart pages.
// The token stays in the current tab, while the backend enforces identity and roles.
import { requestJson } from "./api-client.js";

const TOKEN_KEY = "food4thought.customer.token";

export function customerToken() {
  return sessionStorage.getItem(TOKEN_KEY);
}

export function saveCustomerToken(token) {
  sessionStorage.setItem(TOKEN_KEY, token);
  window.dispatchEvent(new Event("sessionchange"));
}

export function forgetCustomerToken() {
  sessionStorage.removeItem(TOKEN_KEY);
  window.dispatchEvent(new Event("sessionchange"));
}

export function customerRequest(path, options = {}) {
  const token = customerToken();
  const headers = { ...options.headers };
  if (token) headers.Authorization = `Bearer ${token}`;
  return requestJson(path, { ...options, headers, preserveQuantity: true });
}

export function customerError(status, body, quantityRequest = false) {
  if (status === 401) {
    forgetCustomerToken();
    return "Your session is missing or expired. Sign in again from My account.";
  }
  if (status === 422) {
    return quantityRequest
      ? "Invalid input. Use a positive whole-number quantity."
      : "Invalid input. Review the submitted request.";
  }
  return typeof body?.detail === "string" && body.detail
    ? body.detail : `Request failed (HTTP ${status}).`;
}
