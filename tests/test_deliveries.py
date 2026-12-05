"""Exercise the staff delivery workflow from creation and driver assignment through completion.
Real API and storage tests cover restaurant scope, customer history, administrator reports
and replay after a failed order-and-delivery update.
"""

import json
import os

import pytest
from fastapi.testclient import TestClient

from app.api.auth import get_now
from app.main import app
from app.repositories.order import OrderRepository
from contracts.auth import FIXED_NOW

R = "/restaurants/restaurant-001"
DRIVERS = f"{R}/drivers"


def _order(order_id, status, restaurant_id="restaurant-001", delivery=None):
    record = {"id": order_id, "customer_id": "customer-001", "restaurant_id": restaurant_id,
              "restaurant_name": "Cedar Bowl", "source_cart_id": f"cart-{order_id}",
              "source_cart_revision": 1, "delivery_address": "12 Example Avenue", "status": status,
              "items": [{"item_id": "item-001", "name": "Vegetable bowl", "quantity": 2,
                         "unit_price": "12.50", "line_total": "25.00"}],
              "subtotal": "25.00", "total": "25.00"}
    if delivery is not None:
        record["delivery"] = delivery
    return record


def delivery_path(order_id, restaurant=R):
    return f"{restaurant}/orders/{order_id}/delivery"


@pytest.fixture
def client(m2_store_paths):
    app.dependency_overrides[get_now] = lambda: FIXED_NOW
    yield TestClient(app)
    app.dependency_overrides.pop(get_now, None)


@pytest.fixture
def manager(auth_accounts):
    return auth_accounts.headers("restaurant_user")


@pytest.fixture
def orders_path(m2_store_paths):
    path = m2_store_paths["orders"]
    path.write_text(json.dumps([
        _order("o-ready", "ready"), _order("o-placed", "placed"), _order("o-pending", "pending"),
        _order("o-confirmed", "confirmed"), _order("o-preparing", "preparing"),
        _order("o-cancelled", "cancelled"), _order("o-other", "ready", restaurant_id="restaurant-002"),
    ]), encoding="utf-8")
    return path


def saved(path, order_id):
    return next(order for order in json.loads(path.read_text()) if order["id"] == order_id)


def create(client, manager, order_id="o-ready"):
    return client.post(delivery_path(order_id), headers=manager)


def assign(client, manager, driver_id="driver-002", order_id="o-ready"):
    return client.patch(f"{delivery_path(order_id)}/driver", headers=manager, json={"driver_id": driver_id})


# Driver roster


def test_manager_lists_the_roster_sorted_by_id(client, manager, isolated_drivers_path):
    isolated_drivers_path.write_text(json.dumps([
        {"id": "driver-b", "name": "Second"}, {"id": "driver-a", "name": "First"}]), encoding="utf-8")

    response = client.get(DRIVERS, headers=manager)

    assert (response.status_code, response.json()) == (200, [
        {"id": "driver-a", "name": "First"}, {"id": "driver-b", "name": "Second"}])


def test_committed_roster_has_stable_demo_drivers(client, manager):
    drivers = client.get(DRIVERS, headers=manager).json()
    assert [d["id"] for d in drivers] == ["driver-001", "driver-002", "driver-003"]
    assert all(d["name"] for d in drivers)


@pytest.mark.parametrize("content", ["{broken", json.dumps([{"id": "driver-1"}]),
                                     json.dumps([{"id": "d", "name": "A"}, {"id": "d", "name": "B"}])])
def test_unreadable_roster_is_a_generic_500(client, manager, isolated_drivers_path, content):
    isolated_drivers_path.write_text(content, encoding="utf-8")

    response = client.get(DRIVERS, headers=manager)

    assert (response.status_code, response.json()) == (500, {"detail": "Fulfillment data is unavailable"})


# Creating a delivery


def test_ready_order_gets_one_pending_delivery_stored_inside_the_order(client, manager, orders_path):
    before = saved(orders_path, "o-ready")

    response = create(client, manager)

    assert response.status_code == 201
    view = response.json()
    assert view["id"].startswith("delivery-")
    assert {k: view[k] for k in ("order_id", "status", "driver", "order_status")} == {
        "order_id": "o-ready", "status": "pending", "driver": None, "order_status": "ready"}
    after = saved(orders_path, "o-ready")
    assert after.pop("delivery") == {"id": view["id"], "status": "pending"}
    assert after == before  # the purchase snapshot and status are untouched
    assert client.get(delivery_path("o-ready"), headers=manager).json() == view


def test_repeating_creation_returns_the_same_delivery_without_writing(client, manager, orders_path):
    first = create(client, manager).json()
    stored = orders_path.read_bytes()

    again = create(client, manager)

    assert (again.status_code, again.json()) == (200, first)
    assert orders_path.read_bytes() == stored


def test_creation_returns_the_existing_delivery_even_after_progress(client, manager, m2_store_paths):
    delivery = {"id": "delivery-1", "status": "en_route", "driver": {"id": "driver-001", "name": "Sam Patel"}}
    m2_store_paths["orders"].write_text(json.dumps([_order("o1", "picked_up", delivery=delivery)]), encoding="utf-8")
    stored = m2_store_paths["orders"].read_bytes()

    response = create(client, manager, "o1")

    assert (response.status_code, response.json()) == (200, {
        "id": "delivery-1", "order_id": "o1", "status": "en_route",
        "driver": {"id": "driver-001", "name": "Sam Patel"}, "order_status": "picked_up"})
    assert m2_store_paths["orders"].read_bytes() == stored


@pytest.mark.parametrize("order_id", ["o-placed", "o-pending", "o-confirmed", "o-preparing", "o-cancelled"])
def test_only_ready_orders_can_get_a_delivery(client, manager, orders_path, order_id):
    stored = orders_path.read_bytes()

    response = create(client, manager, order_id)

    assert (response.status_code, response.json()) == (409, {"detail": "Order is not ready for delivery"})
    assert orders_path.read_bytes() == stored
    assert client.get(delivery_path(order_id), headers=manager).status_code == 404


def test_missing_and_other_restaurant_orders_look_the_same(client, manager, orders_path):
    stored = orders_path.read_bytes()
    for order_id in ("no-such-order", "o-other"):
        for response in (create(client, manager, order_id),
                         client.get(delivery_path(order_id), headers=manager),
                         assign(client, manager, order_id=order_id)):
            assert (response.status_code, response.json()) == (404, {"detail": "Order not found"}), order_id
    assert orders_path.read_bytes() == stored


def test_reading_a_delivery_that_was_never_created_is_404(client, manager, orders_path):
    response = client.get(delivery_path("o-ready"), headers=manager)
    assert (response.status_code, response.json()) == (404, {"detail": "Delivery not found"})


# Assigning a driver


def test_assigning_a_roster_driver_saves_their_name(client, manager, orders_path):
    created = create(client, manager).json()

    response = assign(client, manager, "driver-002")

    assert (response.status_code, response.json()) == (200, {
        "id": created["id"], "order_id": "o-ready", "status": "driver_assigned",
        "driver": {"id": "driver-002", "name": "Alex Chen"}, "order_status": "ready"})
    assert saved(orders_path, "o-ready")["delivery"] == {
        "id": created["id"], "status": "driver_assigned", "driver": {"id": "driver-002", "name": "Alex Chen"}}
    assert saved(orders_path, "o-ready")["status"] == "ready"


def test_repeating_the_same_driver_is_accepted_without_writing(client, manager, orders_path):
    create(client, manager)
    first = assign(client, manager, "driver-002").json()
    stored = orders_path.read_bytes()

    again = assign(client, manager, "driver-002")

    assert (again.status_code, again.json()) == (200, first)
    assert orders_path.read_bytes() == stored


def test_repeating_the_same_driver_after_pickup_is_still_accepted(client, manager, m2_store_paths):
    delivery = {"id": "delivery-1", "status": "en_route", "driver": {"id": "driver-001", "name": "Sam Patel"}}
    m2_store_paths["orders"].write_text(json.dumps([_order("o1", "picked_up", delivery=delivery)]), encoding="utf-8")
    stored = m2_store_paths["orders"].read_bytes()

    response = assign(client, manager, "driver-001", order_id="o1")

    assert (response.status_code, response.json()["status"]) == (200, "en_route")
    assert m2_store_paths["orders"].read_bytes() == stored


def test_a_different_driver_cannot_replace_the_assigned_one(client, manager, orders_path):
    create(client, manager)
    assign(client, manager, "driver-002")
    stored = orders_path.read_bytes()

    response = assign(client, manager, "driver-003")

    assert (response.status_code, response.json()) == (409, {"detail": "A different driver is already assigned"})
    assert orders_path.read_bytes() == stored


def test_unknown_driver_is_404_and_nothing_changes(client, manager, orders_path):
    create(client, manager)
    stored = orders_path.read_bytes()

    response = assign(client, manager, "driver-999")

    assert (response.status_code, response.json()) == (404, {"detail": "Driver not found"})
    assert orders_path.read_bytes() == stored


def test_a_driver_needs_a_delivery_first(client, manager, orders_path):
    stored = orders_path.read_bytes()

    response = assign(client, manager, "driver-002")

    assert (response.status_code, response.json()) == (404, {"detail": "Delivery not found"})
    assert orders_path.read_bytes() == stored


@pytest.mark.parametrize("body", [{}, {"driver_id": ""}, {"driver_id": 7},
                                  {"driver_id": "driver-001", "name": "Someone"}])
def test_invalid_assignment_bodies_are_422(client, manager, orders_path, body):
    create(client, manager)
    stored = orders_path.read_bytes()

    response = client.patch(f"{delivery_path('o-ready')}/driver", headers=manager, json=body)

    assert response.status_code == 422
    assert orders_path.read_bytes() == stored


def test_saved_driver_name_survives_a_roster_rename(client, manager, orders_path, isolated_drivers_path):
    create(client, manager)
    assign(client, manager, "driver-002")
    isolated_drivers_path.write_text(json.dumps([{"id": "driver-002", "name": "Renamed Driver"}]), encoding="utf-8")

    view = client.get(delivery_path("o-ready"), headers=manager).json()

    assert view["driver"] == {"id": "driver-002", "name": "Alex Chen"}


# What customers see


def test_customer_sees_only_delivery_stage_and_saved_driver_name(client, manager, orders_path, auth_accounts):
    customer = auth_accounts.headers("customer_a")
    path = "/customers/me/orders/o-ready"

    def view():
        order = client.get(path, headers=customer).json()
        history = next(o for o in client.get("/customers/me/orders", headers=customer).json() if o["id"] == "o-ready")
        assert history == order
        return order

    assert (view()["delivery_status"], view()["driver_name"]) == (None, None)
    create(client, manager)
    assert (view()["delivery_status"], view()["driver_name"]) == ("pending", None)
    assign(client, manager, "driver-002")
    order = view()
    assert (order["delivery_status"], order["driver_name"]) == ("driver_assigned", "Alex Chen")
    assert "delivery" not in order
    assert "driver-002" not in json.dumps(order)


def test_customers_cannot_reach_staff_delivery_routes(client, orders_path, auth_accounts):
    customer = auth_accounts.headers("customer_a")
    for method, path in (("GET", DRIVERS), ("POST", delivery_path("o-ready")),
                         ("GET", delivery_path("o-ready")), ("PATCH", f"{delivery_path('o-ready')}/driver")):
        response = client.request(method, path, headers=customer, json={"driver_id": "driver-001"})
        assert (response.status_code, response.json()) == (403, {"detail": "Operation not permitted"})


# Authorization


ROUTES = [("GET", DRIVERS, None), ("POST", delivery_path("o-ready"), None),
          ("GET", delivery_path("o-ready"), None),
          ("PATCH", f"{delivery_path('o-ready')}/driver", {"driver_id": "driver-001"})]


@pytest.mark.parametrize(("method", "path", "body"), ROUTES)
def test_anonymous_and_expired_callers_get_401(client, orders_path, auth_accounts, method, path, body):
    stored = orders_path.read_bytes()
    for headers in ({}, {"Authorization": f"Bearer {auth_accounts.expired_token}"}):
        response = client.request(method, path, headers=headers, json=body)
        assert (response.status_code, response.json()) == (401, {"detail": "Authentication required"})
        assert response.headers["www-authenticate"] == "Bearer"
    assert orders_path.read_bytes() == stored


@pytest.mark.parametrize(("method", "path", "body"), ROUTES)
@pytest.mark.parametrize("role", ["customer_a", "administrator"])
def test_customers_and_administrators_get_403(client, orders_path, auth_accounts, method, path, body, role):
    stored = orders_path.read_bytes()
    response = client.request(method, path, headers=auth_accounts.headers(role), json=body)
    assert (response.status_code, response.json()) == (403, {"detail": "Operation not permitted"})
    assert orders_path.read_bytes() == stored


@pytest.mark.parametrize(("method", "path", "body"), [
    (m, p.replace("restaurant-001", "restaurant-002").replace("o-ready", "o-other"), b) for m, p, b in ROUTES])
def test_managers_are_refused_at_restaurants_they_are_not_assigned_to(
    client, manager, orders_path, method, path, body
):
    stored = orders_path.read_bytes()
    response = client.request(method, path, headers=manager, json=body)
    assert (response.status_code, response.json()) == (403, {"detail": "Operation not permitted"})
    assert orders_path.read_bytes() == stored


def test_removing_an_assignment_takes_effect_without_signing_in_again(client, manager, orders_path, auth_accounts):
    staff = json.loads(auth_accounts.paths["staff"].read_text())
    for account in staff:
        if account["role"] == "restaurant_user":
            account["restaurant_ids"] = []
    auth_accounts.paths["staff"].write_text(json.dumps(staff), encoding="utf-8")

    assert create(client, manager).status_code == 403


# Persistence


def test_deliveries_survive_a_reload(client, manager, orders_path):
    created = create(client, manager).json()
    assign(client, manager, "driver-001")

    order = OrderRepository(orders_path).get_order("o-ready")

    assert order.delivery.id == created["id"]
    assert (order.delivery.status, order.delivery.driver.name) == ("driver_assigned", "Sam Patel")


def test_failed_replacement_leaves_the_store_unchanged(client, manager, orders_path, monkeypatch):
    stored = orders_path.read_bytes()

    def fail(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(os, "replace", fail)
    response = create(client, manager)

    assert (response.status_code, response.json()) == (500, {"detail": "Fulfillment data is unavailable"})
    assert orders_path.read_bytes() == stored
    assert sorted(p.name for p in orders_path.parent.iterdir() if p.name.startswith(".orders")) == []


@pytest.mark.parametrize(("status", "delivery"), [
    ("preparing", {"id": "d", "status": "pending"}),
    ("cancelled", {"id": "d", "status": "pending"}),
    ("ready", {"id": "d", "status": "driver_assigned"}),  # assigned without a driver
    ("ready", {"id": "d", "status": "pending", "driver": {"id": "driver-001", "name": "Sam"}}),
    ("ready", {"id": "d", "status": "en_route", "driver": {"id": "driver-001", "name": "Sam"}}),
    ("picked_up", None),
    ("delivered", {"id": "d", "status": "en_route", "driver": {"id": "driver-001", "name": "Sam"}}),
])
def test_contradictory_order_and_delivery_records_are_storage_errors(
    client, manager, m2_store_paths, auth_accounts, status, delivery
):
    m2_store_paths["orders"].write_text(json.dumps([_order("o1", status, delivery=delivery)]), encoding="utf-8")

    response = client.get(delivery_path("o1"), headers=manager)
    history = client.get("/customers/me/orders", headers=auth_accounts.headers("customer_a"))

    assert (response.status_code, response.json()) == (500, {"detail": "Fulfillment data is unavailable"})
    assert history.status_code == 500


def test_delivery_routes_are_documented():
    paths = TestClient(app).get("/openapi.json").json()["paths"]
    assert set(paths[DRIVERS.replace("restaurant-001", "{restaurant_id}")]) == {"get"}
    delivery = paths["/restaurants/{restaurant_id}/orders/{order_id}/delivery"]
    assert set(delivery) == {"get", "post"}
    assert set(delivery["post"]["responses"]) >= {"200", "201", "401", "403", "404", "409", "500"}
    driver = paths["/restaurants/{restaurant_id}/orders/{order_id}/delivery/driver"]
    assert set(driver["patch"]["responses"]) >= {"200", "401", "403", "404", "409", "422", "500"}


# Integration with the #151 order workflow (PR #185)


def test_checkout_through_delivery_completion_updates_customer_history_and_reports(
    client, manager, auth_accounts, m2_store_paths
):
    customer = auth_accounts.headers("customer_a")
    admin = auth_accounts.headers("administrator")
    assert client.put("/customers/me/cart", headers=customer).status_code == 201
    added = client.post("/customers/me/cart/items", headers=customer,
                        json={"restaurant_id": "restaurant-001", "item_id": "item-001", "quantity": 2})
    assert added.status_code == 200
    cart = added.json()
    purchased = client.post("/customers/me/checkout", headers=customer,
                            json={"cart_id": cart["id"], "cart_revision": cart["revision"]})
    assert purchased.status_code == 201
    order = purchased.json()["order"]
    assert (order["status"], order["total"]) == ("pending", "25.00")
    status_path = f"{R}/orders/{order['id']}/status"

    # Before Ready, the delivery cannot be created.
    assert create(client, manager, order["id"]).status_code == 409
    for target in ("confirmed", "preparing", "ready"):
        assert client.patch(status_path, headers=manager, json={"status": target}).json()["status"] == target

    created = create(client, manager, order["id"])
    assigned = assign(client, manager, "driver-003", order_id=order["id"])

    assert (created.status_code, assigned.status_code) == (201, 200)
    staff_view = client.get(f"{R}/orders/{order['id']}", headers=manager).json()
    mine = client.get(f"/customers/me/orders/{order['id']}", headers=customer).json()
    assert staff_view == mine
    assert (mine["status"], mine["delivery_status"], mine["driver_name"]) == ("ready", "driver_assigned", "Jordan Lee")
    # A Ready order with a delivery can no longer be cancelled by anyone.
    stored = m2_store_paths["orders"].read_bytes()
    assert client.patch(f"/customers/me/orders/{order['id']}/status", headers=customer,
                        json={"status": "cancelled"}).status_code == 409
    assert client.patch(status_path, headers=manager, json={"status": "cancelled"}).status_code == 409
    assert m2_store_paths["orders"].read_bytes() == stored

    # The report must use the saved purchase even after a manager changes the live menu.
    edited = client.patch(f"{R}/menu/items/item-001", headers=manager,
                          json={"name": "Seasonal bowl", "price": "19.00"})
    assert edited.status_code == 200
    assert (edited.json()["name"], edited.json()["price"]) == ("Seasonal bowl", "19.00")
    reports = "/admin/reports"
    delivered_revenue = [{"restaurant_id": "restaurant-001", "restaurant_name": "Cedar Bowl", "revenue": "25.00"}]

    # Both customer tracking and reports must reflect each committed transition.
    for target, order_status in (("en_route", "picked_up"), ("delivered", "delivered")):
        response = client.patch(f"{delivery_path(order['id'])}/status", headers=manager, json={"status": target})
        assert response.status_code == 200
        assert response.json() == {**assigned.json(), "status": target, "order_status": order_status}
        expected = {**order, "status": order_status, "delivery_status": target, "driver_name": "Jordan Lee"}
        assert client.get("/customers/me/orders", headers=customer).json() == [expected]
        assert client.get(f"/customers/me/orders/{order['id']}", headers=customer).json() == expected
        other = auth_accounts.headers("customer_b")
        assert client.get("/customers/me/orders", headers=other).json() == []
        assert client.get(f"/customers/me/orders/{order['id']}", headers=other).status_code == 404

        counts = client.get(f"{reports}/order-counts-by-status", headers=admin)
        assert counts.status_code == 200
        assert [row for row in counts.json() if row["count"]] == [{"status": order_status, "count": 1}]
        revenue = client.get(f"{reports}/restaurant-revenue", headers=admin)
        assert (revenue.status_code, revenue.json()) == (200, delivered_revenue if target == "delivered" else [])

    items = client.get(f"{reports}/most-ordered-items", headers=admin)
    assert (items.status_code, items.json()) == (200, [
        {"restaurant_id": "restaurant-001", "restaurant_name": "Cedar Bowl",
         "item_id": "item-001", "item_name": "Vegetable bowl", "quantity": 2}
    ])

    stored = m2_store_paths["orders"].read_bytes()
    stale = client.patch(f"{delivery_path(order['id'])}/status", headers=manager, json={"status": "en_route"})
    assert stale.status_code == 409
    assert m2_store_paths["orders"].read_bytes() == stored


@pytest.mark.parametrize(("initial_order", "initial_delivery", "target", "expected_order"), [
    ("ready", "driver_assigned", "en_route", "picked_up"),
    ("picked_up", "en_route", "delivered", "delivered"),
])
def test_progress_recovers_from_failed_replace_and_replays_without_writing(
    client, manager, m2_store_paths, auth_accounts, monkeypatch, initial_order, initial_delivery, target, expected_order
):
    path = m2_store_paths["orders"]
    delivery = {"id": "d1", "status": initial_delivery, "driver": {"id": "driver-002", "name": "Saved name"}}
    original = _order("o1", initial_order, delivery=delivery)
    path.write_text(json.dumps([original]), encoding="utf-8")
    stored = path.read_bytes()
    endpoint = f"{delivery_path('o1')}/status"

    admin = auth_accounts.headers("administrator")

    def assert_reports(order_status):
        counts = client.get("/admin/reports/order-counts-by-status", headers=admin).json()
        assert [row for row in counts if row["count"]] == [{"status": order_status, "count": 1}]
        revenue = client.get("/admin/reports/restaurant-revenue", headers=admin).json()
        expected = [{"restaurant_id": "restaurant-001", "restaurant_name": "Cedar Bowl", "revenue": "25.00"}]
        assert revenue == (expected if order_status == "delivered" else [])

    def fail_replace(src, dst):
        raise OSError("replacement failed")

    with monkeypatch.context() as failure:
        failure.setattr(os, "replace", fail_replace)
        failed = client.patch(endpoint, headers=manager, json={"status": target})
    assert (failed.status_code, failed.json()) == (500, {"detail": "Fulfillment data is unavailable"})
    assert path.read_bytes() == stored
    assert not list(path.parent.glob(f".{path.name}.*.tmp"))
    assert OrderRepository(path).get_order("o1").model_dump(mode="json") == original
    assert_reports(initial_order)

    retry = client.patch(endpoint, headers=manager, json={"status": target})
    expected_delivery = {**delivery, "status": target}
    assert retry.status_code == 200
    assert retry.json() == {**expected_delivery, "order_id": "o1", "order_status": expected_order}
    assert OrderRepository(path).get_order("o1").model_dump(mode="json") == {
        **original, "status": expected_order, "delivery": expected_delivery}

    # Replay after a lost success response must work even if storage cannot write.
    monkeypatch.setattr(os, "replace", fail_replace)
    repeat = client.patch(endpoint, headers=manager, json={"status": target})
    assert (repeat.status_code, repeat.json()) == (200, retry.json())
    assert_reports(expected_order)


@pytest.mark.parametrize(("order_id", "target", "status", "detail"), [
    ("o-ready", "en_route", 409, "Invalid delivery transition"),
    ("o-ready", "delivered", 409, "Invalid delivery transition"),
    ("o-cancelled", "delivered", 404, "Delivery not found"),
    ("o-preparing", "en_route", 404, "Delivery not found"),
    ("o-other", "en_route", 404, "Order not found"),
    ("unknown", "en_route", 404, "Order not found"),
])
def test_progress_rejects_ineligible_or_unavailable_delivery(
    client, manager, orders_path, order_id, target, status, detail
):
    assert create(client, manager).status_code == 201
    if target == "delivered":
        assert assign(client, manager).status_code == 200
    stored = orders_path.read_bytes()
    response = client.patch(f"{delivery_path(order_id)}/status", headers=manager, json={"status": target})
    assert (response.status_code, response.json()) == (status, {"detail": detail})
    assert orders_path.read_bytes() == stored


@pytest.mark.parametrize("body", [{}, {"status": "picked_up"}, {"status": "en_route", "driver_id": "driver-001"}])
def test_progress_requires_exact_target_body(client, manager, orders_path, body):
    stored = orders_path.read_bytes()
    response = client.patch(f"{delivery_path('o-ready')}/status", headers=manager, json=body)
    assert response.status_code == 422
    assert orders_path.read_bytes() == stored
