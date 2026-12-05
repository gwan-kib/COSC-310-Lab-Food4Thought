"""Browser tests for cancelling an order from Food4Thought's My Orders page (#154).
An active customer cancels their own Pending or Confirmed order from the Active list or the
receipt through the #151 API. The page reloads from the backend after every outcome, keeps
reload errors visible, and never sends a second cancellation for the same order.
"""

import json
import os

import pytest

if os.environ.get("REQUIRE_BROWSER_TESTS") != "1":
    pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from playwright.sync_api import expect  # noqa: E402

from tests.browser.test_my_orders_browser import _active, _order, _past, sign_in_customer  # noqa: E402

STATUS_PATH = "**/customers/me/orders/{}/status"


def _seed(paths, *orders):
    paths["orders"].write_text(json.dumps(list(orders)), encoding="utf-8")


def _saved_status(paths, order_id):
    return next(o["status"] for o in json.loads(paths["orders"].read_text()) if o["id"] == order_id)


def _cancel_in(locator):
    """Click Cancel order, then confirm it (a second, explicit click)."""
    locator.get_by_role("button", name="Cancel order").click()
    locator.get_by_role("button", name="Yes, cancel order").click()


def _bearer(page, live_server, auth_accounts, key):
    """Real login against the live server (the fixture's own tokens use a fixed test clock)."""
    account = auth_accounts.accounts[key]
    login = page.request.post(f"{live_server}/auth/login", data={
        "email": account.record.email, "password": account.password})
    assert login.status == 200
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def _deactivate(page, live_server, auth_accounts):
    response = page.request.post(f"{live_server}/customers/me/deactivate",
                                 headers=_bearer(page, live_server, auth_accounts, "customer_a"))
    assert response.status == 200


def _count_cancel_requests(page, order_id):
    sent = []
    page.on("request", lambda request: sent.append(request) if (
        request.method == "PATCH" and request.url.endswith(f"/customers/me/orders/{order_id}/status")) else None)
    return sent


@pytest.mark.parametrize("status", ["pending", "placed", "confirmed"])
def test_cancel_from_the_active_list_moves_the_order_to_past(page, live_server, auth_accounts, m2_store_paths, status):
    _seed(m2_store_paths, _order("o1", status), _order("o2", "preparing"))
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html")
    row = _active(page).filter(has_text="o1")

    _cancel_in(row)

    expect(page.locator("#cancel-status")).to_have_text("Order o1 was cancelled.")
    expect(_past(page).filter(has_text="o1").locator(".order-status")).to_have_text("Cancelled")
    expect(_active(page)).to_have_count(1)
    assert _saved_status(m2_store_paths, "o1") == "cancelled"
    assert page.page_errors == []


def test_only_eligible_orders_offer_cancellation(page, live_server, auth_accounts, m2_store_paths):
    statuses = ("pending", "confirmed", "preparing", "ready", "picked_up", "delivered", "cancelled")
    _seed(m2_store_paths, *(_order(f"order-{status}", status) for status in statuses))
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html")

    expect(_active(page)).to_have_count(5)
    for status, offered in (("pending", 1), ("confirmed", 1), ("preparing", 0), ("ready", 0), ("picked_up", 0)):
        row = _active(page).filter(has_text=f"order-{status}")
        expect(row.get_by_role("button", name="Cancel order")).to_have_count(offered)
    expect(_past(page).get_by_role("button", name="Cancel order")).to_have_count(0)
    for status, offered in (("ready", False), ("picked_up", False), ("delivered", False), ("pending", True)):
        page.goto(f"{live_server}/app/orders.html#/orders/order-{status}")
        expect(page.locator("#detail-order-id")).to_have_text(f"order-{status}")
        if offered:
            expect(page.locator("#cancel-order")).to_be_visible()
        else:
            expect(page.locator("#cancel-order")).to_have_count(0)


def test_cancel_from_the_receipt_and_keeping_the_order(page, live_server, auth_accounts, m2_store_paths):
    _seed(m2_store_paths, _order("o1", "confirmed"))
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html#/orders/o1")
    receipt = page.locator("#order-detail")

    # Changing your mind writes nothing.
    receipt.get_by_role("button", name="Cancel order").click()
    receipt.get_by_role("button", name="Keep order").click()
    assert _saved_status(m2_store_paths, "o1") == "confirmed"

    _cancel_in(receipt)

    expect(page.locator("#detail-status")).to_have_text("Cancelled")
    expect(page.locator("#cancel-order")).to_have_count(0)
    expect(_past(page).filter(has_text="o1")).to_have_count(1)
    assert _saved_status(m2_store_paths, "o1") == "cancelled"


def test_staff_progress_through_the_real_api_makes_cancellation_a_conflict(
    page, live_server, auth_accounts, m2_store_paths
):
    _seed(m2_store_paths, _order("o1", "confirmed"))
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html#/orders/o1")
    expect(page.locator("#cancel-order")).to_be_visible()

    # The assigned restaurant user starts preparing it while the customer's receipt is open.
    staff = page.request.patch(f"{live_server}/restaurants/restaurant-001/orders/o1/status",
                               headers=_bearer(page, live_server, auth_accounts, "restaurant_user"), data={"status": "preparing"})
    assert (staff.status, staff.json()["status"]) == (200, "preparing")

    with page.expect_response(lambda r: r.request.method == "PATCH" and r.url.endswith("/orders/o1/status")) as attempt:
        _cancel_in(page.locator("#order-detail"))
    assert attempt.value.status == 409

    expect(page.locator("#cancel-status")).to_have_text(
        "This order can no longer be cancelled. Showing its latest status.")
    expect(page.locator("#detail-status")).to_have_text("Preparing")
    expect(_active(page).filter(has_text="o1").locator(".order-status")).to_have_text("Preparing")
    expect(page.get_by_role("button", name="Cancel order")).to_have_count(0)
    assert _saved_status(m2_store_paths, "o1") == "preparing"
    assert page.page_errors == []


def test_a_cancellation_in_flight_cannot_be_sent_again_from_the_other_view(
    page, live_server, auth_accounts, m2_store_paths
):
    _seed(m2_store_paths, _order("o1", "pending"))
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html#/orders/o1")
    expect(page.locator("#cancel-order")).to_be_visible()
    sent = _count_cancel_requests(page, "o1")
    held = []
    page.route(STATUS_PATH.format("o1"), lambda route: held.append(route))

    _cancel_in(page.locator("#order-detail"))
    expect(page.locator("#cancel-status")).to_contain_text("Cancelling order o1")
    # The list's control for the same order is disabled while the receipt's request is pending.
    list_control = _active(page).filter(has_text="o1").get_by_role("button", name="Cancel order")
    expect(list_control).to_be_disabled()
    # Refreshing while it is pending recreates the controls, still disabled.
    page.get_by_role("button", name="Refresh orders").click()
    expect(_active(page).filter(has_text="o1").get_by_role("button", name="Cancel order")).to_be_disabled()

    held[0].continue_()
    expect(page.locator("#cancel-status")).to_have_text("Order o1 was cancelled.")
    assert len(sent) == 1
    assert _saved_status(m2_store_paths, "o1") == "cancelled"


def test_a_failed_reload_after_cancelling_keeps_both_messages(page, live_server, auth_accounts, m2_store_paths):
    _seed(m2_store_paths, _order("o1", "pending"))
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html#/orders/o1")
    expect(page.locator("#cancel-order")).to_be_visible()
    # Every receipt read after this point fails.
    page.route("**/customers/me/orders/o1", lambda route: route.fulfill(
        status=503, json={"detail": "Order data is unavailable"}))

    _cancel_in(page.locator("#order-detail"))

    expect(page.locator("#cancel-status")).to_have_text(
        "Order o1 was cancelled, but the latest details could not be loaded. Use Refresh orders.")
    expect(page.locator("#detail-status-message")).to_have_text("Order data is unavailable")
    expect(_past(page).filter(has_text="o1")).to_have_count(1)
    assert _saved_status(m2_store_paths, "o1") == "cancelled"
    assert page.page_errors == []


def test_an_unavailable_profile_is_reported_not_treated_as_inactive(
    page, live_server, auth_accounts, m2_store_paths
):
    _seed(m2_store_paths, _order("o1", "confirmed"))
    sign_in_customer(page, live_server, auth_accounts)
    page.route("**/customers/me", lambda route: route.fulfill(status=503, json={"detail": "unavailable"}))

    page.goto(f"{live_server}/app/orders.html#/orders/o1")

    expect(_active(page)).to_have_count(1)
    expect(page.locator("#detail-order-id")).to_have_text("o1")
    expect(page.locator("#cancel-check-status")).to_contain_text("Use Refresh orders to try again")
    expect(page.get_by_role("button", name="Cancel order")).to_have_count(0)

    page.unroute("**/customers/me")
    page.get_by_role("button", name="Refresh orders").click()
    expect(page.locator("#cancel-order")).to_be_visible()
    expect(page.locator("#cancel-check-status")).to_have_text("")


def test_inactive_customers_see_no_cancel_controls(page, live_server, auth_accounts, m2_store_paths):
    _seed(m2_store_paths, _order("o1", "pending"))
    sign_in_customer(page, live_server, auth_accounts)
    _deactivate(page, live_server, auth_accounts)

    page.goto(f"{live_server}/app/orders.html#/orders/o1")

    expect(_active(page)).to_have_count(1)
    expect(page.locator("#detail-order-id")).to_have_text("o1")
    expect(page.get_by_role("button", name="Cancel order")).to_have_count(0)
    expect(page.locator("#cancel-check-status")).to_have_text("")
    assert _saved_status(m2_store_paths, "o1") == "pending"


def test_deactivation_after_the_controls_were_shown_is_refused_and_removes_them(
    page, live_server, auth_accounts, m2_store_paths
):
    _seed(m2_store_paths, _order("o1", "pending"))
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html#/orders/o1")
    expect(page.locator("#cancel-order")).to_be_visible()
    _deactivate(page, live_server, auth_accounts)

    _cancel_in(page.locator("#order-detail"))

    expect(page.locator("#cancel-status")).to_have_text("Customer is inactive")
    expect(page.get_by_role("button", name="Cancel order")).to_have_count(0)
    assert _saved_status(m2_store_paths, "o1") == "pending"

def test_an_older_active_profile_cannot_override_a_newer_inactive_profile(
    page, live_server, auth_accounts, m2_store_paths
):
    _seed(m2_store_paths, _order("o1", "pending"))
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html")
    expect(_active(page).get_by_role("button", name="Cancel order")).to_be_visible()

    # Hold just the next real profile response, after its active body has been read.
    # Subsequent refreshes use the real fetch normally.
    page.evaluate("""() => {
        const originalFetch = window.fetch;
        window.fetch = async (...args) => {
            if (args[0] !== "/customers/me") return originalFetch(...args);
            window.fetch = originalFetch;
            const response = await originalFetch(...args);
            const body = await response.text();
            const delayed = new Response(body, {status: response.status});
            delayed.text = async () => {
                window.oldProfileRead = true;
                return body;
            };
            return new Promise(resolve => {
                window.releaseOldProfile = () => resolve(delayed);
            });
        };
    }""")
    refresh = page.get_by_role("button", name="Refresh orders")
    refresh.click()
    page.wait_for_function("typeof window.releaseOldProfile === 'function'")

    _deactivate(page, live_server, auth_accounts)
    refresh.click()
    expect(page.locator("#orders-status")).to_have_text("")
    expect(_active(page).get_by_role("button", name="Cancel order")).to_have_count(0)

    page.evaluate("window.releaseOldProfile()")
    page.wait_for_function("window.oldProfileRead === true")
    _active(page).get_by_role("link").click()
    expect(page.locator("#detail-order-id")).to_have_text("o1")
    expect(page.locator("#detail-body")).to_be_visible()
    expect(page.locator("#cancel-order")).to_have_count(0)
    expect(page.locator("#cancel-check-status")).to_have_text("")
    assert _saved_status(m2_store_paths, "o1") == "pending"
    assert page.page_errors == []
