"""Drive the actual staff queue against isolated storage, including recovery and access."""
import json
import os

import pytest

if os.environ.get("REQUIRE_BROWSER_TESTS") != "1":
    pytest.importorskip("playwright.sync_api")

from playwright.sync_api import expect

from tests.browser.test_menu_editor_browser import sign_in
from tests.browser.test_my_orders_browser import _order

PAGE = "/app/staff-orders.html?id=restaurant-001"
API = "/restaurants/restaurant-001/orders"


def seed(paths, *orders):
    paths["orders"].write_text(json.dumps(list(orders)), encoding="utf-8")


def open_queue(page, live_server, auth_accounts):
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    page.get_by_role("link", name="Manage orders").click()
    expect(page).to_have_url(live_server + PAGE)
    expect(page.locator("#staff-order-queue")).to_be_visible()


def row(page, order_id):
    return page.locator(f'.staff-order-card[data-order-id="{order_id}"]')


def stored(paths, order_id):
    return next(o for o in json.loads(paths["orders"].read_text()) if o["id"] == order_id)


def test_staff_full_workflow_and_cancel(page, browser, live_server, auth_accounts, m2_store_paths):
    foreign = _order("foreign", "ready")
    foreign["restaurant_id"] = "restaurant-002"
    seed(m2_store_paths, _order("fulfill", "pending"), _order("cancel", "pending"), foreign)
    open_queue(page, live_server, auth_accounts)
    order = row(page, "fulfill")
    expect(row(page, "foreign")).to_have_count(0)
    expect(order.get_by_role("button", name="Create delivery")).to_have_count(0)
    for button, status, label in (
        ("Confirm order", "confirmed", "Confirmed"),
        ("Start preparing", "preparing", "Preparing"),
        ("Mark ready", "ready", "Ready"),
    ):
        order.get_by_role("button", name=button).click()
        expect(order.locator(".order-status")).to_have_text(label)
        assert stored(m2_store_paths, "fulfill")["status"] == status
    expect(order.get_by_role("button", name="Cancel order")).to_have_count(0)
    order.get_by_role("button", name="Create delivery").click()
    expect(order.locator(".staff-delivery-status")).to_have_text("Delivery: Pending")
    expect(order.get_by_role("button", name="Assign driver")).to_be_disabled()
    expect(order.get_by_role("button", name="Mark picked up")).to_have_count(0)
    order.get_by_role("combobox").select_option("driver-001")
    order.get_by_role("button", name="Assign driver").click()
    expect(order).to_contain_text("Driver: Sam Patel")
    order.get_by_role("button", name="Mark picked up").click()
    expect(order.locator(".order-status")).to_have_text("Picked Up")
    assert stored(m2_store_paths, "fulfill")["delivery"]["status"] == "en_route"

    with browser.new_context() as context:
        customer = context.new_page()
        sign_in(customer, live_server, auth_accounts.accounts["customer_a"], staff=False)
        customer.goto(live_server + "/app/orders.html#/orders/fulfill")
        expect(customer.locator("#detail-status")).to_have_text("Out for delivery")
        order.get_by_role("button", name="Mark delivered").click()
        expect(page.locator("#staff-past-orders").locator('[data-order-id="fulfill"]')).to_be_visible()
        expect(order.locator(".order-status")).to_have_text("Delivered")
        customer.reload()
        expect(customer.locator("#detail-status")).to_have_text("Delivered")
        expect(customer.locator("#detail-total")).to_have_text("$25.00")
    expect(page.locator("#staff-orders-feedback")).to_have_text("Order fulfill updated. Saved orders refreshed.")
    completed = stored(m2_store_paths, "fulfill")
    assert completed["delivery"]["status"] == "delivered"
    assert completed["delivery"]["driver"]["id"] == "driver-001"
    assert completed["total"] == "25.00"
    expect(order.get_by_role("button")).to_have_count(0)
    page.once("dialog", lambda dialog: dialog.dismiss())
    row(page, "cancel").get_by_role("button", name="Cancel order").click()
    assert stored(m2_store_paths, "cancel")["status"] == "pending"
    page.once("dialog", lambda dialog: dialog.accept())
    row(page, "cancel").get_by_role("button", name="Cancel order").click()
    expect(page.locator("#staff-past-orders").locator('[data-order-id="cancel"]')).to_be_visible()
    assert stored(m2_store_paths, "cancel")["status"] == "cancelled"
    expect(page.locator("#staff-active-empty")).to_have_text("No active orders.")
    page.reload()
    expect(row(page, "fulfill").locator(".order-status")).to_have_text("Delivered")
    assert page.page_errors == []


def test_stale_cancel_conflict_refreshes_queue(page, live_server, auth_accounts, m2_store_paths):
    seed(m2_store_paths, _order("stale", "confirmed"))
    open_queue(page, live_server, auth_accounts)
    token = page.evaluate("sessionStorage.getItem('food4thought.staff.token')")
    response = page.request.patch(live_server + API + "/stale/status",
                                  headers={"Authorization": f"Bearer {token}"},
                                  data={"status": "preparing"})
    assert response.status == 200
    page.once("dialog", lambda dialog: dialog.accept())
    with page.expect_response(lambda r: r.request.method == "PATCH" and r.url.endswith("/stale/status")) as attempt:
        row(page, "stale").get_by_role("button", name="Cancel order").click()
    assert attempt.value.status == 409
    expect(row(page, "stale").locator(".order-status")).to_have_text("Preparing")
    expect(row(page, "stale").get_by_role("button", name="Cancel order")).to_have_count(0)
    expect(page.locator("#staff-orders-feedback")).to_contain_text("check the current status")
    assert stored(m2_store_paths, "stale")["status"] == "preparing"


def test_uncertain_write_and_failed_refresh_never_restore_stale_actions(
    page, live_server, auth_accounts, m2_store_paths
):
    seed(m2_store_paths, _order("uncertain", "ready"))
    open_queue(page, live_server, auth_accounts)
    writes = []

    def lose_delivery(route):
        writes.append(route.request.method)
        assert route.fetch().status == 201
        route.fulfill(status=504, body="Gateway Timeout")

    page.route("**/orders/uncertain/delivery", lose_delivery, times=1)
    page.route("**/restaurants/restaurant-001/orders",
               lambda route: route.fulfill(status=503, body="Unavailable"), times=1)
    row(page, "uncertain").get_by_role("button", name="Create delivery").click()
    expect(page.locator("#staff-orders-feedback")).to_contain_text("Could not confirm")
    expect(page.locator("#staff-orders-load")).to_contain_text("Could not load orders")
    expect(row(page, "uncertain")).to_have_count(0)
    expect(page.get_by_role("button", name="Refresh orders")).to_be_enabled()
    page.get_by_role("button", name="Refresh orders").click()
    expect(row(page, "uncertain").locator(".staff-delivery-status")).to_have_text("Delivery: Pending")
    expect(row(page, "uncertain").get_by_role("button", name="Create delivery")).to_have_count(0)
    assert writes == ["POST"]
    assert stored(m2_store_paths, "uncertain")["delivery"]["status"] == "pending"


def test_revoked_assignment_clears_order_data(page, live_server, auth_accounts, m2_store_paths):
    seed(m2_store_paths, _order("protected", "pending"))
    open_queue(page, live_server, auth_accounts)
    expect(row(page, "protected")).to_contain_text("7 Saved Address Lane")
    staff_path = m2_store_paths["staff"]
    records = json.loads(staff_path.read_text())
    next(r for r in records if r["role"] == "restaurant_user")["restaurant_ids"] = []
    staff_path.write_text(json.dumps(records), encoding="utf-8")
    with page.expect_response(lambda r: r.request.method == "PATCH" and r.url.endswith("/protected/status")) as denied:
        row(page, "protected").get_by_role("button", name="Confirm order").click()
    assert denied.value.status == 403
    expect(page.locator("#staff-orders-access")).to_contain_text("Operation not permitted")
    expect(page.locator("#staff-order-queue")).to_be_hidden()
    expect(row(page, "protected")).to_have_count(0)
    assert stored(m2_store_paths, "protected")["status"] == "pending"


@pytest.mark.parametrize("role", ["signed_out", "customer_a", "administrator", "restaurant_user"])
def test_wrong_scope_or_role_cannot_read_queue(page, live_server, auth_accounts, m2_store_paths, role):
    seed(m2_store_paths, _order("protected", "pending"))
    if role != "signed_out":
        sign_in(page, live_server, auth_accounts.accounts[role], staff=role != "customer_a")
    requests = []
    page.on("request", lambda request: requests.append(request.url) if "/restaurants/" in request.url and request.url.endswith("/orders") else None)
    target = PAGE.replace("restaurant-001", "restaurant-002") if role == "restaurant_user" else PAGE
    page.goto(live_server + target)
    expect(page.locator("#staff-orders-access")).to_contain_text("Sign in as a manager assigned")
    expect(page.locator("#staff-order-queue")).to_be_hidden()
    expect(row(page, "protected")).to_have_count(0)
    assert requests == []
    assert page.page_errors == []


def test_driver_roster_failure_preserves_other_actions(page, live_server, auth_accounts, m2_store_paths):
    delivery = _order("dispatch", "ready")
    delivery["delivery"] = {"id": "delivery-dispatch", "status": "pending"}
    seed(m2_store_paths, delivery, _order("other", "pending"))
    page.route("**/restaurants/restaurant-001/drivers",
               lambda route: route.fulfill(status=503, body="Unavailable"), times=1)
    open_queue(page, live_server, auth_accounts)
    expect(row(page, "dispatch")).to_contain_text("Could not load drivers")
    expect(row(page, "dispatch").get_by_role("button", name="Assign driver")).to_have_count(0)
    expect(row(page, "other").get_by_role("button", name="Confirm order")).to_be_enabled()
    page.get_by_role("button", name="Refresh orders").click()
    expect(row(page, "dispatch").get_by_role("combobox")).to_be_visible()
    expect(row(page, "dispatch").get_by_role("button", name="Assign driver")).to_be_disabled()


def test_successful_write_with_failed_reload_requires_refresh(page, live_server, auth_accounts, m2_store_paths):
    seed(m2_store_paths, _order("saved", "pending"))
    open_queue(page, live_server, auth_accounts)
    page.route("**/restaurants/restaurant-001/orders",
               lambda route: route.fulfill(status=503, body="Unavailable"), times=1)
    row(page, "saved").get_by_role("button", name="Confirm order").click()
    expect(page.locator("#staff-orders-feedback")).to_contain_text("Update accepted, but the saved orders could not be loaded")
    expect(page.locator("#staff-order-queue")).to_be_hidden()
    assert stored(m2_store_paths, "saved")["status"] == "confirmed"
    page.get_by_role("button", name="Refresh orders").click()
    expect(row(page, "saved").locator(".order-status")).to_have_text("Confirmed")
    expect(row(page, "saved").get_by_role("button", name="Confirm order")).to_have_count(0)

    expect(page.locator("#staff-orders-feedback")).to_be_empty()


@pytest.mark.parametrize("reply", ["html", "wrong_order", "wrong_status", "contradictory_read"])
def test_unconfirmed_or_contradictory_success_refreshes_without_false_success(
    page, live_server, auth_accounts, m2_store_paths, reply
):
    original = _order("unchanged", "pending")
    seed(m2_store_paths, original)
    open_queue(page, live_server, auth_accounts)
    writes = []

    def fake_success(route):
        assert route.request.method == "PATCH"
        writes.append(route.request.method)
        if reply == "html":
            route.fulfill(status=200, content_type="text/html", body="<html>OK</html>")
        else:
            body = {**original, "delivery_status": None, "driver_name": None}
            if reply != "wrong_status":
                body["status"] = "confirmed"
            if reply == "wrong_order":
                body["id"] = "another-order"
            route.fulfill(status=200, json=body)

    page.route("**/orders/unchanged/status", fake_success, times=1)
    row(page, "unchanged").get_by_role("button", name="Confirm order").click()
    feedback = page.locator("#staff-orders-feedback")
    expect(feedback).to_contain_text("refreshed order differs" if reply == "contradictory_read" else "Could not confirm")
    expect(feedback).not_to_have_class("status success")
    expect(row(page, "unchanged").locator(".order-status")).to_have_text("Pending")
    expect(row(page, "unchanged").get_by_role("button", name="Confirm order")).to_be_enabled()
    assert stored(m2_store_paths, "unchanged") == original
    assert writes == ["PATCH"]


@pytest.mark.parametrize("reply", ["wrong_order", "wrong_driver", "wrong_pair"])
def test_invalid_delivery_assignment_success_is_unconfirmed(
    page, live_server, auth_accounts, m2_store_paths, reply
):
    original = _order("dispatch", "ready")
    original["delivery"] = {"id": "delivery-dispatch", "status": "pending"}
    seed(m2_store_paths, original)
    open_queue(page, live_server, auth_accounts)
    body = {"id": "delivery-dispatch", "order_id": "dispatch", "status": "driver_assigned",
            "driver": {"id": "driver-001", "name": "Sam Patel"}, "order_status": "ready"}
    if reply == "wrong_order":
        body["order_id"] = "another-order"
    elif reply == "wrong_driver":
        body["driver"] = {"id": "driver-002", "name": "Alex Chen"}
    else:
        body["order_status"] = "delivered"
    page.route("**/orders/dispatch/delivery/driver", lambda route: route.fulfill(status=200, json=body), times=1)
    row(page, "dispatch").get_by_role("combobox").select_option("driver-001")
    row(page, "dispatch").get_by_role("button", name="Assign driver").click()
    expect(page.locator("#staff-orders-feedback")).to_contain_text("Could not confirm")
    expect(row(page, "dispatch").locator(".staff-delivery-status")).to_have_text("Delivery: Pending")
    expect(row(page, "dispatch").get_by_role("button", name="Mark picked up")).to_have_count(0)
    expect(row(page, "dispatch").get_by_role("combobox")).to_be_visible()
    assert stored(m2_store_paths, "dispatch") == original


def test_manage_orders_link_survives_unreadable_catalog(
    page, live_server, auth_accounts, m2_store_paths
):
    seed(m2_store_paths, _order("saved", "pending"))
    m2_store_paths["restaurants"].write_text("invalid JSON", encoding="utf-8")
    sign_in(page, live_server, auth_accounts.accounts["restaurant_user"], staff=True)
    expect(page.locator("#edit-errors")).to_contain_text("Could not load restaurant")
    expect(page.get_by_role("button", name="Save changes")).to_be_disabled()
    expect(page.get_by_label("Name", exact=True)).to_be_disabled()
    link = page.get_by_role("link", name="Manage orders")
    expect(link).to_be_visible()
    link.click()
    expect(page).to_have_url(live_server + PAGE)
    row(page, "saved").get_by_role("button", name="Confirm order").click()
    expect(row(page, "saved").locator(".order-status")).to_have_text("Confirmed")
    assert stored(m2_store_paths, "saved")["status"] == "confirmed"


def test_keyboard_focus_remains_on_changed_order(page, live_server, auth_accounts, m2_store_paths):
    seed(m2_store_paths, *(_order(f"order-{i}", "pending") for i in range(1, 6)),
         _order("finish", "picked_up"))
    open_queue(page, live_server, auth_accounts)
    fifth = row(page, "order-5")
    confirm = fifth.get_by_role("button", name="Confirm order")
    confirm.focus()
    page.keyboard.press("Enter")
    expect(fifth.get_by_role("button", name="Start preparing")).to_be_focused()
    page.keyboard.press("Tab")
    expect(fifth.get_by_role("button", name="Cancel order")).to_be_focused()
    assert stored(m2_store_paths, "order-1")["status"] == "pending"
    assert stored(m2_store_paths, "order-5")["status"] == "confirmed"

    finish = row(page, "finish")
    finish.get_by_role("button", name="Mark delivered").focus()
    page.keyboard.press("Enter")
    expect(page.locator("#staff-past-orders").locator('[data-order-id="finish"] h3')).to_be_focused()
    assert stored(m2_store_paths, "finish")["status"] == "delivered"
    assert page.page_errors == []


@pytest.mark.parametrize("starting_status,first_action,first_status,next_action,next_status", [
    ("ready", "Mark picked up", "picked_up", "Mark delivered", "delivered"),
    ("pending", "Confirm order", "confirmed", "Start preparing", "preparing"),
])
def test_held_enter_requires_release_before_next_fulfillment_action(
    page, live_server, auth_accounts, m2_store_paths,
    starting_status, first_action, first_status, next_action, next_status,
):
    order = _order("held-key", starting_status)
    if starting_status == "ready":
        order["delivery"] = {"id": "delivery-held-key", "status": "driver_assigned",
                             "driver": {"id": "driver-001", "name": "Sam Patel"}}
    seed(m2_store_paths, order)
    open_queue(page, live_server, auth_accounts)
    card = row(page, "held-key")
    # Observe native activation as well as persisted state. A repeated key must
    # not even click the replacement button, regardless of request timing.
    page.evaluate("""() => {
        window.fulfillmentClicks = [];
        document.addEventListener("click", event => {
            const button = event.target.closest(".staff-order-card button");
            if (button) window.fulfillmentClicks.push(button.textContent);
        }, true);
    }""")
    card.get_by_role("button", name=first_action, exact=True).focus()
    page.keyboard.down("Enter")
    try:
        expect(card.get_by_role("button", name=next_action, exact=True)).to_be_focused()
        assert stored(m2_store_paths, "held-key")["status"] == first_status
        # Playwright emits repeat=true for subsequent down calls without keyup.
        for _ in range(3):
            page.keyboard.down("Enter")
        assert page.evaluate("window.fulfillmentClicks") == [first_action]
        saved = stored(m2_store_paths, "held-key")
        assert saved["status"] == first_status
        if starting_status == "ready":
            assert saved["delivery"]["status"] == "en_route"
    finally:
        page.keyboard.up("Enter")

    expect(card.get_by_role("button", name=next_action, exact=True)).to_be_focused()
    page.keyboard.press("Enter")
    expect(card.locator(".order-status")).to_have_text(
        "Delivered" if next_status == "delivered" else "Preparing")
    assert page.evaluate("window.fulfillmentClicks") == [first_action, next_action]
    saved = stored(m2_store_paths, "held-key")
    assert saved["status"] == next_status
    if starting_status == "ready":
        assert saved["delivery"]["status"] == "delivered"
    assert page.page_errors == []
