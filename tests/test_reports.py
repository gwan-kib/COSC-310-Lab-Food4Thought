"""Verify Food4Thought's administrator reports (#156) against saved order snapshots.
Revenue counts delivered orders only, item rankings and status counts cover every saved
order, results are deterministic for ties and empty stores, and only administrators may
read them. Reports never write and never join live restaurant or menu data.
"""

import json

import pytest
from fastapi.testclient import TestClient

from app.api.auth import get_now
from app.main import app
from app.repositories.order import OrderRepository
from app.services.reports import ReportService
from contracts.auth import FIXED_NOW

REVENUE = "/admin/reports/restaurant-revenue"
ITEMS = "/admin/reports/most-ordered-items"
COUNTS = "/admin/reports/order-counts-by-status"
REPORTS = (REVENUE, ITEMS, COUNTS)
LIFECYCLE = ["pending", "confirmed", "preparing", "ready", "picked_up", "delivered", "cancelled"]


def _order(order_id, status, restaurant_id, restaurant_name, lines):
    """A valid saved snapshot; `lines` is [(item_id, name, quantity, unit_price)]."""
    items = []
    total_cents = 0
    for item_id, name, quantity, unit_price in lines:
        line_cents = int(unit_price.replace(".", "")) * quantity
        total_cents += line_cents
        items.append({"item_id": item_id, "name": name, "quantity": quantity,
                      "unit_price": unit_price, "line_total": f"{line_cents // 100}.{line_cents % 100:02d}"})
    total = f"{total_cents // 100}.{total_cents % 100:02d}"
    # Picked-up and delivered orders always carry their matching delivery (#152).
    delivery = {"picked_up": "en_route", "delivered": "delivered"}.get(status)
    extra = {"delivery": {"id": f"delivery-{order_id}", "status": delivery,
                          "driver": {"id": "driver-001", "name": "Sam Patel"}}} if delivery else {}
    return {**extra, "id": order_id, "customer_id": "customer-001", "restaurant_id": restaurant_id,
            "restaurant_name": restaurant_name, "source_cart_id": f"cart-{order_id}",
            "source_cart_revision": 1, "delivery_address": "1 Example Street", "status": status,
            "items": items, "subtotal": total, "total": total}


# Two restaurants, every lifecycle state, a legacy `placed` order, a renamed restaurant and
# item (older snapshots keep old labels), and ties in both revenue and item quantity.
ORDERS = [
    _order("o1", "delivered", "restaurant-002", "Harbour Slice", [("item-003", "Margherita", 2, "15.00")]),
    _order("o2", "delivered", "restaurant-001", "Cedar Bowl (old name)",
           [("item-001", "Veg bowl", 1, "12.50"), ("item-002", "Chicken udon", 1, "14.00")]),
    _order("o3", "placed", "restaurant-001", "Cedar Bowl", [("item-001", "Vegetable bowl", 3, "12.50")]),
    _order("o4", "cancelled", "restaurant-002", "Harbour Slice", [("item-004", "Penne", 5, "13.50")]),
    _order("o5", "delivered", "restaurant-001", "Cedar Bowl", [("item-002", "Chicken udon", 1, "3.50")]),
    _order("o6", "preparing", "restaurant-002", "Harbour Slice", [("item-003", "Margherita pizza", 1, "15.00")]),
    _order("o7", "picked_up", "restaurant-001", "Cedar Bowl", [("item-002", "Chicken udon", 2, "14.00")]),
]


@pytest.fixture
def client(m2_store_paths):
    app.dependency_overrides[get_now] = lambda: FIXED_NOW
    yield TestClient(app)
    app.dependency_overrides.pop(get_now, None)


@pytest.fixture
def saved_orders(m2_store_paths):
    m2_store_paths["orders"].write_text(json.dumps(ORDERS), encoding="utf-8")
    return m2_store_paths["orders"]


@pytest.fixture
def admin(auth_accounts):
    return auth_accounts.headers("administrator")


def _get(client, path, headers):
    response = client.get(path, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


# Restaurant revenue: delivered only


def test_revenue_sums_delivered_totals_per_restaurant_with_ties_by_id(client, saved_orders, admin):
    # Both restaurants earned 30.00 from delivered orders, so restaurant ID breaks the tie;
    # cancelled (o4), legacy/pending (o3), preparing (o6) and picked-up (o7) add nothing.
    assert _get(client, REVENUE, admin) == [
        {"restaurant_id": "restaurant-001", "restaurant_name": "Cedar Bowl", "revenue": "30.00"},
        {"restaurant_id": "restaurant-002", "restaurant_name": "Harbour Slice", "revenue": "30.00"},
    ]


def test_revenue_is_sorted_by_amount_then_id_and_uses_the_last_snapshot_name(client, m2_store_paths, admin):
    orders = [ORDERS[1], ORDERS[0], _order("o8", "delivered", "restaurant-002", "Harbour Slice v2",
                                           [("item-003", "Margherita", 1, "15.00")])]
    m2_store_paths["orders"].write_text(json.dumps(orders), encoding="utf-8")

    assert _get(client, REVENUE, admin) == [
        {"restaurant_id": "restaurant-002", "restaurant_name": "Harbour Slice v2", "revenue": "45.00"},
        {"restaurant_id": "restaurant-001", "restaurant_name": "Cedar Bowl (old name)", "revenue": "26.50"},
    ]


def test_newly_delivered_order_appears_in_revenue_and_counts(client, saved_orders, admin):
    before = _get(client, REVENUE, admin)
    orders = json.loads(saved_orders.read_text())
    orders[6]["status"] = "delivered"  # o7 finishes: 28.00 for restaurant-001
    orders[6]["delivery"]["status"] = "delivered"
    saved_orders.write_text(json.dumps(orders), encoding="utf-8")

    after = _get(client, REVENUE, admin)
    assert before[0]["revenue"] == "30.00"
    assert after[0] == {"restaurant_id": "restaurant-001", "restaurant_name": "Cedar Bowl", "revenue": "58.00"}
    counts = {row["status"]: row["count"] for row in _get(client, COUNTS, admin)}
    assert (counts["picked_up"], counts["delivered"]) == (0, 4)


# Most-ordered items: all statuses


def test_item_ranking_sums_quantities_across_all_statuses_with_ties_by_ids(client, saved_orders, admin):
    assert _get(client, ITEMS, admin) == [
        {"restaurant_id": "restaurant-002", "restaurant_name": "Harbour Slice", "item_id": "item-004",
         "item_name": "Penne", "quantity": 5},
        {"restaurant_id": "restaurant-001", "restaurant_name": "Cedar Bowl", "item_id": "item-001",
         "item_name": "Vegetable bowl", "quantity": 4},
        {"restaurant_id": "restaurant-001", "restaurant_name": "Cedar Bowl", "item_id": "item-002",
         "item_name": "Chicken udon", "quantity": 4},
        {"restaurant_id": "restaurant-002", "restaurant_name": "Harbour Slice", "item_id": "item-003",
         "item_name": "Margherita pizza", "quantity": 3},
    ]


def test_same_item_id_in_different_restaurants_is_counted_separately(client, m2_store_paths, admin):
    orders = [_order("a", "pending", "restaurant-001", "Cedar Bowl", [("item-1", "Soup", 2, "5.00")]),
              _order("b", "pending", "restaurant-002", "Harbour Slice", [("item-1", "Pizza", 2, "9.00")])]
    m2_store_paths["orders"].write_text(json.dumps(orders), encoding="utf-8")

    rows = _get(client, ITEMS, admin)
    assert [(r["restaurant_id"], r["item_name"], r["quantity"]) for r in rows] == [
        ("restaurant-001", "Soup", 2), ("restaurant-002", "Pizza", 2)]


# Order counts by status


def test_status_counts_list_every_lifecycle_state_in_order_with_legacy_placed_as_pending(
    client, saved_orders, admin
):
    assert _get(client, COUNTS, admin) == [
        {"status": "pending", "count": 1}, {"status": "confirmed", "count": 0},
        {"status": "preparing", "count": 1}, {"status": "ready", "count": 0},
        {"status": "picked_up", "count": 1}, {"status": "delivered", "count": 3},
        {"status": "cancelled", "count": 1},
    ]


def test_status_counts_are_nonzero_for_every_lifecycle_state(client, m2_store_paths, admin):
    # The shared fixture leaves Confirmed and Ready at zero, so this store has every state,
    # including a genuine `pending` next to a legacy `placed`, to prove each one is counted.
    statuses = ["placed", "pending", "confirmed", "confirmed", "preparing", "ready", "ready",
                "ready", "picked_up", "delivered", "cancelled"]
    orders = [_order(f"s{i}", status, "restaurant-001", "Cedar Bowl", [("item-001", "Bowl", 1, "5.00")])
              for i, status in enumerate(statuses)]
    m2_store_paths["orders"].write_text(json.dumps(orders), encoding="utf-8")

    assert _get(client, COUNTS, admin) == [
        {"status": "pending", "count": 2}, {"status": "confirmed", "count": 2},
        {"status": "preparing", "count": 1}, {"status": "ready", "count": 3},
        {"status": "picked_up", "count": 1}, {"status": "delivered", "count": 1},
        {"status": "cancelled", "count": 1},
    ]


# Empty data, live data independence, no writes


def test_empty_order_store_gives_empty_rankings_and_zero_counts(client, m2_store_paths, admin):
    assert _get(client, REVENUE, admin) == []
    assert _get(client, ITEMS, admin) == []
    assert _get(client, COUNTS, admin) == [{"status": s, "count": 0} for s in LIFECYCLE]


def test_reports_ignore_live_restaurant_and_menu_changes(client, saved_orders, m2_store_paths, admin):
    before = [_get(client, path, admin) for path in REPORTS]
    restaurants = json.loads(m2_store_paths["restaurants"].read_text())
    restaurants[0]["name"] = "Renamed Live"
    restaurants[0]["menu_items"][0]["price"] = "99.00"
    restaurants[0]["menu_items"][0]["name"] = "Renamed item"
    m2_store_paths["restaurants"].write_text(json.dumps(restaurants), encoding="utf-8")

    assert [_get(client, path, admin) for path in REPORTS] == before


def test_reports_never_write_any_store(client, saved_orders, m2_store_paths, admin):
    stores = {name: path.read_bytes() for name, path in m2_store_paths.items()}

    for path in REPORTS:
        _get(client, path, admin)

    assert {name: path.read_bytes() for name, path in m2_store_paths.items()} == stores


# Authorization and failures


@pytest.mark.parametrize("path", REPORTS)
def test_only_administrators_can_read_reports(client, saved_orders, auth_accounts, path):
    assert client.get(path).status_code == 401
    expired = {"Authorization": f"Bearer {auth_accounts.expired_token}"}
    assert client.get(path, headers=expired).status_code == 401
    for role in ("customer_a", "restaurant_user"):
        response = client.get(path, headers=auth_accounts.headers(role))
        assert (response.status_code, response.json()) == (403, {"detail": "Operation not permitted"})


@pytest.mark.parametrize("path", REPORTS)
@pytest.mark.parametrize("content", ["{broken", json.dumps([{"id": "x"}]), None])
def test_corrupt_or_missing_orders_are_a_generic_500(client, m2_store_paths, admin, path, content):
    if content is None:
        m2_store_paths["orders"].unlink()
    else:
        m2_store_paths["orders"].write_text(content, encoding="utf-8")

    response = client.get(path, headers=admin)

    assert (response.status_code, response.json()) == (500, {"detail": "Report data is unavailable"})


def test_unknown_order_status_is_storage_corruption(client, m2_store_paths, admin):
    record = dict(ORDERS[0], status="shipped")
    m2_store_paths["orders"].write_text(json.dumps([record]), encoding="utf-8")

    assert client.get(COUNTS, headers=admin).status_code == 500


def test_reports_are_documented_as_administrator_only():
    paths = TestClient(app).get("/openapi.json").json()["paths"]
    for path in REPORTS:
        operation = paths[path]["get"]
        assert set(operation["responses"]) >= {"200", "401", "403", "500"}
        assert "administrator" in operation["description"].lower()


class _CountingOrders(OrderRepository):
    """The real repository, counting how many times a report reads the order store."""

    def __init__(self, path):
        super().__init__(path)
        self.reads = 0

    def list_orders(self):
        self.reads += 1
        return super().list_orders()


@pytest.mark.parametrize(("report", "field", "expected"), [
    ("restaurant_revenue", "revenue", ["30.00", "30.00"]),
    ("most_ordered_items", "quantity", [5, 4, 4, 3]),
    ("order_counts_by_status", "count", [1, 0, 1, 0, 1, 3, 1]),
])
def test_each_report_reads_the_order_store_exactly_once(saved_orders, report, field, expected):
    # One read per report means each result is computed from a single consistent snapshot.
    orders = _CountingOrders(saved_orders)

    rows = getattr(ReportService(orders), report)()

    assert orders.reads == 1
    assert [getattr(row, field) for row in rows] == expected
