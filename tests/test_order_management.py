"""Exercise restaurant fulfillment and customer cancellation against isolated JSON stores."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

import pytest
from fastapi.testclient import TestClient

from app.api.auth import get_now, require_active_customer
from app.main import app
from app.repositories.order import OrderDataError, OrderRepository
from app.schemas.customer import Principal
from app.schemas.order import Order, OrderView, PurchaseSnapshot

QUEUE = "/restaurants/restaurant-001/orders"
MINE = "/customers/me/orders"


@pytest.fixture
def client(auth_accounts, monkeypatch):
    monkeypatch.setitem(app.dependency_overrides, get_now, lambda: auth_accounts.now)
    with TestClient(app) as http:
        yield http


@pytest.fixture
def seed(m2_store_paths):
    example = Path(__file__).resolve().parents[1] / "docs/examples/m2.json"
    purchase = json.loads(example.read_text(encoding="utf-8"))["checkout_response"]["order"]

    def save(order_id="o1", status="placed", **fields):
        # Picked Up and Delivered orders always carry their matching delivery (#152).
        stage = {"picked_up": "en_route", "delivered": "delivered"}.get(status)
        delivery = {"delivery": {"id": f"delivery-{order_id}", "status": stage,
                                 "driver": {"id": "driver-001", "name": "Sam Patel"}}} if stage else {}
        order = Order.model_validate(purchase | {"id": order_id, "source_cart_id": order_id,
                                                 "status": status} | delivery | fields)
        OrderRepository().save_order(order)
        return order

    return save


def receipt_of(order, **changes):
    """The customer/staff receipt expected for a saved order: the snapshot plus the
    customer-facing delivery fields, never the stored delivery record (#152)."""
    record = order.model_dump(mode="json", exclude={"delivery"})
    delivery = order.delivery
    return record | {"delivery_status": delivery.status if delivery else None,
                     "driver_name": delivery.driver.name if delivery and delivery.driver else None} | changes


def test_shared_order_view_projects_the_saved_purchase_and_normalizes_legacy(seed):
    legacy = seed()
    receipt = OrderView.of(legacy)
    assert receipt.model_dump(mode="json") == receipt_of(legacy, status="pending")


def test_restaurant_queue_filters_in_saved_order_and_normalizes_legacy(client, seed, auth_accounts):
    manager = auth_accounts.headers("restaurant_user")
    first = seed()
    seed("foreign", restaurant_id="restaurant-002")
    second = seed("done", "delivered", customer_id="customer-002")
    before = auth_accounts.paths["orders"].read_bytes()
    expected = [receipt_of(first, status="pending"), receipt_of(second)]
    response = client.get(QUEUE, headers=manager)
    assert (response.status_code, response.json()) == (200, expected)
    for receipt in expected:
        assert client.get(f"{QUEUE}/{receipt['id']}", headers=manager).json() == receipt
    assert auth_accounts.paths["orders"].read_bytes() == before


@pytest.mark.parametrize(("method", "path", "body"), [
    ("GET", QUEUE, None), ("GET", f"{QUEUE}/o1", None),
    ("PATCH", f"{QUEUE}/o1/status", {"status": "confirmed"}),
])
def test_restaurant_routes_require_current_assignment(client, seed, auth_accounts, method, path, body):
    seed()
    seed("foreign", restaurant_id="restaurant-002")
    def request(account, url):
        return client.request(method, url, headers=auth_accounts.headers(account) if account else {},
                              json=body)
    assert request(None, path).status_code == 401
    for account in ("administrator", "customer_a"):
        assert request(account, path).status_code == 403
    assert request("restaurant_user", path.replace("restaurant-001", "restaurant-002")).status_code == 403
    if "o1" in path:
        for order_id in ("foreign", "absent"):
            response = request("restaurant_user", path.replace("o1", order_id))
            assert (response.status_code, response.json()) == (404, {"detail": "Order not found"})
    staff = json.loads(auth_accounts.paths["staff"].read_bytes())
    next(s for s in staff if s["role"] == "restaurant_user")["restaurant_ids"] = []
    auth_accounts.paths["staff"].write_text(json.dumps(staff))
    assert request("restaurant_user", path).status_code == 403


def test_staff_progression_reloads_and_retries_without_another_write(client, seed, auth_accounts, monkeypatch):
    order = seed()
    manager = auth_accounts.headers("restaurant_user")
    url = f"{QUEUE}/{order.id}/status"
    def patch(status):
        return client.patch(url, headers=manager, json={"status": status})
    assert patch("ready").status_code == 409
    for target in ("confirmed", "preparing", "ready"):
        response = patch(target)
        assert (response.status_code, response.json()["status"]) == (200, target)
        assert OrderRepository().get_order(order.id).status == target
        with monkeypatch.context() as scoped:
            scoped.setattr(OrderRepository, "replace_order", lambda *args: pytest.fail("repeat wrote"))
            assert patch(target).json() == response.json()
    assert patch("confirmed").status_code == 409
    assert OrderRepository().get_order(order.id).status == "ready"


@pytest.mark.parametrize("start", ["placed", "pending", "confirmed"])
@pytest.mark.parametrize("actor", ["customer_a", "restaurant_user"])
def test_eligible_cancellation_and_retry(client, seed, auth_accounts, monkeypatch, start, actor):
    seed(status=start)
    url = f"{MINE if actor == 'customer_a' else QUEUE}/o1/status"
    def cancel():
        return client.patch(url, headers=auth_accounts.headers(actor), json={"status": "cancelled"})
    assert cancel().status_code == 200
    monkeypatch.setattr(OrderRepository, "replace_order", lambda *args: pytest.fail("retry wrote"))
    assert cancel().json()["status"] == "cancelled"


@pytest.mark.parametrize("start", ["preparing", "ready", "picked_up", "delivered"])
def test_cancellation_rejected_after_preparation(client, seed, auth_accounts, start):
    seed(status=start)
    before = auth_accounts.paths["orders"].read_bytes()
    for path, account in [(MINE, "customer_a"), (QUEUE, "restaurant_user")]:
        response = client.patch(f"{path}/o1/status", headers=auth_accounts.headers(account),
                                json={"status": "cancelled"})
        assert response.status_code == 409
    assert auth_accounts.paths["orders"].read_bytes() == before


@pytest.mark.parametrize("terminal", ["delivered", "cancelled"])
def test_terminal_orders_remain_retrievable_and_cannot_advance(client, seed, auth_accounts, terminal):
    seed(status=terminal)
    manager = auth_accounts.headers("restaurant_user")
    before = auth_accounts.paths["orders"].read_bytes()
    for target in ("confirmed", "preparing", "ready"):
        assert client.patch(f"{QUEUE}/o1/status", headers=manager, json={"status": target}).status_code == 409
    for path, account in [(QUEUE, "restaurant_user"), (MINE, "customer_a")]:
        headers = auth_accounts.headers(account)
        assert client.get(path, headers=headers).json()[0]["status"] == terminal
        assert client.get(f"{path}/o1", headers=headers).json()["status"] == terminal
    assert auth_accounts.paths["orders"].read_bytes() == before


def test_customer_cancellation_authorization_and_body_validation(client, seed, auth_accounts):
    seed()
    url = f"{MINE}/o1/status"
    body = {"status": "cancelled"}
    before = auth_accounts.paths["orders"].read_bytes()
    assert client.patch(url, json=body).status_code == 401
    for actor in ("administrator", "restaurant_user"):
        assert client.patch(url, headers=auth_accounts.headers(actor), json=body).status_code == 403
    for order_id in ("absent", "o1"):
        response = client.patch(f"{MINE}/{order_id}/status", headers=auth_accounts.headers("customer_b"), json=body)
        assert (response.status_code, response.json()) == (404, {"detail": "Order not found"})
    owner = auth_accounts.headers("customer_a")
    for invalid in ({"status": "ready"}, body | {"customer_id": "customer-001"}, {}):
        assert client.patch(url, headers=owner, json=invalid).status_code == 422
    for invalid in ({"status": "picked_up"}, {"status": "delivered"}, body | {"restaurant_id": "elsewhere"}):
        assert client.patch(f"{QUEUE}/o1/status", headers=auth_accounts.headers("restaurant_user"),
                            json=invalid).status_code == 422
    customers = json.loads(auth_accounts.paths["customers"].read_bytes())
    customers[0]["status"] = "inactive"
    auth_accounts.paths["customers"].write_text(json.dumps(customers))
    assert client.patch(url, headers=owner, json=body).status_code == 403
    assert client.get(f"{MINE}/o1", headers=owner).status_code == 200
    assert auth_accounts.paths["orders"].read_bytes() == before


def test_deactivation_after_precheck_returns_the_same_denial(client, seed, auth_accounts, monkeypatch):
    order = seed()
    owner = auth_accounts.headers("customer_a")
    assert client.post("/customers/me/deactivate", headers=owner).status_code == 200
    url = f"{MINE}/{order.id}/status"
    denied = client.patch(url, headers=owner, json={"status": "cancelled"})
    assert (denied.status_code, denied.json()) == (403, {"detail": "Customer is inactive"})
    # A request that passed the route check before deactivation must recheck under the lock.
    monkeypatch.setitem(app.dependency_overrides, require_active_customer,
                        lambda: Principal(account_id=order.customer_id, role="customer"))
    raced = client.patch(url, headers=owner, json={"status": "cancelled"})
    assert (raced.status_code, raced.json()) == (denied.status_code, denied.json())
    assert OrderRepository().get_order(order.id) == order


def test_real_checkout_and_cancellation_preserve_saved_purchase_after_reload(client, auth_accounts):
    owner = auth_accounts.headers("customer_a")
    manager = auth_accounts.headers("restaurant_user")
    cart_url = "/customers/me/cart"
    assert client.put(cart_url, headers=owner).status_code == 201
    cart = client.post(f"{cart_url}/items", headers=owner, json={
        "restaurant_id": "restaurant-001", "item_id": "item-001", "quantity": 2}).json()
    attempt = {"cart_id": cart["id"], "cart_revision": cart["revision"]}
    checkout = client.post("/customers/me/checkout", headers=owner, json=attempt)
    assert checkout.status_code == 201
    receipt = checkout.json()["order"]
    order_id = receipt["id"]
    original = OrderRepository().get_order(order_id).model_dump(include=set(PurchaseSnapshot.model_fields))
    assert client.patch("/customers/me", headers=owner, json={"delivery_address": "Later address"}).status_code == 200
    assert client.patch("/restaurants/restaurant-001/menu/items/item-001", headers=manager,
                        json={"price": "20.00"}).status_code == 200
    cancelled = client.patch(f"{MINE}/{order_id}/status", headers=owner, json={"status": "cancelled"})
    expected = receipt | {"status": "cancelled"}
    assert (cancelled.status_code, cancelled.json()) == (200, expected)
    reloaded = OrderRepository(auth_accounts.paths["orders"]).get_order(order_id)
    assert reloaded.status == "cancelled"
    assert reloaded.model_dump(include=set(PurchaseSnapshot.model_fields)) == original
    with TestClient(app) as fresh:
        for path, headers in [(QUEUE, manager), (MINE, owner)]:
            assert fresh.get(path, headers=headers).json() == [expected]
            assert fresh.get(f"{path}/{order_id}", headers=headers).json() == expected
        replay = fresh.post("/customers/me/checkout", headers=owner, json=attempt)
        assert (replay.status_code, replay.json()) == (200, {"order": expected, "cart_reset_pending": False})


def test_preparation_and_cancellation_have_one_winner(client, seed, auth_accounts):
    seed(status="confirmed")
    barrier = Barrier(2)
    def change(path, account, target):
        barrier.wait(timeout=5)
        response = client.patch(f"{path}/o1/status", headers=auth_accounts.headers(account), json={"status": target})
        return response.status_code, target
    with ThreadPoolExecutor(max_workers=2) as workers:
        prepare = workers.submit(change, QUEUE, "restaurant_user", "preparing")
        cancel = workers.submit(change, MINE, "customer_a", "cancelled")
        results = sorted([prepare.result(), cancel.result()])
    assert [status for status, target in results] == [200, 409]
    assert OrderRepository().get_order("o1").status == results[0][1]


@pytest.mark.parametrize("change", [{"delivery_address": "Wrong address"}, {"source_cart_revision": 123},
                                    {"id": "unknown"}, {"status": "unknown"}])
def test_replace_order_rejects_changed_purchase_or_invalid_record(seed, auth_accounts, change):
    order = seed()
    before = auth_accounts.paths["orders"].read_bytes()
    with pytest.raises(OrderDataError):
        OrderRepository().replace_order(order.model_copy(update=change))
    assert auth_accounts.paths["orders"].read_bytes() == before


def test_failed_status_save_leaves_prior_order(client, seed, auth_accounts, monkeypatch):
    order = seed()
    def fail(*args):
        raise OSError("simulated write failure")
    monkeypatch.setattr("app.repositories.order.os.replace", fail)
    response = client.patch(f"{QUEUE}/o1/status", headers=auth_accounts.headers("restaurant_user"),
                            json={"status": "confirmed"})
    assert response.status_code == 500
    assert OrderRepository().get_order(order.id) == order
