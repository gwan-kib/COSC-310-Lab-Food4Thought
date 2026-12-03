// Show the active Food4Thought role and permitted workspace in the shared header.
// These links reflect tab session state; requests still go through backend authorization.
import { customerToken, forgetCustomerToken } from "./customer-session.js";
import { forgetStaffToken, staffRole, staffSignInHref, staffToken, staffWorkspace } from "./staff-session.js";
import { icon } from "./ui.js";

const nav = document.querySelector(".site-header nav");
const customerLinks = nav.querySelectorAll('a[href="account.html"], a[href="cart.html"], a[href="orders.html"]');
const page = window.location.pathname.split("/").pop();
let renderedControls = [];
let displayedTokens;

function link(href, label, symbol) {
  const anchor = document.createElement("a");
  anchor.href = href;
  anchor.className = "with-icon";
  anchor.append(icon(symbol), label);
  if (href.split("?")[0] === page) anchor.setAttribute("aria-current", "page");
  return anchor;
}

function renderSessionNavigation() {
  const role = staffRole();
  const token = customerToken();
  displayedTokens = [staffToken(), token];
  for (const element of renderedControls) element.remove();
  renderedControls = [];
  for (const element of customerLinks) element.hidden = Boolean(role);

  if (role || token) {
    const badge = document.createElement("span");
    badge.className = "badge badge-available session-role";
    badge.textContent = role === "administrator" ? "Administrator" :
      role === "restaurant_user" ? "Restaurant manager" : "Customer";
    renderedControls.push(badge);
  }

  if (role) {
    const admin = role === "administrator";
    const workspace = link(staffWorkspace(), admin ? "Create restaurant" : "Manage restaurant",
      admin ? "add_business" : "storefront");
    const signOut = document.createElement("button");
    signOut.type = "button";
    signOut.className = "with-icon";
    signOut.append(icon("logout"), "Sign out");
    signOut.addEventListener("click", () => {
      forgetCustomerToken();
      forgetStaffToken();
      window.location.replace("./");
    });
    // Administrators also read the platform reports (#157); the API still checks the role.
    const reports = admin ? [link("reports.html", "Reports", "fact_check")] : [];
    renderedControls.push(workspace, ...reports, link("account.html", "Switch account", "person"), signOut);
  } else {
    renderedControls.push(link(staffSignInHref(), "Staff sign in", "admin_panel_settings"));
  }
  nav.append(...renderedControls);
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
