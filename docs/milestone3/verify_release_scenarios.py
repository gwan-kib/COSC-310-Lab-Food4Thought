"""Prove all five M3 evaluator scenarios against a fresh archive-only deployment.
The browser signs in using shipped demo presets and exercises the public proxy.
"""

from contextlib import ExitStack
from decimal import Decimal

from playwright.sync_api import sync_playwright

from docker_smoke import sign_in


URL = "http://127.0.0.1:8080"
RESTAURANT = "/restaurants/restaurant-001"
ITEM = f"{RESTAURANT}/menu/items/item-001"
ORDERS = "/customers/me/orders"
REPORTS = "/admin/reports"
CART = "/customers/me/cart"
CHECKOUT = "/customers/me/checkout"


def actor(browser, stack, preset):
    context = browser.new_context()
    stack.callback(context.close)
    page = context.new_page()
    headers = sign_in(page, URL, preset)

    def request(method, path, expected=200, body=None):
        response = page.request.fetch(URL + path, method=method, headers=headers, data=body)
        statuses = expected if isinstance(expected, tuple) else (expected,)
        assert response.status in statuses, f"{method} {path}: HTTP {response.status}, expected {statuses}"
        return response.json()

    return request


def add_bowl(customer):
    customer("PUT", CART, (200, 201))
    cart = customer("POST", f"{CART}/items", body={
        "restaurant_id": "restaurant-001", "item_id": "item-001", "quantity": 1,
    })
    return {"cart_id": cart["id"], "cart_revision": cart["revision"]}


def revenue(admin):
    rows = admin("GET", f"{REPORTS}/restaurant-revenue")
    return {row["restaurant_id"]: Decimal(row["revenue"]) for row in rows}


def counts(admin):
    rows = admin("GET", f"{REPORTS}/order-counts-by-status")
    return {row["status"]: row["count"] for row in rows}


def bowl_quantity(admin):
    rows = admin("GET", f"{REPORTS}/most-ordered-items")
    return next(row["quantity"] for row in rows
                if (row["restaurant_id"], row["item_id"]) == ("restaurant-001", "item-001"))


def run_scenarios(customer, manager, admin):
    starting_revenue = revenue(admin)
    starting_counts = counts(admin)
    starting_quantity = bowl_quantity(admin)
    purchase = customer("POST", CHECKOUT, 201, add_bowl(customer))["order"]
    assert purchase["status"] == "pending"
    staff_order = f"{RESTAURANT}/orders/{purchase['id']}"
    receipt = f"{ORDERS}/{purchase['id']}"
    for status in ("confirmed", "preparing", "ready"):
        assert manager("PATCH", f"{staff_order}/status", body={"status": status})["status"] == status

    delivery = f"{staff_order}/delivery"
    driver = manager("GET", f"{RESTAURANT}/drivers")[0]
    assert manager("POST", delivery, 201)["status"] == "pending"
    assert manager("PATCH", f"{delivery}/driver", body={"driver_id": driver["id"]})["driver"] == driver
    assert manager("PATCH", f"{delivery}/status", body={"status": "en_route"})["status"] == "en_route"
    picked_up = customer("GET", receipt)
    assert (picked_up["status"], picked_up["delivery_status"], picked_up["driver_name"]) == (
        "picked_up", "en_route", driver["name"],
    )
    assert revenue(admin) == starting_revenue
    assert manager("PATCH", f"{delivery}/status", body={"status": "delivered"})["status"] == "delivered"
    assert customer("GET", receipt) == {
        **purchase, "status": "delivered", "delivery_status": "delivered", "driver_name": driver["name"],
    }
    assert revenue(admin)["restaurant-001"] == starting_revenue["restaurant-001"] + Decimal(purchase["total"])
    assert counts(admin) == {**starting_counts, "delivered": starting_counts["delivered"] + 1}
    assert bowl_quantity(admin) == starting_quantity + 1
    print("PASS standard fulfillment, tracking and all three reports")

    attempt = add_bowl(customer)
    before = customer("GET", ORDERS)
    manager("PATCH", ITEM, body={"available": False})
    rejected = customer("POST", CHECKOUT, 409, attempt)
    assert rejected["detail"] == "Menu item is unavailable" and customer("GET", ORDERS) == before
    assert customer("GET", CART)["items"][0]["available"] is False
    manager("PATCH", ITEM, body={"available": True})
    print("PASS current availability and rejected checkout")

    original = f"{ORDERS}/demo-order-001"
    old = customer("GET", original)
    manager("PATCH", ITEM, body={"price": "15.00"})
    assert customer("GET", CART)["total"] == "15.00"
    new = customer("POST", CHECKOUT, 201, attempt)["order"]
    assert new["total"] == "15.00" and new["items"][0]["unit_price"] == "15.00"
    assert old["total"] == "23.00" and customer("GET", original) == old
    print("PASS live repricing and historical receipt")

    address = "66 Archive Way, Kelowna"
    assert customer("PATCH", "/customers/me", body={"delivery_address": address})["delivery_address"] == address
    assert customer("POST", CHECKOUT, 201, add_bowl(customer))["order"]["delivery_address"] == address
    assert old["delivery_address"] == "12 Old Street, Kelowna" and customer("GET", original) == old
    print("PASS new delivery address and historical snapshot")

    cancelled = customer("PATCH", f"{ORDERS}/demo-order-006/status", body={"status": "cancelled"})
    assert cancelled["status"] == "cancelled"
    assert customer("GET", f"{ORDERS}/demo-order-006") == cancelled
    customer("PATCH", f"{original}/status", 409, {"status": "cancelled"})
    manager("PATCH", f"{RESTAURANT}/orders/demo-order-001/status", 409, {"status": "preparing"})
    assert customer("GET", original) == old
    print("PASS eligible cancellation and rejected terminal transitions")


if __name__ == "__main__":
    with sync_playwright() as playwright, ExitStack() as stack:
        browser = playwright.chromium.launch()
        stack.callback(browser.close)
        run_scenarios(
            actor(browser, stack, "Demo customer"),
            actor(browser, stack, "Demo manager"),
            actor(browser, stack, "Demo administrator"),
        )
