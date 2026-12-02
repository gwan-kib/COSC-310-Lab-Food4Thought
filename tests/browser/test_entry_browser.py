"""Exercise the sign-in-first entry and existing public navigation using isolated accounts."""
import os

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


def test_demo_presets_on_default_entry(page, live_server):
    page.route("**/demo-accounts", lambda route: route.fulfill(json={
        "customer": {"email": "demo@example.invalid", "password": "demo-password"},
    }))
    page.goto(live_server + "/")
    page.locator('[data-demo-role="customer"]').click()
    expect(page.locator("#signin-email")).to_have_value("demo@example.invalid")
    expect(page.locator("#signin-password")).to_have_value("demo-password")
