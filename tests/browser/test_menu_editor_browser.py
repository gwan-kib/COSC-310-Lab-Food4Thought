"""Exercise the assigned manager's menu editor and the prices customers see, including recovery from uncertain or stale writes.
Chromium drives the real staff and customer screens against per-test JSON stores.
"""

import json
import os

import pytest

if os.environ.get("REQUIRE_BROWSER_TESTS") != "1":
    pytest.importorskip("playwright.sync_api")

from playwright.sync_api import expect


EDITOR = "/app/edit-restaurant.html?id=restaurant-001"
MENU = "/app/#/restaurants/restaurant-001"


def sign_in(page, live_server, account, *, staff):
    path = "staff-sign-in.html" if staff else "account.html"
    page.goto(f"{live_server}/app/{path}")
    form = page.locator("#staff-signin-form" if staff else "#signin-form")
    form.get_by_label("Email").fill(account.record.email)
    form.get_by_label("Password").fill(account.password)
    form.get_by_role("button", name="Sign in").click()
    if staff:
        destination = "/app/create-restaurant.html" if account.record.role == "administrator" else EDITOR
        page.wait_for_url(live_server + destination)
    else:
        expect(page.locator("#profile-email")).to_have_text(account.record.email)


def open_item_form(page, button):
    action = page.get_by_role("button", name=button, exact=True)
    expect(action).to_be_visible()
    action.click()
    return page.get_by_role("dialog")


def add_to_cart(customer, live_server):
    customer.goto(live_server + MENU)
    customer.get_by_role("button", name="Add Tomato soup to cart").click()
    expect(customer.locator("#menu-status")).to_contain_text("Added Tomato soup")
    customer.get_by_role("link", name="My cart").click()
    expect(customer.locator("#cart-total")).to_have_text("$6.00")


def test_manager_edit_reprices_open_cart_and_keeps_earlier_receipt(
    page, browser, live_server, auth_accounts, m2_store_paths
):
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    form = open_item_form(page, "Add menu item")
    form.get_by_label("Item name").fill(" Tomato soup ")
    form.get_by_label("Item description").fill("With basil")
    form.get_by_label("Price").fill("6")
    form.get_by_role("button", name="Save item").click()
    row = page.locator("#management-menu li").filter(has_text="Tomato soup")
    expect(row).to_contain_text("$6.00")

    with browser.new_context() as context:
        customer = context.new_page()
        sign_in(customer, live_server, auth_accounts.accounts["customer_a"], staff=False)
        add_to_cart(customer, live_server)
        customer.get_by_role("button", name="Place order").click()
        expect(customer.locator("#order-total")).to_have_text("$6.00")
        earlier_id = customer.locator("#order-id").inner_text()
        customer.get_by_role("link", name="View order").click()
        expect(customer.locator("#detail-order-id")).to_have_text(earlier_id)
        earlier_url = customer.url
        add_to_cart(customer, live_server)

        nav = page.get_by_role("navigation", name="Main navigation")
        nav.get_by_role("link", name="Browse restaurants").click()
        page.get_by_role("button", name="Cedar Bowl, Japanese").click()
        expect(page.locator("#menu-list li").filter(has_text="Tomato soup")).to_contain_text("$6.00")
        nav.get_by_role("link", name="Manage restaurant", exact=True).click()
        expect(page).to_have_url(live_server + EDITOR)

        form = open_item_form(page, "Edit Tomato soup")
        expect(form.get_by_label("Item name")).to_have_value("Tomato soup")
        form.get_by_label("Item description").fill("With roasted garlic")
        form.get_by_label("Price").fill("7.5")
        with page.expect_response(lambda r: r.request.method == "PATCH") as edited:
            form.get_by_role("button", name="Save item").click()
        assert edited.value.request.post_data_json == {"price": "7.5", "description": "With roasted garlic"}
        expect(row).to_contain_text("$7.50")
        expect(row).to_contain_text("With roasted garlic")
        customer.get_by_role("button", name="Refresh cart").click()
        expect(customer.get_by_text("Total changed from $6.00 to $7.50.")).to_be_visible()
        expect(customer.locator("#cart-total")).to_have_text("$7.50")
        customer.get_by_role("button", name="Place order").click()
        expect(customer.locator("#order-total")).to_have_text("$7.50")
        assert customer.locator("#order-id").inner_text() != earlier_id
        customer.goto(live_server + MENU)
        menu_row = customer.locator("#menu-list li").filter(has_text="Tomato soup")
        expect(menu_row).to_contain_text("$7.50")
        expect(menu_row).to_contain_text("With roasted garlic")
        customer.goto(earlier_url)
        expect(customer.locator("#detail-order-id")).to_have_text(earlier_id)
        expect(customer.locator("#detail-items li")).to_have_text("Tomato soup × 1 — $6.00")
        expect(customer.locator("#detail-total")).to_have_text("$6.00")


def test_rejected_item_draft_can_be_corrected_before_save(page, live_server, auth_accounts):
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    form = open_item_form(page, "Add menu item")
    form.get_by_label("Item name").fill("   ")
    form.get_by_label("Item description").fill("Dessert")
    form.get_by_label("Price").fill("3.25")
    form.get_by_label("Available to order").uncheck()
    form.get_by_role("button", name="Save item").click()
    expect(form.get_by_role("alert")).to_contain_text("name", ignore_case=True)
    expect(form.get_by_label("Item description")).to_have_value("Dessert")
    expect(form.get_by_label("Price")).to_have_value("3.25")
    expect(form.get_by_label("Available to order")).not_to_be_checked()
    form.get_by_label("Item name").fill("Pear tart")
    form.get_by_role("button", name="Save item").click()
    expect(page.get_by_role("button", name="Mark available for Pear tart")).to_be_visible()


def test_revoked_assignment_preserves_draft_and_blocks_retry(
    page, live_server, auth_accounts, isolated_restaurants_path
):
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    form = open_item_form(page, "Edit Vegetable bowl")
    form.get_by_label("Price").fill("13.50")
    before = isolated_restaurants_path.read_bytes()
    staff_path = auth_accounts.paths["staff"]
    records = json.loads(staff_path.read_text())
    next(r for r in records if r["role"] == "restaurant_user")["restaurant_ids"] = []
    staff_path.write_text(json.dumps(records), encoding="utf-8")
    with page.expect_response(lambda r: r.request.method == "PATCH") as denied:
        form.get_by_role("button", name="Save item").click()
    assert denied.value.status == 403
    expect(form.get_by_role("alert")).to_contain_text("assigned")
    expect(form.get_by_label("Price")).to_have_value("13.50")
    expect(form.get_by_role("button", name="Save item")).to_be_disabled()
    form.get_by_role("button", name="Close").click()
    expect(page.get_by_role("button", name="Add menu item")).to_have_count(0)
    assert isolated_restaurants_path.read_bytes() == before


@pytest.mark.parametrize("role", [None, "customer_a", "administrator", "restaurant_user"])
def test_restricted_editor_has_no_item_write_controls(page, live_server, auth_accounts, role):
    if role:
        sign_in(page, live_server, auth_accounts.accounts[role], staff=role != "customer_a")
    editor = EDITOR.replace("001", "002") if role == "restaurant_user" else EDITOR
    page.goto(live_server + editor)
    menu = page.locator("#menu-management")
    expect(menu.locator("li")).to_have_count(2)
    expect(menu.get_by_role("button")).to_have_count(0)


def test_gateway_timeout_after_create_keeps_draft_and_prevents_duplicate_submit(
    page, live_server, auth_accounts
):
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    form = open_item_form(page, "Add menu item")
    form.get_by_label("Item name").fill("Lentil soup")
    form.get_by_label("Item description").fill("With lemon")
    form.get_by_label("Price").fill("5")

    creates = []

    def timeout_after_save(route):
        creates.append(route.request.method)
        assert route.fetch().status == 201
        route.fulfill(status=504, body="Gateway Timeout")

    page.route("**/menu/items", timeout_after_save)
    form.get_by_role("button", name="Save item").click()
    expect(form.get_by_role("alert")).to_contain_text("reload", ignore_case=True)
    expect(form.get_by_role("button", name="Save item")).to_be_disabled()
    expect(form.get_by_label("Item description")).to_have_value("With lemon")
    form.get_by_role("button", name="Close").click()
    add = page.get_by_role("button", name="Add menu item")
    # A pointer click on the disabled native button must leave the dialog closed.
    add.click(force=True)
    expect(form).to_be_hidden()
    expect(add).to_be_disabled()
    recovery = page.locator("#menu-recovery")
    expect(recovery).to_be_visible()
    expect(recovery).to_contain_text("reload", ignore_case=True)
    assert creates == ["POST"]
    page.route("**/restaurants/restaurant-001/menu", lambda r: r.fulfill(status=503), times=1)
    page.reload()
    expect(page.locator("#availability-feedback")).to_contain_text("Could not load")
    expect(add).to_be_hidden()
    page.reload()
    expect(page.get_by_role("button", name="Edit Lentil soup")).to_have_count(1)
    expect(add).to_be_enabled()
    assert creates == ["POST"]


def test_uncertain_edit_requires_fresh_menu_before_editing_same_item(page, live_server, auth_accounts):
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    form = open_item_form(page, "Edit Vegetable bowl")
    form.get_by_label("Price").fill("7.25")

    def lose_saved_edit(route):
        assert route.fetch().status == 200
        route.abort()

    page.route("**/menu/items/item-001", lose_saved_edit, times=1)
    form.get_by_role("button", name="Save item").click()
    expect(form.get_by_role("alert")).to_contain_text("reload", ignore_case=True)
    form.get_by_role("button", name="Close").click()
    row = page.locator("#management-menu li").filter(has_text="Vegetable bowl")
    expect(row.get_by_role("button", name="Edit Vegetable bowl")).to_be_disabled()
    expect(row.get_by_role("button", name="Mark unavailable for Vegetable bowl")).to_be_disabled()
    expect(row.get_by_role("button", name="Remove Vegetable bowl")).to_be_disabled()
    expect(page.get_by_role("button", name="Edit Chicken udon")).to_be_enabled()
    page.reload()
    form = open_item_form(page, "Edit Vegetable bowl")
    expect(form.get_by_label("Price")).to_have_value("7.25")


def test_delayed_create_after_denial_appends_read_only_item(page, live_server, auth_accounts):
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    availability = []
    creates = []
    page.route("**/menu/items/item-001", lambda route: availability.append(route))

    page.route("**/menu/items", lambda route: creates.append(route))
    page.get_by_role("button", name="Mark unavailable for Vegetable bowl").click()
    form = open_item_form(page, "Add menu item")
    form.get_by_label("Item name").fill("Miso soup")
    form.get_by_label("Item description").fill("With tofu")
    form.get_by_label("Price").fill("4")
    with page.expect_request("**/menu/items"):
        form.get_by_role("button", name="Save item").click()
    expect(form.get_by_role("button", name="Close")).to_be_disabled()
    create = creates[0]
    response = create.fetch()
    assert response.status == 201
    availability[0].fulfill(status=403, json={"detail": "Operation not permitted"})
    expect(form.get_by_role("alert")).to_contain_text("assigned")
    create.fulfill(response=response)
    expect(form).to_be_hidden()
    row = page.locator("#management-menu li").filter(has_text="Miso soup")
    expect(row).to_contain_text("$4.00")
    expect(page.locator("#menu-management").get_by_role("button")).to_have_count(0)


def test_availability_save_refreshes_other_fields_changed_since_loading(
    page, live_server, auth_accounts
):
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    toggle = page.get_by_role("button", name="Mark unavailable for Vegetable bowl")
    expect(toggle).to_be_visible()
    second = page.context.new_page()
    sign_in(second, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    form = open_item_form(second, "Edit Vegetable bowl")
    form.get_by_label("Item name").fill("Winter bowl")
    form.get_by_label("Price").fill("13.75")
    form.get_by_role("button", name="Save item").click()
    expect(second.get_by_role("button", name="Edit Winter bowl")).to_be_visible()
    toggle.click()
    row = page.locator("#management-menu li").filter(has_text="Winter bowl")
    expect(row).to_contain_text("$13.75")
    expect(row.get_by_role("button", name="Mark available for Winter bowl")).to_be_focused()
    form = open_item_form(page, "Edit Winter bowl")
    expect(form.get_by_label("Price")).to_have_value("13.75")


def test_denied_background_write_locks_open_draft_with_guidance(page, live_server, auth_accounts):
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    pending = []
    page.route("**/menu/items/item-001", lambda route: pending.append(route))
    page.get_by_role("button", name="Mark unavailable for Vegetable bowl").click()
    form = open_item_form(page, "Edit Chicken udon")
    form.get_by_label("Price").fill("9")
    assert len(pending) == 1
    pending[0].fulfill(status=403, json={"detail": "Operation not permitted"})
    expect(form.get_by_role("alert")).to_contain_text("assigned")
    expect(form.get_by_role("button", name="Save item")).to_be_disabled()
    expect(form.get_by_label("Price")).to_have_value("9")
    expect(form.get_by_role("button", name="Close")).to_be_enabled()


def test_manager_removes_item_from_editor_and_customer_menu(page, live_server, auth_accounts):
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    row = page.locator("#management-menu li").filter(has_text="Vegetable bowl")
    row.get_by_role("button", name="Mark unavailable for Vegetable bowl").click()
    expect(row.get_by_role("button", name="Mark available for Vegetable bowl")).to_be_visible()
    page.on("dialog", lambda dialog: dialog.accept())
    remove = row.get_by_role("button", name="Remove Vegetable bowl", exact=True)
    expect(remove).to_be_visible()
    remove.click()
    expect(row).to_have_count(0)
    page.reload()
    expect(page.get_by_role("button", name="Edit Chicken udon")).to_be_visible()
    expect(row).to_have_count(0)
    page.goto(live_server + MENU)
    expect(page.locator("#menu-list")).to_contain_text("Chicken udon")
    expect(page.locator("#menu-list")).not_to_contain_text("Vegetable bowl")


def test_lost_remove_response_locks_row_until_reload(page, live_server, auth_accounts):
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    page.on("dialog", lambda dialog: dialog.accept())

    def lose_saved_removal(route):
        assert route.fetch().status == 204
        route.abort()

    page.route("**/menu/items/item-001", lose_saved_removal, times=1)
    remove = page.get_by_role("button", name="Remove Vegetable bowl")
    remove.click()
    expect(remove).to_be_disabled()
    expect(page.locator("#menu-recovery")).to_be_visible()
    expect(page.locator("#menu-recovery")).to_contain_text("reload", ignore_case=True)
    page.reload()
    expect(page.get_by_role("button", name="Edit Chicken udon")).to_be_enabled()
    expect(remove).to_have_count(0)


def test_availability_gateway_timeout_locks_row_until_reload(page, live_server, auth_accounts):
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)

    def timeout_after_patch(route):
        assert route.request.method == "PATCH"
        assert route.fetch().status == 200
        route.fulfill(status=504, body="Gateway Timeout")

    page.route("**/menu/items/item-001", timeout_after_patch, times=1)
    toggle = page.get_by_role("button", name="Mark unavailable for Vegetable bowl")
    with page.expect_response(lambda r: r.request.method == "PATCH" and r.status == 504):
        toggle.click()
    expect(page.get_by_role("button", name="Edit Vegetable bowl")).to_be_disabled()
    expect(toggle).to_be_disabled()
    expect(page.get_by_role("button", name="Remove Vegetable bowl")).to_be_disabled()
    page.get_by_role("button", name="Mark unavailable for Chicken udon").click()
    expect(page.locator("#availability-feedback")).to_have_text("Availability saved.")
    expect(page.locator("#menu-recovery")).to_be_visible()
    expect(page.locator("#menu-recovery")).to_contain_text("reload", ignore_case=True)
    page.reload()
    expect(page.get_by_role("button", name="Mark available for Vegetable bowl")).to_be_enabled()
    expect(page.get_by_role("button", name="Remove Vegetable bowl")).to_be_enabled()
    expect(page.locator("#menu-recovery")).to_be_hidden()


def test_stale_remove_requires_fresh_menu_in_second_tab(page, live_server, auth_accounts):
    account = auth_accounts.accounts["restaurant_user"]
    sign_in(page, live_server, account, staff=True)
    second = page.context.new_page()
    sign_in(second, live_server, account, staff=True)
    remove = second.get_by_role("button", name="Remove Vegetable bowl")
    expect(remove).to_be_enabled()
    for tab in (page, second):
        tab.once("dialog", lambda dialog: dialog.accept())

    with page.expect_response(lambda r: r.request.method == "DELETE") as first_delete:
        page.get_by_role("button", name="Remove Vegetable bowl").click()
    assert first_delete.value.status == 204
    with second.expect_response(lambda r: r.request.method == "DELETE") as stale_delete:
        remove.click()
    assert stale_delete.value.status == 404
    expect(second.locator("#availability-feedback")).to_contain_text("Vegetable bowl is no longer on this menu")
    expect(remove).to_be_disabled()
    expect(second.get_by_role("button", name="Edit Vegetable bowl")).to_be_disabled()
    expect(second.get_by_role("button", name="Mark unavailable for Vegetable bowl")).to_be_disabled()
    expect(second.locator("#menu-recovery")).to_contain_text("reload", ignore_case=True)
    second.reload()
    expect(second.get_by_role("button", name="Edit Chicken udon")).to_be_enabled()
    expect(remove).to_have_count(0)
