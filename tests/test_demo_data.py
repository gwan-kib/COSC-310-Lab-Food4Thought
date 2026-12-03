"""Check the M3 demonstration data seeded by Food4Thought's demo setup (#162).
A fresh demo directory gets the demo customer's orders in each fulfillment stage, so reports,
My Orders and delivery assignment have something to show; restarts never reseed or overwrite.
"""

import json

import pytest
from fastapi.testclient import TestClient

from app.repositories.order import OrderRepository
from app.scripts.run_demo import create_demo_app


@pytest.fixture
def demo(tmp_path):
    directory = tmp_path / "demo"
    client = TestClient(create_demo_app(directory), base_url="http://127.0.0.1")
    accounts = client.get("/demo-accounts").json()
    headers = {}
    for role, account in accounts.items():
        login = client.post("/auth/login", json={"email": account["email"], "password": account["password"]})
        headers[role] = {"Authorization": f"Bearer {login.json()['access_token']}"}
    return directory, client, headers


def test_first_start_seeds_valid_orders_for_the_demo_customer(demo):
    directory, client, headers = demo
    orders = OrderRepository(directory / "orders.json").list_orders()
    customer = client.get("/customers/me", headers=headers["customer"]).json()

    assert {order.customer_id for order in orders} == {customer["id"]}
    assert [order.status for order in orders] == [
        "delivered", "cancelled", "delivered", "picked_up", "ready", "pending"]
    mine = client.get("/customers/me/orders", headers=headers["customer"]).json()
    assert [order["id"] for order in mine] == [order.id for order in orders]


def test_history_keeps_an_old_address_and_old_price(demo):
    _, client, headers = demo
    customer = client.get("/customers/me", headers=headers["customer"]).json()
    first = client.get("/customers/me/orders/demo-order-001", headers=headers["customer"]).json()
    menu = {item["id"]: item for item in client.get("/restaurants/restaurant-001/menu").json()["items"]}

    assert first["delivery_address"] != customer["delivery_address"]
    assert first["items"][0]["unit_price"] != menu[first["items"][0]["item_id"]]["price"]
    assert (first["delivery_status"], first["driver_name"]) == ("delivered", "Sam Patel")


def test_reports_have_revenue_items_and_every_status(demo):
    _, client, headers = demo
    admin = headers["administrator"]

    revenue = client.get("/admin/reports/restaurant-revenue", headers=admin).json()
    counts = {row["status"]: row["count"] for row in client.get(
        "/admin/reports/order-counts-by-status", headers=admin).json()}

    assert [(row["restaurant_id"], row["revenue"]) for row in revenue] == [
        ("restaurant-002", "28.50"), ("restaurant-001", "23.00")]
    assert counts == {"pending": 1, "confirmed": 0, "preparing": 0, "ready": 1,
                      "picked_up": 1, "delivered": 2, "cancelled": 1}
    assert client.get("/admin/reports/most-ordered-items", headers=admin).json()


def test_manager_can_create_a_delivery_and_assign_a_driver_for_the_ready_order(demo):
    _, client, headers = demo
    manager = headers["restaurant_user"]
    path = "/restaurants/restaurant-001/orders/demo-order-005/delivery"

    assert client.get("/restaurants/restaurant-001/drivers", headers=manager).status_code == 200
    assert client.post(path, headers=manager).status_code == 201
    assigned = client.patch(f"{path}/driver", headers=manager, json={"driver_id": "driver-002"})
    assert (assigned.status_code, assigned.json()["status"]) == (200, "driver_assigned")


def test_restart_keeps_changes_and_never_reseeds(demo):
    directory, client, headers = demo
    manager = headers["restaurant_user"]
    client.post("/restaurants/restaurant-001/orders/demo-order-005/delivery", headers=manager)
    changed = (directory / "orders.json").read_bytes()

    create_demo_app(directory)

    assert (directory / "orders.json").read_bytes() == changed


def test_existing_orders_are_never_replaced_by_seed_data(tmp_path):
    directory = tmp_path / "demo"
    directory.mkdir()
    (directory / "orders.json").write_text("[]\n", encoding="utf-8")

    create_demo_app(directory)

    assert json.loads((directory / "orders.json").read_text()) == []


# Failed first starts (#180 review): the order store appears only once it is complete.


def _seed_count(directory):
    return len(json.loads((directory / "orders.json").read_text()))


def test_failed_account_setup_leaves_no_order_store_and_a_restart_seeds_fully(tmp_path, monkeypatch):
    import app.scripts.run_demo as run_demo
    directory = tmp_path / "demo"

    def fail(presets):
        raise run_demo.StorageFailure("simulated provisioning failure")

    with monkeypatch.context() as patch:
        patch.setattr(run_demo, "_seed_demo_accounts", fail)
        with pytest.raises(run_demo.StorageFailure):
            create_demo_app(directory)
    assert not (directory / "orders.json").exists()

    create_demo_app(directory)

    assert _seed_count(directory) == 6


def test_failed_order_write_leaves_no_partial_store_and_a_restart_seeds_fully(tmp_path, monkeypatch):
    import os
    from pathlib import Path

    import app.scripts.run_demo as run_demo
    directory = tmp_path / "demo"
    real_replace = os.replace

    def fail_orders(source, target, *args, **kwargs):
        # Fail the first write that holds seed orders, wherever it happens in setup.
        if str(target).endswith("orders.json") and b"demo-order" in Path(source).read_bytes():
            raise OSError("disk full")
        return real_replace(source, target, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", fail_orders)
        with pytest.raises(run_demo.StorageFailure):
            create_demo_app(directory)
    assert not (directory / "orders.json").exists()
    assert not [p for p in directory.iterdir() if p.name.startswith(".orders.json")]

    create_demo_app(directory)

    assert _seed_count(directory) == 6
    OrderRepository(directory / "orders.json").list_orders()  # the store is valid
