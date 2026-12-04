"""Browser tests for cancelling an order from Food4Thought's My Orders page (#154).
An active customer cancels their own Pending or Confirmed order from the Active list or the
receipt through the #151 API; the page refreshes from the backend on success and on conflict.
"""

import json
import os

import pytest

pytest.importorskip("playwright.sync_api")
if os.environ.get("REQUIRE_BROWSER_TESTS") != "1":
    pytest.skip("Set REQUIRE_BROWSER_TESTS=1 to run browser tests.", allow_module_level=True)

from playwright.sync_api import expect  # noqa: E402

from tests.browser.test_my_orders_browser import _active, _order, _past, sign_in_customer  # noqa: E402


def _seed(paths, *orders):
    paths["orders"].write_text(json.dumps(list(orders)), encoding="utf-8")


def _saved_status(paths, order_id):
    return next(o["status"] for o in json.loads(paths["orders"].read_text()) if o["id"] == order_id)


def _cancel_in(locator):
    """Click Cancel order, then confirm it (a second, explicit click)."""
    locator.get_by_role("button", name="Cancel order").click()
    locator.get_by_role("button", name="Yes, cancel order").click()


@pytest.mark.parametrize("status", ["pending", "placed", "confirmed"])
def test_cancel_from_the_active_list_moves_the_order_to_past(page, live_server, auth_accounts, m2_store_paths, status):
    _seed(m2_store_paths, _order("o1", status), _order("o2", "preparing"))
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html")
    row = _active(page).filter(has_text="o1")

    _cancel_in(row)

    expect(page.locator("#orders-status")).to_contain_text("Order o1 was cancelled")
    expect(_past(page).filter(has_text="o1").locator(".order-status")).to_have_text("Cancelled")
    expect(_active(page)).to_have_count(1)
    assert _saved_status(m2_store_paths, "o1") == "cancelled"
    assert page.page_errors == []


def test_only_eligible_orders_offer_cancellation(page, live_server, auth_accounts, m2_store_paths):
    _seed(m2_store_paths, *(_order(f"order-{status}", status)
                            for status in ("pending", "confirmed", "preparing", "ready", "delivered", "cancelled")))
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html")

    expect(_active(page)).to_have_count(4)
    for status, offered in (("pending", 1), ("confirmed", 1), ("preparing", 0), ("ready", 0)):
        row = _active(page).filter(has_text=f"order-{status}")
        expect(row.get_by_role("button", name="Cancel order")).to_have_count(offered)
    expect(_past(page).get_by_role("button", name="Cancel order")).to_have_count(0)
    for order_id, offered in (("order-ready", False), ("order-delivered", False), ("order-pending", True)):
        page.goto(f"{live_server}/app/orders.html#/orders/{order_id}")
        expect(page.locator("#detail-order-id")).to_have_text(order_id)
        expect(page.locator("#cancel-order")).to_be_visible() if offered else expect(page.locator("#cancel-order")).to_be_hidden()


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
    expect(page.locator("#cancel-order")).to_be_hidden()
    expect(_past(page).filter(has_text="o1")).to_have_count(1)
    assert _saved_status(m2_store_paths, "o1") == "cancelled"


def test_a_conflict_after_staff_progress_shows_the_error_and_the_latest_status(
    page, live_server, auth_accounts, m2_store_paths
):
    _seed(m2_store_paths, _order("o1", "confirmed"))
    sign_in_customer(page, live_server, auth_accounts)
    page.goto(f"{live_server}/app/orders.html#/orders/o1")
    expect(page.locator("#cancel-order")).to_be_visible()
    # Staff start preparing it while the customer is looking at the receipt.
    _seed(m2_store_paths, _order("o1", "preparing"))

    _cancel_in(page.locator("#order-detail"))

    expect(page.locator("#detail-status-message")).to_contain_text("can no longer be cancelled")
    expect(page.locator("#detail-status")).to_have_text("Preparing")
    expect(page.locator("#cancel-order")).to_be_hidden()
    assert _saved_status(m2_store_paths, "o1") == "preparing"
    assert page.page_errors == []


def test_inactive_customers_see_no_cancel_controls(page, live_server, auth_accounts, m2_store_paths):
    _seed(m2_store_paths, _order("o1", "pending"))
    sign_in_customer(page, live_server, auth_accounts)
    page.evaluate("""async () => {
        const token = sessionStorage.getItem('food4thought.customer.token');
        await fetch('/customers/me/deactivate', {method: 'POST', headers: {Authorization: `Bearer ${token}`}});
    }""")

    page.goto(f"{live_server}/app/orders.html#/orders/o1")

    expect(_active(page)).to_have_count(1)
    expect(page.locator("#detail-order-id")).to_have_text("o1")
    expect(page.get_by_role("button", name="Cancel order")).to_have_count(0)
    assert _saved_status(m2_store_paths, "o1") == "pending"
