"""Exercise Food4Thought's administrator reports page (#157) in Chromium.
An administrator sees all three reports from the real API with stable historical labels;
loading, empty, permission and failure states are shown, and the page never writes.
"""

import json
import os

import pytest

if os.environ.get("REQUIRE_BROWSER_TESTS") != "1":
    pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from playwright.sync_api import expect  # noqa: E402


def _order(order_id, status, restaurant_id, restaurant_name, item_id, item_name, quantity, unit_price):
    cents = int(unit_price.replace(".", "")) * quantity
    total = f"{cents // 100}.{cents % 100:02d}"
    return {"id": order_id, "customer_id": "customer-001", "restaurant_id": restaurant_id,
            "restaurant_name": restaurant_name, "source_cart_id": f"cart-{order_id}",
            "source_cart_revision": 1, "delivery_address": "1 Example Street", "status": status,
            "items": [{"item_id": item_id, "name": item_name, "quantity": quantity,
                       "unit_price": unit_price, "line_total": total}],
            "subtotal": total, "total": total}


# A saved Picked Up or Delivered order always carries its matching delivery (#152).
_DELIVERY = {"picked_up": "en_route", "delivered": "delivered"}


def _with_delivery(record):
    stage = _DELIVERY.get(record["status"])
    if stage is None:
        return record
    return {**record, "delivery": {"id": f"delivery-{record['id']}", "status": stage,
                                   "driver": {"id": "driver-001", "name": "Sam Patel"}}}


ORDERS = [
    _order("o1", "delivered", "restaurant-001", "Cedar Bowl (old name)", "item-001", "Veg bowl", 2, "12.50"),
    _order("o2", "delivered", "restaurant-002", "Harbour Slice", "item-003", "Margherita", 1, "15.00"),
    _order("o3", "cancelled", "restaurant-002", "Harbour Slice", "item-004", "Penne", 4, "13.50"),
    _order("o4", "picked_up", "restaurant-001", "Cedar Bowl", "item-001", "Vegetable bowl", 1, "12.50"),
]
ORDERS = [_with_delivery(order) for order in ORDERS]


def _rows(page, table_id):
    return page.locator(f"#{table_id} tbody tr")


def _open_reports(page, live_server):
    page.goto(f"{live_server}/app/reports.html")


@pytest.mark.parametrize("staff_browser_session", ["administrator"], indirect=True)
def test_administrator_sees_all_three_reports_with_historical_labels(
    page, live_server, staff_browser_session, m2_store_paths
):
    m2_store_paths["orders"].write_text(json.dumps(ORDERS), encoding="utf-8")
    stores = {name: path.read_bytes() for name, path in m2_store_paths.items()}

    _open_reports(page, live_server)
    expect(_rows(page, "revenue-table")).to_have_count(2)
    expect(_rows(page, "revenue-table").nth(0)).to_contain_text("Cedar Bowl (old name)")
    expect(_rows(page, "revenue-table").nth(0)).to_contain_text("$25.00")
    expect(_rows(page, "revenue-table").nth(1)).to_contain_text("Harbour Slice")
    expect(page.locator("#revenue-heading")).to_contain_text("delivered")

    expect(_rows(page, "items-table")).to_have_count(3)
    expect(_rows(page, "items-table").nth(0)).to_contain_text("Penne")
    expect(_rows(page, "items-table").nth(0)).to_contain_text("4")
    expect(_rows(page, "items-table").nth(1)).to_contain_text("Vegetable bowl")
    expect(_rows(page, "items-table").nth(1)).to_contain_text("3")

    expect(_rows(page, "counts-table")).to_have_count(7)
    expect(_rows(page, "counts-table").locator("th")).to_have_text(
        ["Pending", "Confirmed", "Preparing", "Ready", "Picked Up", "Delivered", "Cancelled"])
    expect(_rows(page, "counts-table").locator("td")).to_have_text(["0", "0", "0", "0", "1", "2", "1"])
    assert {name: path.read_bytes() for name, path in m2_store_paths.items()} == stores
    assert page.page_errors == []


@pytest.mark.parametrize("staff_browser_session", ["administrator"], indirect=True)
def test_finishing_a_delivery_shows_up_after_refresh(page, live_server, staff_browser_session, m2_store_paths):
    m2_store_paths["orders"].write_text(json.dumps(ORDERS), encoding="utf-8")
    _open_reports(page, live_server)
    expect(_rows(page, "revenue-table").nth(0)).to_contain_text("$25.00")

    orders = json.loads(m2_store_paths["orders"].read_text())
    orders[3]["status"] = "delivered"  # o4 finishes: +12.50 for restaurant-001
    orders[3]["delivery"]["status"] = "delivered"
    m2_store_paths["orders"].write_text(json.dumps(orders), encoding="utf-8")
    page.get_by_role("button", name="Refresh reports").click()

    expect(_rows(page, "revenue-table").nth(0)).to_contain_text("$37.50")
    expect(_rows(page, "counts-table").locator("td")).to_have_text(["0", "0", "0", "0", "0", "3", "1"])


@pytest.mark.parametrize("staff_browser_session", ["administrator"], indirect=True)
def test_empty_store_and_navigation_link(page, live_server, staff_browser_session, m2_store_paths):
    page.goto(f"{live_server}/app/create-restaurant.html")
    page.get_by_role("link", name="Reports").click()

    expect(page.locator("#revenue-status")).to_contain_text("No delivered orders yet")
    expect(page.locator("#items-status")).to_contain_text("No orders yet")
    expect(_rows(page, "counts-table").locator("td")).to_have_text(["0"] * 7)
    # The existing management workspace is still reachable.
    expect(page.get_by_role("link", name="Create restaurant")).to_be_visible()


@pytest.mark.parametrize("staff_browser_session", ["restaurant_user"], indirect=True)
def test_restaurant_manager_is_refused_by_the_backend(page, live_server, staff_browser_session):
    _open_reports(page, live_server)

    expect(page.locator("#reports-status")).to_contain_text("Operation not permitted")
    expect(_rows(page, "revenue-table")).to_have_count(0)
    expect(page.get_by_role("link", name="Reports")).to_have_count(0)


def test_signed_out_visitor_is_asked_to_sign_in_without_requests(page, live_server):
    requests = []
    page.on("request", lambda request: requests.append(request.url))
    _open_reports(page, live_server)

    expect(page.locator("#reports-status")).to_contain_text("Sign in with an administrator account")
    assert not [url for url in requests if "/admin/reports" in url]


@pytest.mark.parametrize("staff_browser_session", ["administrator"], indirect=True)
def test_failures_and_expired_session_are_reported(page, live_server, staff_browser_session):
    page.route("**/admin/reports/most-ordered-items", lambda route: route.fulfill(
        status=500, json={"detail": "Report data is unavailable"}))
    _open_reports(page, live_server)
    expect(page.locator("#items-status")).to_contain_text("Report data is unavailable")
    expect(_rows(page, "counts-table")).to_have_count(7)  # other reports still load

    page.route("**/admin/reports/**", lambda route: route.fulfill(
        status=401, json={"detail": "Authentication required"}))
    page.get_by_role("button", name="Refresh reports").click()
    expect(page.locator("#reports-status")).to_contain_text("sign in again")
    assert page.evaluate("sessionStorage.getItem('food4thought.staff.token')") is None


@pytest.mark.parametrize("staff_browser_session", ["administrator"], indirect=True)
@pytest.mark.parametrize("body", [
    "",                                    # empty 200 body
    "{not json",                           # invalid JSON
    '{"rows": []}',                        # an object instead of an array
    '[null]',                              # a row that is not an object
    '[{"restaurant_id": "restaurant-001"}]',  # a row missing its fields
    '[{"restaurant_id": "r", "restaurant_name": "R", "item_id": "i", "item_name": "I", "quantity": -1}]',
])
def test_an_unreadable_successful_report_only_affects_its_own_table(
    page, live_server, staff_browser_session, m2_store_paths, body
):
    m2_store_paths["orders"].write_text(json.dumps(ORDERS), encoding="utf-8")
    page.route("**/admin/reports/most-ordered-items", lambda route: route.fulfill(
        status=200, content_type="application/json", body=body))
    _open_reports(page, live_server)

    expect(page.locator("#items-status")).to_contain_text("could not read")
    expect(_rows(page, "items-table")).to_have_count(0)
    # The other two reports still render, and the page reports no script errors.
    expect(_rows(page, "revenue-table")).to_have_count(2)
    expect(_rows(page, "counts-table")).to_have_count(7)
    expect(page.locator("#reports-status")).to_have_text("")
    assert page.page_errors == []


@pytest.mark.parametrize("staff_browser_session", ["administrator"], indirect=True)
def test_a_slow_report_does_not_hold_back_the_others(page, live_server, staff_browser_session, m2_store_paths):
    m2_store_paths["orders"].write_text(json.dumps(ORDERS), encoding="utf-8")
    held = []
    page.route("**/admin/reports/restaurant-revenue", lambda route: held.append(route))
    _open_reports(page, live_server)

    expect(_rows(page, "counts-table")).to_have_count(7)
    expect(_rows(page, "items-table")).to_have_count(3)
    expect(page.locator("#revenue-status")).to_contain_text("Loading")
    expect(_rows(page, "revenue-table")).to_have_count(0)

    held[0].continue_()
    expect(_rows(page, "revenue-table")).to_have_count(2)
    expect(page.locator("#revenue-status")).to_have_text("")
    expect(page.locator("#reports-status")).to_have_text("")


@pytest.mark.parametrize("staff_browser_session", ["administrator"], indirect=True)
def test_items_with_the_same_saved_name_show_their_stable_ids(
    page, live_server, staff_browser_session, m2_store_paths
):
    orders = [_order("a", "pending", "restaurant-001", "Cedar Bowl", "item-001", "Soup", 2, "5.00"),
              _order("b", "pending", "restaurant-002", "Cedar Bowl", "item-009", "Soup", 1, "5.00")]
    m2_store_paths["orders"].write_text(json.dumps(orders), encoding="utf-8")
    _open_reports(page, live_server)

    rows = _rows(page, "items-table")
    expect(rows).to_have_count(2)
    expect(rows.nth(0).locator(".report-id")).to_have_text(["item-001", "restaurant-001"])
    expect(rows.nth(1).locator(".report-id")).to_have_text(["item-009", "restaurant-002"])
