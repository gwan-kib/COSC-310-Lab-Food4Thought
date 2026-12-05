"""Audit every Food4Thought API operation against the role and ownership matrix (#160).
Each documented operation must appear in MATRIX, so a new route cannot ship without a decision.
Direct requests check anonymous, expired, wrong-role, inactive-customer and other-restaurant
callers get the agreed 401/403 errors without changing any store, and allowed roles get through.
"""

import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api.auth import get_now
from app.main import app

R1, R2 = "restaurant-001", "restaurant-002"  # the fixture manager is assigned to R1 only

PUBLIC = "public"
CUSTOMER = "customer"                # any customer, including an inactive one (read-only)
ACTIVE_CUSTOMER = "active_customer"  # an active customer; inactive customers get 403
MANAGER = "assigned_restaurant_user"  # a restaurant user assigned to the restaurant in the path
ADMIN = "administrator"
SIGNED_IN = "any_signed_in"  # any valid session, whatever its role (#177)

MATRIX = {
    ("get", "/health"): PUBLIC,
    ("get", "/restaurants"): PUBLIC,
    ("get", "/restaurants/{restaurant_id}"): PUBLIC,
    ("get", "/restaurants/{restaurant_id}/menu"): PUBLIC,
    ("post", "/customers"): PUBLIC,
    ("post", "/auth/login"): PUBLIC,
    ("get", "/auth/session"): SIGNED_IN,
    ("post", "/restaurants"): ADMIN,
    ("patch", "/restaurants/{restaurant_id}"): MANAGER,
    ("post", "/restaurants/{restaurant_id}/menu/items"): MANAGER,
    ("delete", "/restaurants/{restaurant_id}/menu/items/{item_id}"): MANAGER,
    ("patch", "/restaurants/{restaurant_id}/menu/items/{item_id}"): MANAGER,
    ("get", "/customers/me"): CUSTOMER,
    ("patch", "/customers/me"): ACTIVE_CUSTOMER,
    # Deactivating an already-inactive account is an allowed no-op (AUTH_DESIGN).
    ("post", "/customers/me/deactivate"): CUSTOMER,
    ("get", "/customers/me/cart"): CUSTOMER,
    ("put", "/customers/me/cart"): ACTIVE_CUSTOMER,
    ("post", "/customers/me/cart/items"): ACTIVE_CUSTOMER,
    ("delete", "/customers/me/cart/items"): ACTIVE_CUSTOMER,
    ("patch", "/customers/me/cart/items/{item_id}"): ACTIVE_CUSTOMER,
    ("delete", "/customers/me/cart/items/{item_id}"): ACTIVE_CUSTOMER,
    ("post", "/customers/me/checkout"): ACTIVE_CUSTOMER,
    ("get", "/customers/me/orders"): CUSTOMER,
    ("get", "/customers/me/orders/{order_id}"): CUSTOMER,
    ("get", "/admin/reports/restaurant-revenue"): ADMIN,
    ("get", "/admin/reports/most-ordered-items"): ADMIN,
    ("get", "/admin/reports/order-counts-by-status"): ADMIN,
    ("get", "/restaurants/{restaurant_id}/drivers"): MANAGER,
    ("post", "/restaurants/{restaurant_id}/orders/{order_id}/delivery"): MANAGER,
    ("get", "/restaurants/{restaurant_id}/orders/{order_id}/delivery"): MANAGER,
    ("patch", "/restaurants/{restaurant_id}/orders/{order_id}/delivery/driver"): MANAGER,
    ("patch", "/restaurants/{restaurant_id}/orders/{order_id}/delivery/status"): MANAGER,
    # The #151 order workflow (PR #185).
    ("get", "/restaurants/{restaurant_id}/orders"): MANAGER,
    ("get", "/restaurants/{restaurant_id}/orders/{order_id}"): MANAGER,
    ("patch", "/restaurants/{restaurant_id}/orders/{order_id}/status"): MANAGER,
    ("patch", "/customers/me/orders/{order_id}/status"): ACTIVE_CUSTOMER,
}

# A valid body for each operation that takes one, so refusals are about identity, not input.
BODIES = {
    ("post", "/restaurants"): {"name": "Audit Cafe", "cuisine": "Cafe", "description": "Audit"},
    ("patch", "/restaurants/{restaurant_id}"): {"description": "Audited"},
    ("post", "/restaurants/{restaurant_id}/menu/items"): {
        "name": "Audit soup", "description": "Soup", "price": "5.00"},
    ("patch", "/restaurants/{restaurant_id}/menu/items/{item_id}"): {"price": "12.75"},
    ("post", "/customers"): {"name": "Audit Person", "email": "audit@example.invalid",
                             "password": "audit-password", "delivery_address": "1 Audit Road"},
    ("post", "/auth/login"): {"email": "nobody@example.invalid", "password": "wrong-password"},
    ("patch", "/customers/me"): {"name": "Audited Name"},
    ("post", "/customers/me/cart/items"): {"restaurant_id": R1, "item_id": "item-001", "quantity": 1},
    ("patch", "/customers/me/cart/items/{item_id}"): {"quantity": 1},
    ("post", "/customers/me/checkout"): {"cart_id": "cart-x", "cart_revision": 1},
    ("patch", "/restaurants/{restaurant_id}/orders/{order_id}/delivery/driver"): {"driver_id": "driver-001"},
    ("patch", "/restaurants/{restaurant_id}/orders/{order_id}/delivery/status"): {"status": "en_route"},
    ("patch", "/restaurants/{restaurant_id}/orders/{order_id}/status"): {"status": "ready"},
    ("patch", "/customers/me/orders/{order_id}/status"): {"status": "cancelled"},
}

ROLE_KEYS = {CUSTOMER: "customer_a", ADMIN: "administrator", MANAGER: "restaurant_user"}
REFUSED = (403, {"detail": "Operation not permitted"})
OPERATIONS = sorted(MATRIX)
PROTECTED = [key for key in OPERATIONS if MATRIX[key] != PUBLIC]
RESTAURANT_SCOPED = [key for key in OPERATIONS if MATRIX[key] == MANAGER]


def concrete(path, restaurant=R1):
    return (path.replace("{restaurant_id}", restaurant).replace("{item_id}", "item-001")
            .replace("{order_id}", "order-r1"))


def allowed_roles(policy):
    return {PUBLIC: {CUSTOMER, MANAGER, ADMIN}, SIGNED_IN: {CUSTOMER, MANAGER, ADMIN},
            CUSTOMER: {CUSTOMER}, ACTIVE_CUSTOMER: {CUSTOMER}, MANAGER: {MANAGER}, ADMIN: {ADMIN}}[policy]


@pytest.fixture
def client(m2_store_paths, auth_accounts):
    # A Ready order at the manager's restaurant gives the delivery routes a real target.
    order = {"id": "order-r1", "customer_id": "customer-001", "restaurant_id": R1,
             "restaurant_name": "Cedar Bowl", "source_cart_id": "cart-r1", "source_cart_revision": 1,
             "delivery_address": "1 Example Street", "status": "ready",
             "items": [{"item_id": "item-001", "name": "Vegetable bowl", "quantity": 1,
                        "unit_price": "12.50", "line_total": "12.50"}],
             "subtotal": "12.50", "total": "12.50"}
    m2_store_paths["orders"].write_text(json.dumps([order]), encoding="utf-8")
    app.dependency_overrides[get_now] = lambda: auth_accounts.now
    yield TestClient(app, raise_server_exceptions=False)
    app.dependency_overrides.pop(get_now, None)


@pytest.fixture
def stores(m2_store_paths, isolated_drivers_path):
    """Every store an operation could touch, including the read-only driver roster."""
    return {**m2_store_paths, "drivers": isolated_drivers_path}


def snapshot(paths):
    return {name: path.read_bytes() for name, path in paths.items()}


def call(client, key, headers=None, restaurant=R1, body=None):
    method, path = key
    return client.request(method.upper(), concrete(path, restaurant), headers=headers or {},
                           json=body if body is not None else BODIES.get(key))


# Successful access (#181 review): each allowed call runs against state where it can really
# succeed, and must return the documented success status and a meaningful body.

def _cart_with_item(client, headers):
    assert client.put("/customers/me/cart", headers=headers).status_code == 201
    cart = client.post("/customers/me/cart/items", headers=headers, json=BODIES[("post", "/customers/me/cart/items")])
    assert cart.status_code == 200
    return cart.json()


def _empty_cart(client, headers):
    assert client.put("/customers/me/cart", headers=headers).status_code == 201


def _delivery(client, headers):
    assert client.post(concrete("/restaurants/{restaurant_id}/orders/{order_id}/delivery"),
                       headers=headers).status_code == 201


def _assigned_delivery(client, headers):
    _delivery(client, headers)
    path = concrete("/restaurants/{restaurant_id}/orders/{order_id}/delivery/driver")
    assert client.patch(path, headers=headers, json={"driver_id": "driver-001"}).status_code == 200


def _checkout_body(client, headers):
    cart = _cart_with_item(client, headers)
    return {"cart_id": cart["id"], "cart_revision": cart["revision"]}


def _set_fixture_status(status):
    # The fixture order is Ready; move it back so the call makes a real transition.
    path = Path(os.environ["ORDERS_DATA_PATH"])
    orders = json.loads(path.read_text())
    orders[0]["status"] = status
    path.write_text(json.dumps(orders), encoding="utf-8")


def _preparing(client, headers):
    _set_fixture_status("preparing")


def _pending(client, headers):
    _set_fixture_status("pending")


def _valid_login(client, headers, accounts):
    account = accounts.accounts["customer_a"]
    return {"email": account.record.email, "password": account.password}


# key: (setup returning an optional body, success status, check on the JSON body)
SUCCESS = {
    ("get", "/health"): (None, 200, lambda body: body),
    ("get", "/restaurants"): (None, 200, lambda body: any(r["id"] == R1 for r in body)),
    ("get", "/restaurants/{restaurant_id}"): (None, 200, lambda body: body["id"] == R1),
    ("get", "/restaurants/{restaurant_id}/menu"): (None, 200, lambda body: body["items"]),
    ("post", "/customers"): (None, 201, lambda body: body["email"] == "audit@example.invalid"),
    ("post", "/auth/login"): (_valid_login, 200, lambda body: body["access_token"]),
    ("get", "/auth/session"): (None, 200, lambda body: body == {"role": "customer"}),
    ("post", "/restaurants"): (None, 201, lambda body: body["name"] == "Audit Cafe"),
    ("patch", "/restaurants/{restaurant_id}"): (None, 200, lambda body: body["description"] == "Audited"),
    ("post", "/restaurants/{restaurant_id}/menu/items"): (None, 201, lambda body: body["name"] == "Audit soup"),
    ("delete", "/restaurants/{restaurant_id}/menu/items/{item_id}"): (None, 204, lambda body: body == b""),
    ("patch", "/restaurants/{restaurant_id}/menu/items/{item_id}"): (None, 200, lambda body: body["price"] == "12.75"),
    ("get", "/customers/me"): (None, 200, lambda body: body["id"] == "customer-001"),
    ("patch", "/customers/me"): (None, 200, lambda body: body["name"] == "Audited Name"),
    ("post", "/customers/me/deactivate"): (None, 200, lambda body: body["status"] == "inactive"),
    ("get", "/customers/me/cart"): (_empty_cart, 200, lambda body: body["items"] == []),
    ("put", "/customers/me/cart"): (None, 201, lambda body: body["items"] == []),
    ("post", "/customers/me/cart/items"): (_empty_cart, 200, lambda body: len(body["items"]) == 1),
    ("delete", "/customers/me/cart/items"): (_cart_with_item, 200, lambda body: body["items"] == []),
    ("patch", "/customers/me/cart/items/{item_id}"): (_cart_with_item, 200, lambda body: body["items"][0]["quantity"] == 1),
    ("delete", "/customers/me/cart/items/{item_id}"): (_cart_with_item, 200, lambda body: body["items"] == []),
    ("post", "/customers/me/checkout"): (_checkout_body, 201, lambda body: body["order"]["status"] == "pending"),
    ("get", "/customers/me/orders"): (None, 200, lambda body: [o["id"] for o in body] == ["order-r1"]),
    ("get", "/customers/me/orders/{order_id}"): (None, 200, lambda body: body["id"] == "order-r1"),
    ("get", "/admin/reports/restaurant-revenue"): (None, 200, lambda body: body == []),
    ("get", "/admin/reports/most-ordered-items"): (None, 200, lambda body: body[0]["item_id"] == "item-001"),
    ("get", "/admin/reports/order-counts-by-status"): (None, 200, lambda body: {"status": "ready", "count": 1} in body),
    ("get", "/restaurants/{restaurant_id}/drivers"): (None, 200, lambda body: len(body) == 3),
    ("post", "/restaurants/{restaurant_id}/orders/{order_id}/delivery"): (None, 201, lambda body: body["status"] == "pending"),
    ("get", "/restaurants/{restaurant_id}/orders/{order_id}/delivery"): (_delivery, 200, lambda body: body["order_id"] == "order-r1"),
    ("patch", "/restaurants/{restaurant_id}/orders/{order_id}/delivery/driver"): (
        _delivery, 200, lambda body: body["driver"] == {"id": "driver-001", "name": "Sam Patel"}),
    ("patch", "/restaurants/{restaurant_id}/orders/{order_id}/delivery/status"): (
        _assigned_delivery, 200, lambda body: (body["order_status"], body["status"]) == ("picked_up", "en_route")),
    ("get", "/restaurants/{restaurant_id}/orders"): (None, 200, lambda body: [o["id"] for o in body] == ["order-r1"]),
    ("get", "/restaurants/{restaurant_id}/orders/{order_id}"): (None, 200, lambda body: body["status"] == "ready"),
    ("patch", "/restaurants/{restaurant_id}/orders/{order_id}/status"): (
        _preparing, 200, lambda body: body["status"] == "ready"),
    ("patch", "/customers/me/orders/{order_id}/status"): (_pending, 200, lambda body: body["status"] == "cancelled"),
}


def allowed_caller(policy):
    return {PUBLIC: None, SIGNED_IN: "customer_a", CUSTOMER: "customer_a", ACTIVE_CUSTOMER: "customer_a",
            MANAGER: "restaurant_user", ADMIN: "administrator"}[policy]


def prepare(client, key, headers, accounts):
    """Create the state the call needs; return a request body only where the call needs one."""
    setup = SUCCESS[key][0]
    if setup is _valid_login:
        return setup(client, headers, accounts)
    if setup is _checkout_body:
        return setup(client, headers)
    if setup:
        setup(client, headers)
    return None


def test_every_documented_operation_has_an_access_decision():
    paths = TestClient(app).get("/openapi.json").json()["paths"]
    documented = {(method, path) for path, operations in paths.items() for method in operations
                  if method in {"get", "post", "put", "patch", "delete"}}
    assert documented == set(MATRIX) == set(SUCCESS)


@pytest.mark.parametrize("key", OPERATIONS)
def test_the_allowed_caller_really_succeeds(client, auth_accounts, key):
    caller = allowed_caller(MATRIX[key])
    headers = auth_accounts.headers(caller) if caller else {}
    body = prepare(client, key, headers, auth_accounts)

    response = call(client, key, headers, body=body)

    _, status, check = SUCCESS[key]
    assert response.status_code == status, (key, response.text)
    result = response.content if status == 204 else response.json()
    assert check(result), (key, result)


@pytest.mark.parametrize("key", PROTECTED)
def test_protected_operations_need_a_valid_token(client, stores, auth_accounts, key):
    before = snapshot(stores)
    for headers in ({}, {"Authorization": "Bearer not-a-real-token"},
                    {"Authorization": f"Bearer {auth_accounts.expired_token}"}):
        response = call(client, key, headers)
        assert (response.status_code, response.json()) == (401, {"detail": "Authentication required"}), key
        assert response.headers["www-authenticate"] == "Bearer"
    assert snapshot(stores) == before


def test_wrong_credentials_are_a_credential_error_not_a_token_demand(client, stores):
    before = snapshot(stores)
    response = call(client, ("post", "/auth/login"))
    assert response.status_code == 401
    assert response.json() != {"detail": "Authentication required"}
    assert snapshot(stores) == before


@pytest.mark.parametrize(("key", "role"), [
    (key, role) for key in PROTECTED for role in (CUSTOMER, MANAGER, ADMIN)
    if role not in allowed_roles(MATRIX[key])])
def test_every_other_role_is_refused_without_changes(client, stores, auth_accounts, key, role):
    before = snapshot(stores)

    response = call(client, key, auth_accounts.headers(ROLE_KEYS[role]))

    assert (response.status_code, response.json()) == REFUSED, key
    assert snapshot(stores) == before


@pytest.mark.parametrize("key", [key for key in OPERATIONS if MATRIX[key] in (CUSTOMER, ACTIVE_CUSTOMER)])
def test_inactive_customers_keep_read_access_but_cannot_change_anything(
    client, stores, auth_accounts, key
):
    headers = auth_accounts.headers("customer_a")
    if key == ("get", "/customers/me/cart"):
        _empty_cart(client, headers)  # created while active, so the inactive read has a cart
    assert client.post("/customers/me/deactivate", headers=headers).status_code == 200
    before = snapshot(stores)

    response = call(client, key, headers)

    if MATRIX[key] == ACTIVE_CUSTOMER:
        assert (response.status_code, response.json()) == (403, {"detail": "Customer is inactive"}), key
    else:
        # Reads, and repeating deactivation, succeed without writing anything.
        _, status, check = SUCCESS[key]
        assert response.status_code == status, (key, response.json())
        assert check(response.json()), key
    assert snapshot(stores) == before


@pytest.mark.parametrize("key", RESTAURANT_SCOPED)
def test_managers_are_refused_at_restaurants_they_are_not_assigned_to(
    client, stores, auth_accounts, key
):
    before = snapshot(stores)

    response = call(client, key, auth_accounts.headers("restaurant_user"), restaurant=R2)

    assert (response.status_code, response.json()) == REFUSED, key
    assert snapshot(stores) == before


@pytest.mark.parametrize("key", RESTAURANT_SCOPED)
def test_a_removed_assignment_applies_to_an_existing_session(client, stores, auth_accounts, key):
    staff = json.loads(stores["staff"].read_text())
    for account in staff:
        if account["role"] == "restaurant_user":
            account["restaurant_ids"] = []
    stores["staff"].write_text(json.dumps(staff), encoding="utf-8")
    before = snapshot(stores)

    response = call(client, key, auth_accounts.headers("restaurant_user"))

    assert (response.status_code, response.json()) == REFUSED, key
    assert snapshot(stores) == before


def test_operations_document_their_authorization_errors():
    paths = TestClient(app).get("/openapi.json").json()["paths"]
    for method, path in PROTECTED:
        operation = paths[path][method]
        assert operation.get("security") == [{"HTTPBearer": []}], (method, path)
        # Every role may check its own session, so only role-restricted routes document 403.
        refusals = {"401"} if MATRIX[(method, path)] == SIGNED_IN else {"401", "403"}
        assert refusals <= set(operation["responses"]), (method, path)
    for method, path in [key for key in OPERATIONS if MATRIX[key] == PUBLIC]:
        assert "security" not in paths[path][method], (method, path)


@pytest.mark.parametrize(("key", "expected"), [
    ("restaurant_user", {"role": "restaurant_user", "restaurant_ids": [R1]}),
    ("administrator", {"role": "administrator"}),
])
def test_every_role_reads_only_its_own_session(client, stores, auth_accounts, key, expected):
    before = snapshot(stores)
    response = client.get("/auth/session", headers=auth_accounts.headers(key))
    assert (response.status_code, response.json()) == (200, expected)
    assert snapshot(stores) == before
