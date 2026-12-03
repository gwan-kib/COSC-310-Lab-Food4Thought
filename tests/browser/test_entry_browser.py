"""Exercise the sign-in-first entry and existing public navigation using isolated accounts."""
import json
import os
from datetime import datetime, timedelta, timezone

import pytest

if os.environ.get("REQUIRE_BROWSER_TESTS") != "1":
    pytest.importorskip("playwright.sync_api")

from playwright.sync_api import expect  # noqa: E402


@pytest.mark.parametrize("entry", ["/", "/app/"])
def test_signed_out_entry(page, live_server, entry):
    page.goto(live_server + entry)
    expect(page.locator("#signin-form")).to_be_visible()
    expect(page.locator("#register-form")).to_be_visible()
    expect(page.get_by_role("link", name="Staff sign in")).to_be_visible()
    page.get_by_role("link", name="Browse restaurants").click()
    expect(page.locator("#restaurant-list")).to_be_visible()
    assert page.page_errors == []


@pytest.mark.parametrize(("role", "destination"), [
    ("customer_a", "account.html"),
    ("restaurant_user", "edit-restaurant.html?id=restaurant-001"),
    ("administrator", "create-restaurant.html"),
])
def test_sign_in_and_reopen_entry(page, live_server, auth_accounts, role, destination):
    account = auth_accounts.accounts[role]
    page.goto(live_server + "/")
    form = page.locator("#signin-form")
    form.get_by_label("Email").fill(account.record.email)
    form.get_by_label("Password").fill(account.password)
    form.get_by_role("button", name="Sign in", exact=True).click()
    expect(page).to_have_url(f"{live_server}/app/{destination}")
    page.goto(live_server + "/app/")
    expect(page).to_have_url(f"{live_server}/app/{destination}")
    if role == "customer_a":
        expect(page.locator("#profile-email")).to_have_text(account.record.email)
    assert page.page_errors == []


@pytest.mark.parametrize("role", ["customer", "restaurant_user", "administrator"])
def test_invalid_saved_session_returns_to_sign_in(page, live_server, role):
    page.goto(live_server + "/app/index.html")
    page.evaluate("""role => {
        if (role === "customer") {
            sessionStorage.setItem("food4thought.customer.token", "invalid-token");
        } else {
            sessionStorage.setItem("food4thought.staff.token", "invalid-token");
            sessionStorage.setItem("food4thought.staff.role", role);
        }
    }""", role)
    page.goto(live_server + "/app/")
    expect(page.locator("#signin-form")).to_be_visible()
    expect(page.locator("#session-status")).to_contain_text("expired")
    assert page.evaluate("sessionStorage.getItem('food4thought.customer.token')") is None
    assert page.evaluate("sessionStorage.getItem('food4thought.staff.token')") is None
    assert page.page_errors == []


def test_legacy_restaurant_deep_link(page, live_server):
    page.goto(live_server + "/app/#/restaurants/restaurant-001")
    expect(page.locator("#menu-list li")).not_to_have_count(0)
    expect(page.locator("#signin-form")).to_have_count(0)
    assert page.page_errors == []


def test_legacy_bookmark_from_open_sign_in_page(page, live_server):
    page.goto(live_server + "/app/")
    expect(page.locator("#signin-email")).to_be_enabled()
    page.goto(live_server + "/app/#/restaurants/restaurant-001")
    expect(page).to_have_url(f"{live_server}/app/index.html#/restaurants/restaurant-001")
    expect(page.locator("#menu-list li")).not_to_have_count(0)
    expect(page.locator("#signin-form")).to_have_count(0)
    assert page.page_errors == []


@pytest.mark.parametrize(("role", "destination"), [
    ("restaurant_user", "edit-restaurant.html?id=restaurant-001"),
    ("administrator", "create-restaurant.html"),
])
def test_back_after_automatic_staff_restore_returns_to_browse(
    page, live_server, auth_accounts, role, destination
):
    account = auth_accounts.accounts[role]
    page.goto(live_server + "/app/")
    form = page.locator("#signin-form")
    form.get_by_label("Email").fill(account.record.email)
    form.get_by_label("Password").fill(account.password)
    form.get_by_role("button", name="Sign in", exact=True).click()
    workspace = f"{live_server}/app/{destination}"
    expect(page).to_have_url(workspace)

    page.get_by_role("link", name="Browse restaurants").click()
    browse = f"{live_server}/app/index.html"
    expect(page).to_have_url(browse)
    expect(page.locator("#restaurant-list")).to_be_visible()
    page.get_by_role("link", name="Food4Thought", exact=True).click()
    expect(page).to_have_url(workspace)

    page.go_back()
    expect(page).to_have_url(browse)
    expect(page.locator("#restaurant-list")).to_be_visible()
    assert page.evaluate("sessionStorage.getItem('food4thought.staff.token')")
    assert page.page_errors == []


def test_demo_presets_on_default_entry(page, live_server):
    page.route("**/demo-accounts", lambda route: route.fulfill(json={
        "customer": {"email": "demo@example.invalid", "password": "demo-password"},
    }))
    page.goto(live_server + "/")
    page.locator('[data-demo-role="customer"]').click()
    expect(page.locator("#signin-email")).to_have_value("demo@example.invalid")
    expect(page.locator("#signin-password")).to_have_value("demo-password")


@pytest.mark.parametrize("role", ["customer_a", "restaurant_user", "administrator"])
def test_expired_real_session_on_reentry(page, live_server, auth_accounts, role):
    account = auth_accounts.accounts[role]
    page.goto(live_server + "/")
    form = page.locator("#signin-form")
    form.get_by_label("Email").fill(account.record.email)
    form.get_by_label("Password").fill(account.password)
    form.get_by_role("button", name="Sign in", exact=True).click()
    expect(form).to_be_hidden()

    sessions_path = auth_accounts.paths["sessions"]
    sessions = json.loads(sessions_path.read_text(encoding="utf-8"))
    now = datetime.now(timezone.utc)
    for session in sessions:
        session["issued_at"] = (now - timedelta(hours=25)).isoformat()
        session["expires_at"] = (now - timedelta(hours=1)).isoformat()
    sessions_path.write_text(json.dumps(sessions), encoding="utf-8")

    page.goto(live_server + "/app/")
    expect(page.locator("#signin-form")).to_be_visible()
    expect(page.locator("#session-status")).to_contain_text("expired")
    assert page.page_errors == []


def test_manager_reentry_uses_current_assignment(page, live_server, auth_accounts):
    manager = auth_accounts.accounts["restaurant_user"]
    page.goto(live_server + "/")
    form = page.locator("#signin-form")
    form.get_by_label("Email").fill(manager.record.email)
    form.get_by_label("Password").fill(manager.password)
    form.get_by_role("button", name="Sign in", exact=True).click()
    expect(page).to_have_url(f"{live_server}/app/edit-restaurant.html?id=restaurant-001")

    path = auth_accounts.paths["staff"]
    staff = json.loads(path.read_text(encoding="utf-8"))
    for record in staff:
        if record["role"] == "restaurant_user":
            record["restaurant_ids"] = ["restaurant-002"]
    path.write_text(json.dumps(staff), encoding="utf-8")
    page.goto(live_server + "/app/")
    expect(page).to_have_url(f"{live_server}/app/edit-restaurant.html?id=restaurant-002")
    assert page.page_errors == []


@pytest.mark.parametrize("replacement", [None, "new-staff-token"])
@pytest.mark.parametrize("status", [200, 401, None])
def test_staff_session_changes_while_entry_check_is_pending(page, live_server, replacement, status):
    page.goto(live_server + "/app/index.html")
    page.evaluate("""() => {
        sessionStorage.setItem("food4thought.staff.token", "old-staff-token");
        sessionStorage.setItem("food4thought.staff.role", "administrator");
    }""")

    def change_session(route):
        page.evaluate("""replacement => {
            if (replacement === null) {
                sessionStorage.removeItem("food4thought.staff.token");
                sessionStorage.removeItem("food4thought.staff.role");
            } else {
                sessionStorage.setItem("food4thought.staff.token", replacement);
            }
            window.dispatchEvent(new Event("sessionchange"));
        }""", replacement)
        if status is None:
            route.abort()
        else:
            route.fulfill(status=status, json={"role": "administrator"} if status == 200
                          else {"detail": "Authentication required"})

    page.route("**/auth/session", change_session)
    page.goto(live_server + "/app/")
    expect(page.locator("#signin-form")).to_be_visible()
    expect(page.locator("#signin-email")).to_be_enabled()
    expect(page.locator("#register-form fieldset")).to_be_enabled()
    expect(page.locator("#session-status")).to_contain_text("Sign in or create an account")
    assert page.evaluate("sessionStorage.getItem('food4thought.staff.token')") == replacement
    expect(page).to_have_url(f"{live_server}/app/")
    assert page.page_errors == []
