// Show the active Food4Thought role and permitted workspace in the shared header.
// These links reflect tab session state; requests still go through backend authorization.
import { customerToken, forgetCustomerToken } from "./customer-session.js";
import { forgetStaffToken, staffRole, staffSignInHref, staffToken, staffWorkspace } from "./staff-session.js";
import { icon } from "./ui.js";

const nav = document.querySelector(".site-header nav");
const page = window.location.pathname.split("/").pop();
const currentPage = page || "account.html";
let displayedTokens;

function link(href, label, symbol) {
  const anchor = document.createElement("a");
  anchor.href = href;
  anchor.className = "with-icon";
  anchor.append(icon(symbol), label);
  if (href.split("?")[0] === currentPage) anchor.setAttribute("aria-current", "page");
  return anchor;
}

function group(className) {
  const element = document.createElement("div");
  element.className = className;
  return element;
}

function accountGroup(role, href, label) {
  const account = group("nav-account");
  if (role) {
    const badge = document.createElement("span");
    badge.className = "session-role";
    badge.textContent = role;
    account.append(badge);
  }
  account.append(link(href, label, "person"));
  return account;
}

function renderSessionNavigation() {
  const role = staffRole();
  const token = customerToken();
  displayedTokens = [staffToken(), token];

  // Page navigation follows the logo; account identity and actions stay together
  // on the right. DOM order matches visual and keyboard order at every width.
  const primary = group("nav-primary");
  const actions = group("nav-utilities");
  primary.append(link("index.html", "Browse restaurants", "restaurant"));

  if (role) {
    const admin = role === "administrator";
    primary.append(link(staffWorkspace(), admin ? "Create restaurant" : "Manage restaurant",
      admin ? "add_business" : "storefront"));
    if (admin) primary.append(link("reports.html", "Reports", "fact_check"));
    actions.append(accountGroup(admin ? "Administrator" : "Restaurant manager", "account.html", "Switch account"));
    const signOut = document.createElement("button");
    signOut.type = "button";
    signOut.className = "with-icon nav-sign-out";
    signOut.append(icon("logout"), "Sign out");
    signOut.addEventListener("click", () => {
      forgetCustomerToken();
      forgetStaffToken();
      window.location.replace("./");
    });
    actions.append(signOut);
  } else {
    primary.append(link("orders.html", "My orders", "receipt_long"));
    actions.append(link(staffSignInHref(), "Staff sign in", "admin_panel_settings"));
    actions.append(accountGroup(token ? "Customer" : null, "account.html", "My account"));
    actions.append(link("cart.html", "My cart", "shopping_bag"));
  }
  nav.replaceChildren(primary, actions);
}

// Older pages could leave both tokens in one tab without recording which was newer.
// Never choose an account for the user when the active session is ambiguous.
export const ambiguousSession = Boolean(staffToken() && customerToken());
if (ambiguousSession) {
  forgetCustomerToken();
  forgetStaffToken();
  if (page !== "account.html") window.location.replace("account.html?session=ambiguous");
}
renderSessionNavigation();
window.addEventListener("sessionchange", renderSessionNavigation);
window.addEventListener("pageshow", event => {
  if (event.persisted && (displayedTokens[0] !== staffToken() || displayedTokens[1] !== customerToken())) {
    window.location.reload();
  }
});
