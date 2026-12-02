// Sign staff into Food4Thought through the shared role-aware login API.
// Redirect only to known local management pages; never place credentials or
// tokens in the URL or expose backend authorization decisions in the browser.
import { setStatus } from "./ui.js";
import { requestJson } from "./api-client.js";
import { openStaffWorkspace, validLoginResponse } from "./staff-session.js";
import "./session-navigation.js";

const form = document.getElementById("staff-signin-form");
const fieldset = document.getElementById("staff-signin-fields");
const status = document.getElementById("staff-signin-status");
const errors = document.getElementById("staff-signin-errors");
const customerHelp = document.getElementById("customer-signin-help");
const email = form.elements.namedItem("email");
const password = form.elements.namedItem("password");
let pending = false;

form.addEventListener("submit", async event => {
  event.preventDefault();
  if (pending || !form.reportValidity()) return;

  pending = true;
  fieldset.disabled = true;
  form.setAttribute("aria-busy", "true");
  errors.textContent = "";
  customerHelp.hidden = true;
  setStatus(status, "Signing in…", "loading");
  const submittedPassword = password.value;
  try {
    const response = await requestJson("/auth/login", {
      method: "POST", payload: { email: email.value, password: submittedPassword },
    });
    status.textContent = "";
    if (!response.ok) {
      errors.textContent = response.status === 401
        ? "Invalid email or password."
        : `Could not sign in (HTTP ${response.status}).`;
      return;
    }
    const body = response.body;
    if (!validLoginResponse(response)) {
      errors.textContent = "Sign-in response was unexpected. Try signing in again.";
      return;
    }
    if (body.role === "customer") {
      errors.textContent = "Customer accounts use customer sign-in.";
      customerHelp.hidden = false;
      return;
    }
    openStaffWorkspace(body, new URLSearchParams(location.search).get("next"));
  } catch {
    status.textContent = "";
    errors.textContent = "Could not complete sign-in. Check your connection and try again.";
  } finally {
    password.value = "";
    pending = false;
    fieldset.disabled = false;
    form.removeAttribute("aria-busy");
  }
});
