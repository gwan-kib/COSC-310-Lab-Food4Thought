"""Exercise Food4Thought's My Orders page (#154) in Chromium against real isolated stores.
Customers reopen saved receipts from checkout and from navigation, see active and past
orders with their current status, and never see another customer's orders.
"""

import json
import os

import pytest

if os.environ.get("REQUIRE_BROWSER_TESTS") != "1":
    pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from playwright.sync_api import expect  # noqa: E402



def sign_in_customer(page, live_server, auth_accounts, key="customer_a"):
    account = auth_accounts.accounts[key]
    page.goto(f"{live_server}/app/account.html")
    page.locator("#signin-form").get_by_label("Email").fill(account.record.email)
    page.locator("#signin-form").get_by_label("Password").fill(account.password)
    page.locator("#signin-form").get_by_role("button", name="Sign in").click()
    expect(page.locator("#profile-email")).to_have_text(account.record.email)


def add_bowl(page, live_server):
    page.goto(f"{live_server}/app/#/restaurants/restaurant-001")
    expect(page.locator("#menu-list li")).to_have_count(2)
    page.get_by_role("button", name="Add Vegetable bowl to cart").click()
    expect(page.locator("#menu-status")).to_contain_text("Added Vegetable bowl")


def _order(order_id, status, customer_id="customer-001", name="Cedar Bowl", item="Vegetable bowl"):
    record = {"id": order_id, "customer_id": customer_id, "restaurant_id": "restaurant-001",
              "restaurant_name": name, "source_cart_id": f"cart-{order_id}", "source_cart_revision": 1,
              "delivery_address": "7 Saved Address Lane", "status": status,
              "items": [{"item_id": "item-001", "name": item, "quantity": 2,
                         "unit_price": "12.50", "line_total": "25.00"}],
              "subtotal": "25.00", "total": "25.00"}
    # A saved Picked Up or Delivered order always carries its matching delivery (#152).
    stage = {"picked_up": "en_route", "delivered": "delivered"}.get(status)
    if stage is not None:
        record["delivery"] = {"id": f"delivery-{order_id}", "status": stage,
                              "driver": {"id": "driver-001", "name": "Sam Patel"}}
    return record


def _view(record, **fields):
    """A mocked customer response: the saved record without its staff-only delivery."""
    return {**{key: value for key, value in record.items() if key != "delivery"}, **fields}


def _active(page):
    return page.locator("#active-orders li")


def _past(page):
    return page.locator("#past-orders li")


def test_checkout_links_to_the_saved_order_and_my_orders_reopens_it(
    page, live_server, auth_accounts, m2_store_paths
):
    sign_in_customer(page, live_server, auth_accounts)
    add_bowl(page, live_server)
    page.goto(f"{live_server}/app/cart.html")
    page.get_by_role("button", name="Place order").click()
    expect(page.locator("#order-confirmation")).to_be_visible()
    order_id = json.loads(m2_store_paths["orders"].read_text())[0]["id"]

    page.get_by_role("link", name="View order").click()
    expect(page.locator("#order-detail")).to_be_visible()
    expect(page.locator("#detail-order-id")).to_have_text(order_id)
    expect(page.locator("#detail-status")).to_have_text("Pending")
    expect(page.locator("#detail-items li")).to_have_text(["Vegetable bowl × 1 — $12.50"])
    expect(page.locator("#detail-total")).to_have_text("$12.50")

    # Leave, then come back from the navigation link.
    page.goto(f"{live_server}/app/index.html")
    page.get_by_role("link", name="My orders").click()
    expect(_active(page)).to_have_count(1)
    expect(_active(page)).to_contain_text("Pending")
    expect(_past(page)).to_have_count(0)
    _active(page).get_by_role("link").click()
    expect(page.locator("#detail-order-id")).to_have_text(order_id)
    assert page.page_errors == []


def test_active_and_past_orders_show_every_status_and_only_my_orders(
    page, live_server, auth_accounts, m2_store_paths
):
    orders = [_order("o-placed", "placed"), _order("o-confirmed", "confirmed"),
              _order("o-preparing", "preparing"), _order("o-ready", "ready"),
              _order("o-picked", "picked_up"), _order("o-delivered", "delivered", name="Old Name"),
              _order("o-cancelled", "cancelled"), _order("o-ben", "pending", customer_id="customer-002")]
    m2_store_paths["orders"].write_text(json.dumps(orders), encoding="utf-8")
    before = m2_store_paths["orders"].read_bytes()
    sign_in_customer(page, live_server, auth_accounts)

    page.goto(f"{live_server}/app/orders.html")
    expect(_active(page)).to_have_count(5)
    expect(_active(page).locator(".order-status")).to_have_text(
        ["Pending", "Confirmed", "Preparing", "Ready", "Out for delivery"])
    expect(_past(page)).to_have_count(2)
    expect(_past(page).locator(".order-status")).to_have_text(["Delivered", "Cancelled"])
    expect(page.locator("#orders-list")).not_to_contain_text("o-ben")

    # A delivered receipt still opens with its saved snapshot, not current catalog data.
    _past(page).filter(has_text="Old Name").get_by_role("link").click()
    expect(page.locator("#detail-restaurant")).to_have_text("Old Name")
    expect(page.locator("#detail-address")).to_have_text("7 Saved Address Lane")
    expect(page.locator("#detail-items li")).to_have_text(["Vegetable bowl × 2 — $25.00"])
    expect(page.locator("#detail-status")).to_have_text("Delivered")
    assert m2_store_paths["orders"].read_bytes() == before
    assert page.page_errors == []


def test_status_shown_is_current_after_staff_progress(page, live_server, auth_accounts, m2_store_paths):
    m2_store_paths["orders"].write_text(json.dumps([_order("o1", "confirmed")]), encoding="utf-8")
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html#/orders/o1")
    expect(page.locator("#detail-status")).to_have_text("Confirmed")

    # Staff move the order on; reopening My Orders reads the saved state again.
    m2_store_paths["orders"].write_text(json.dumps([_order("o1", "delivered")]), encoding="utf-8")
    page.get_by_role("button", name="Refresh orders").click()
    expect(page.locator("#detail-status")).to_have_text("Delivered")
    expect(_past(page)).to_have_count(1)
    expect(_active(page)).to_have_count(0)


def test_delivery_details_show_only_the_customer_facing_fields(page, live_server):
    # The delivery fields arrive with #152/#153; a mocked response checks the display now.
    order = _view(_order("o1", "picked_up"), delivery_status="en_route", driver_name="Sample Driver")
    page.route("**/customers/me/orders", lambda route: route.fulfill(json=[order]))
    page.route("**/customers/me/orders/o1", lambda route: route.fulfill(json=order))
    page.goto(f"{live_server}/app/index.html")
    page.evaluate("sessionStorage.setItem('food4thought.customer.token', 'mock-customer-token')")

    page.goto(f"{live_server}/app/orders.html#/orders/o1")
    expect(page.locator("#detail-status")).to_have_text("Out for delivery")
    expect(page.locator("#detail-driver")).to_have_text("Driver: Sample Driver")
    expect(page.locator("#order-detail")).not_to_contain_text("driver-")
    assert page.page_errors == []


def test_empty_history_and_inactive_customer_can_still_read(page, live_server, auth_accounts, m2_store_paths):
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html")
    expect(page.locator("#orders-status")).to_contain_text("You have no orders yet")

    m2_store_paths["orders"].write_text(json.dumps([_order("o1", "delivered")]), encoding="utf-8")
    customers = json.loads(m2_store_paths["customers"].read_text())
    customers[0]["status"] = "inactive"
    m2_store_paths["customers"].write_text(json.dumps(customers), encoding="utf-8")
    page.get_by_role("button", name="Refresh orders").click()
    expect(_past(page)).to_have_count(1)


def test_signed_out_missing_and_failing_states(page, live_server, auth_accounts, m2_store_paths):
    requests = []
    page.on("request", lambda request: requests.append(request.url))
    page.goto(f"{live_server}/app/orders.html")
    expect(page.locator("#orders-status")).to_contain_text("Sign in")
    expect(page.get_by_role("link", name="My account").first).to_be_visible()
    assert not [url for url in requests if "/customers/me/orders" in url]

    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html#/orders/not-a-real-order")
    expect(page.locator("#detail-status-message")).to_contain_text("Order not found")

    page.route("**/customers/me/orders", lambda route: route.fulfill(
        status=500, json={"detail": "Order data is unavailable"}))
    page.get_by_role("button", name="Refresh orders").click()
    expect(page.locator("#orders-status")).to_contain_text("Order data is unavailable")

    page.unroute("**/customers/me/orders")
    page.route("**/customers/me/orders", lambda route: route.fulfill(
        status=401, json={"detail": "Authentication required"}))
    page.get_by_role("button", name="Refresh orders").click()
    expect(page.locator("#orders-status")).to_contain_text("Sign in again")
    assert page.evaluate("sessionStorage.getItem('food4thought.customer.token')") is None


def test_new_pending_and_legacy_placed_orders_both_read_as_pending(
    page, live_server, auth_accounts, m2_store_paths
):
    orders = [_order("o-new", "pending"), _order("o-legacy", "placed")]
    m2_store_paths["orders"].write_text(json.dumps(orders), encoding="utf-8")
    sign_in_customer(page, live_server, auth_accounts)

    page.goto(f"{live_server}/app/orders.html")
    expect(_active(page)).to_have_count(2)
    expect(_active(page).locator(".order-status")).to_have_text(["Pending", "Pending"])
    for order_id in ("o-new", "o-legacy"):
        page.goto(f"{live_server}/app/orders.html#/orders/{order_id}")
        expect(page.locator("#detail-order-id")).to_have_text(order_id)
        expect(page.locator("#detail-status")).to_have_text("Pending")
    assert page.page_errors == []


def test_another_customers_receipt_cannot_be_opened_by_url(page, live_server, auth_accounts, m2_store_paths):
    ben = dict(_order("o-ben", "pending", customer_id="customer-002", name="Ben's Restaurant"),
               delivery_address="99 Private Road")
    m2_store_paths["orders"].write_text(json.dumps([_order("o-mine", "pending"), ben]), encoding="utf-8")
    sign_in_customer(page, live_server, auth_accounts)

    page.goto(f"{live_server}/app/orders.html#/orders/o-ben")

    # The backend answers exactly as for an order that does not exist, and nothing leaks.
    expect(page.locator("#detail-status-message")).to_contain_text("Order not found")
    expect(page.locator("#detail-body")).to_be_hidden()
    expect(page.locator("main")).not_to_contain_text("99 Private Road")
    expect(page.locator("main")).not_to_contain_text("Ben's Restaurant")
    expect(_active(page)).to_have_count(1)


def test_a_network_failure_recovers_on_refresh(page, live_server, auth_accounts, m2_store_paths):
    m2_store_paths["orders"].write_text(json.dumps([_order("o1", "ready")]), encoding="utf-8")
    sign_in_customer(page, live_server, auth_accounts)
    page.route("**/customers/me/orders**", lambda route: route.abort())

    page.goto(f"{live_server}/app/orders.html#/orders/o1")
    expect(page.locator("#orders-status")).to_contain_text("Could not reach the server")
    expect(page.locator("#detail-status-message")).to_contain_text("Could not reach the server")

    page.unroute("**/customers/me/orders**")
    page.get_by_role("button", name="Refresh orders").click()
    expect(_active(page)).to_have_count(1)
    expect(page.locator("#orders-status")).to_have_text("")
    expect(page.locator("#detail-status")).to_have_text("Ready")
    assert page.page_errors == []


@pytest.mark.parametrize(("status", "delivery_status", "driver_name", "label", "delivery", "driver"), [
    ("ready", None, None, "Ready", None, None),
    ("ready", "pending", None, "Ready", "Delivery: Waiting for a driver", None),
    ("ready", "driver_assigned", "Sample Driver", "Ready", "Delivery: Driver assigned", "Driver: Sample Driver"),
    ("picked_up", "en_route", "Sample Driver", "Out for delivery", "Delivery: On the way", "Driver: Sample Driver"),
    ("delivered", "delivered", "Sample Driver", "Delivered", "Delivery: Delivered", "Driver: Sample Driver"),
])
def test_each_delivery_stage_shows_customer_facing_progress(
    page, live_server, status, delivery_status, driver_name, label, delivery, driver
):
    # Mocked OrderView shapes from the M3 contract; the real API is covered with #152/#153.
    order = _view(_order("o1", status), delivery_status=delivery_status, driver_name=driver_name)
    page.route("**/customers/me/orders", lambda route: route.fulfill(json=[order]))
    page.route("**/customers/me/orders/o1", lambda route: route.fulfill(json=order))
    page.goto(f"{live_server}/app/index.html")
    page.evaluate("sessionStorage.setItem('food4thought.customer.token', 'mock-customer-token')")

    page.goto(f"{live_server}/app/orders.html#/orders/o1")
    expect(page.locator("#detail-status")).to_have_text(label)
    for selector, text in (("#detail-delivery", delivery), ("#detail-driver", driver)):
        if text is None:
            expect(page.locator(selector)).to_be_hidden()
        else:
            expect(page.locator(selector)).to_have_text(text)
    assert page.page_errors == []
