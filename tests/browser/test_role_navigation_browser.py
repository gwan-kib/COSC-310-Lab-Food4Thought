"""Verify role-aware navigation and switching against the real Food4Thought API.
Each browser context uses disposable role accounts and JSON stores.
"""

import json
import os

import pytest

from app.repositories.restaurant import RestaurantRepository

if os.environ.get("REQUIRE_BROWSER_TESTS") != "1":
    pytest.importorskip("playwright.sync_api")

from playwright.sync_api import expect  # noqa: E402


def submit_login(page, account, selector):
    form = page.locator(selector)
    form.get_by_label("Email").fill(account.record.email)
    form.get_by_label("Password").fill(account.password)
    with page.expect_response("**/auth/login") as login:
        form.get_by_role("button", name="Sign in", exact=True).click()
    assert login.value.status == 200


@pytest.mark.parametrize(("role", "label", "workspace", "destination"), [
    ("restaurant_user", "Restaurant manager", "Manage restaurant", "edit-restaurant.html?id=restaurant-001"),
    ("administrator", "Administrator", "Create restaurant", "create-restaurant.html"),
])
@pytest.mark.parametrize(("entry", "form"), [
    ("/app/staff-sign-in.html", "#staff-signin-form"),
    ("/", "#signin-form"),
], ids=["staff-entry", "default-entry"])
def test_staff_returns_from_menu_and_can_manage(
    page, live_server, auth_accounts, isolated_restaurants_path, role, label, workspace, destination, entry, form
):
    page.goto(live_server + entry)
    expect(page.locator(form)).to_be_visible()
    submit_login(page, auth_accounts.accounts[role], form)
    expect(page).to_have_url(f"{live_server}/app/{destination}")
    nav = page.get_by_role("navigation", name="Main navigation")
    expect(nav.get_by_text(label, exact=True)).to_be_visible()
    nav.get_by_role("link", name="Browse restaurants").click()
    page.get_by_role("button", name="Harbour Slice, Italian").click()
    expect(page.locator("#menu-list li")).to_have_count(2)
    expect(nav.get_by_text(label, exact=True)).to_be_visible()
    expect(nav.get_by_role("link", name="My cart")).to_have_count(0)
    expect(page.locator("#menu-list button")).to_have_count(0)
    expect(page.get_by_role("link", name="Edit restaurant", exact=True)).to_have_count(0)
    nav.get_by_role("link", name=workspace, exact=True).click()
    expect(page).to_have_url(f"{live_server}/app/{destination}")

    repo = RestaurantRepository(isolated_restaurants_path)
    if role == "restaurant_user":
        expect(page.get_by_label("Name", exact=True)).to_have_value("Cedar Bowl")
        with page.expect_response(lambda r: r.request.method == "PATCH") as changed:
            page.get_by_role("button", name="Mark unavailable for Vegetable bowl").click()
        assert changed.value.status == 200
        assert repo.get_record("restaurant-001").menu_items[0].available is False
    else:
        page.get_by_label("Name", exact=True).fill("Session Cafe")
        page.get_by_label("Cuisine", exact=True).fill("Cafe")
        page.get_by_label("Description", exact=True).fill("Breakfast")
        with page.expect_response(lambda r: r.request.method == "POST") as changed:
            page.get_by_role("button", name="Create restaurant", exact=True).click()
        assert changed.value.status == 201
        assert any(row.name == "Session Cafe" for row in repo.load_records())

    nav.get_by_role("button", name="Sign out", exact=True).click()
    expect(page).to_have_url(f"{live_server}/app/")
    expect(nav.get_by_role("link", name="Staff sign in")).to_be_visible()
    expect(nav.get_by_text(label, exact=True)).to_have_count(0)
    assert page.page_errors == []


def test_wrong_role_preserves_customer_session_then_valid_switches_replace_it(
    page, live_server, auth_accounts
):
    customer = auth_accounts.accounts["customer_a"]
    other = auth_accounts.accounts["customer_b"]
    manager = auth_accounts.accounts["restaurant_user"]
    page.goto(f"{live_server}/app/account.html")
    submit_login(page, customer, "#signin-form")
    expect(page.locator("#profile-email")).to_have_text(customer.record.email)

    original_token = page.evaluate("sessionStorage.getItem('food4thought.customer.token')")
    assert original_token
    page.goto(f"{live_server}/app/staff-sign-in.html")
    submit_login(page, other, "#staff-signin-form")
    expect(page.get_by_role("alert")).to_contain_text("Customer accounts")
    assert page.evaluate("sessionStorage.getItem('food4thought.staff.token')") is None
    assert page.evaluate("sessionStorage.getItem('food4thought.customer.token')") == original_token
    page.get_by_role("link", name="Customer sign in", exact=True).click()
    expect(page.locator("#signin-form")).to_be_visible()
    expect(page.locator("#signed-in")).to_be_hidden()
    assert page.evaluate("sessionStorage.getItem('food4thought.customer.token')") == original_token

    # Failed replacement credentials must not discard A; a successful sign-in selects B.
    form = page.locator("#signin-form")
    form.get_by_label("Email").fill(other.record.email)
    form.get_by_label("Password").fill("incorrect-password")
    with page.expect_response("**/auth/login") as failed:
        form.get_by_role("button", name="Sign in", exact=True).click()
    assert failed.value.status == 401
    expect(page.locator("#signin-errors")).to_contain_text("sign in")
    assert page.evaluate("sessionStorage.getItem('food4thought.customer.token')") == original_token
    submit_login(page, other, "#signin-form")
    expect(page.locator("#profile-email")).to_have_text(other.record.email)
    assert page.evaluate("sessionStorage.getItem('food4thought.customer.token')") != original_token
    expect(page).to_have_url(f"{live_server}/app/account.html")
    page.reload()
    expect(page.locator("#profile-email")).to_have_text(other.record.email)

    page.goto(f"{live_server}/app/staff-sign-in.html")
    submit_login(page, manager, "#staff-signin-form")
    expect(page).to_have_url(f"{live_server}/app/edit-restaurant.html?id=restaurant-001")
    assert page.evaluate("sessionStorage.getItem('food4thought.customer.token')") is None

    nav = page.get_by_role("navigation", name="Main navigation")
    nav.get_by_role("link", name="Switch account").click()
    submit_login(page, customer, "#signin-form")
    expect(page.locator("#profile-email")).to_have_text(customer.record.email)
    expect(nav.get_by_text("Customer", exact=True)).to_be_visible()
    assert page.evaluate("sessionStorage.getItem('food4thought.staff.token')") is None
    page.go_back()
    expect(nav.get_by_text("Restaurant manager", exact=True)).to_have_count(0)
    expect(page.get_by_role("button", name="Save changes")).to_be_disabled()
    assert page.page_errors == []


@pytest.mark.parametrize("destination", ["account.html", "index.html", "create-restaurant.html"])
def test_legacy_tab_with_both_logins_requires_fresh_signin(
    page, live_server, auth_accounts, destination
):
    # Recreate the old frontend storage layout with real tokens, in its original
    # administrator-then-customer sign-in order. No timestamps were stored.
    admin = auth_accounts.accounts["administrator"]
    customer = auth_accounts.accounts["customer_a"]
    staff_login = page.request.post(f"{live_server}/auth/login", data={
        "email": admin.record.email, "password": admin.password,
    })
    assert staff_login.status == 200
    page.goto(f"{live_server}/app/account.html")
    submit_login(page, customer, "#signin-form")
    expect(page.locator("#profile-email")).to_have_text(customer.record.email)
    page.evaluate("""token => {
        sessionStorage.setItem("food4thought.staff.token", token);
        sessionStorage.setItem("food4thought.staff.role", "administrator");
        sessionStorage.setItem("food4thought.staff.restaurantIds", "[]");
    }""", staff_login.json()["access_token"])

    if destination == "account.html":
        page.reload()
    else:
        page.goto(f"{live_server}/app/{destination}")
    expect(page.locator("#signin-form")).to_be_visible()
    expect(page.locator("#session-status")).to_contain_text("Sign in again to choose your account")
    expect(page.locator("#signed-in")).to_be_hidden()
    nav = page.get_by_role("navigation", name="Main navigation")
    expect(nav.get_by_text("Administrator", exact=True)).to_have_count(0)
    expect(nav.get_by_role("link", name="Create restaurant")).to_have_count(0)
    for key in ("customer.token", "staff.token", "staff.role", "staff.restaurantIds"):
        assert page.evaluate("key => sessionStorage.getItem(`food4thought.${key}`)", key) is None

    submit_login(page, customer, "#signin-form")
    expect(page.locator("#profile-email")).to_have_text(customer.record.email)
    expect(nav.get_by_text("Customer", exact=True)).to_be_visible()
    assert page.evaluate("sessionStorage.getItem('food4thought.staff.token')") is None
    assert page.page_errors == []


def test_unassigned_manager_has_a_read_only_destination(page, live_server, auth_accounts):
    path = auth_accounts.paths["staff"]
    staff = json.loads(path.read_bytes())
    for account in staff:
        if account["role"] == "restaurant_user":
            account["restaurant_ids"] = []
    path.write_text(json.dumps(staff), encoding="utf-8")

    page.goto(f"{live_server}/app/account.html")
    submit_login(page, auth_accounts.accounts["restaurant_user"], "#signin-form")
    expect(page).to_have_url(f"{live_server}/app/edit-restaurant.html")
    expect(page.locator("#edit-access")).to_contain_text("No restaurant is assigned")
    expect(page.get_by_role("button", name="Save changes")).to_be_disabled()


def test_demo_and_manual_sign_in_use_the_authenticated_assignment(page, live_server, auth_accounts):
    manager = auth_accounts.accounts["restaurant_user"]
    page.route("**/demo-accounts", lambda route: route.fulfill(json={
        "restaurant_user": {
            "email": manager.record.email,
            "password": manager.password,
            "restaurant_id": "restaurant-002",
        },
    }))
    page.goto(f"{live_server}/app/account.html")
    page.locator('[data-demo-role="restaurant_user"]').click()
    with page.expect_response("**/auth/login") as login:
        page.locator("#signin-form").get_by_role("button", name="Sign in", exact=True).click()
    assert login.value.status == 200
    expect(page).to_have_url(f"{live_server}/app/edit-restaurant.html?id=restaurant-001")


@pytest.mark.parametrize("role", ["signed_out", "customer_a", "restaurant_user", "administrator"])
@pytest.mark.parametrize("width", [1280, 375])
def test_header_groups_keep_account_actions_last(page, live_server, auth_accounts, role, width):
    page.set_viewport_size({"width": width, "height": 800})
    page.goto(f"{live_server}/app/account.html")
    if role != "signed_out":
        submit_login(page, auth_accounts.accounts[role], "#signin-form")
        if role == "customer_a":
            expect(page.locator("#profile-email")).to_be_visible()
        else:
            expect(page.get_by_role("navigation").locator(".session-role")).to_be_visible()
    page.goto(f"{live_server}/app/index.html")
    nav = page.get_by_role("navigation", name="Main navigation")
    primary = nav.locator(".nav-primary")
    utilities = nav.locator(".nav-utilities")
    expect(primary.get_by_role("link").first).to_have_text("Browse restaurants")
    if role in ("signed_out", "customer_a"):
        expect(primary.get_by_role("link")).to_have_text(["Browse restaurants", "My orders"])
        expect(utilities.get_by_role("link")).to_have_text(["Staff sign in", "My account", "My cart"])
        expect(nav.locator(".nav-account").get_by_role("link")).to_have_text("My account")
        if role == "customer_a":
            expect(nav.locator(".nav-account .session-role")).to_have_text("Customer")
        else:
            expect(nav.locator(".session-role")).to_have_count(0)
    else:
        expected = ["Browse restaurants", "Create restaurant", "Reports"] if role == "administrator" else [
            "Browse restaurants", "Manage restaurant"]
        expect(primary.get_by_role("link")).to_have_text(expected)
        expect(utilities.get_by_role("link")).to_have_text(["Switch account"])
        expect(utilities.get_by_role("button", name="Sign out")).to_be_visible()
        expect(utilities.locator(".nav-account .session-role")).to_have_text(
            "Administrator" if role == "administrator" else "Restaurant manager")
        expect(nav.get_by_role("link", name="My cart")).to_have_count(0)
    expect(primary.locator('[aria-current="page"]')).to_have_text("Browse restaurants")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert nav.evaluate("""node => {
        const primary = node.querySelector('.nav-primary').getBoundingClientRect();
        const utilities = node.querySelector('.nav-utilities').getBoundingClientRect();
        return utilities.top >= primary.bottom - 1 || utilities.left >= primary.right - 1;
    }""")
    assert page.page_errors == []
