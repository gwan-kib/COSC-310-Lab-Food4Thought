"""Audit every Food4Thought API operation against the role and ownership matrix (#160).
Each documented operation must appear in MATRIX, so a new route cannot ship without a decision.
Direct requests check anonymous, expired, wrong-role, inactive-customer and other-restaurant
callers get the agreed 401/403 errors without changing any store, and allowed roles get through.
"""

import json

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

MATRIX = {
    ("get", "/health"): PUBLIC,
    ("get", "/restaurants"): PUBLIC,
    ("get", "/restaurants/{restaurant_id}"): PUBLIC,
    ("get", "/restaurants/{restaurant_id}/menu"): PUBLIC,
    ("post", "/customers"): PUBLIC,
    ("post", "/auth/login"): PUBLIC,
    ("post", "/restaurants"): ADMIN,
    ("patch", "/restaurants/{restaurant_id}"): MANAGER,
    ("post", "/restaurants/{restaurant_id}/menu/items"): MANAGER,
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
    return {PUBLIC: {CUSTOMER, MANAGER, ADMIN}, CUSTOMER: {CUSTOMER}, ACTIVE_CUSTOMER: {CUSTOMER},
            MANAGER: {MANAGER}, ADMIN: {ADMIN}}[policy]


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


def snapshot(paths):
    return {name: path.read_bytes() for name, path in paths.items()}


def call(client, key, headers=None, restaurant=R1):
    method, path = key
    return client.request(method.upper(), concrete(path, restaurant), headers=headers or {},
                           json=BODIES.get(key))


def test_every_documented_operation_has_an_access_decision():
    paths = TestClient(app).get("/openapi.json").json()["paths"]
    documented = {(method, path) for path, operations in paths.items() for method in operations
                  if method in {"get", "post", "put", "patch", "delete"}}
    assert documented == set(MATRIX)


@pytest.mark.parametrize("key", PROTECTED)
def test_protected_operations_need_a_valid_token(client, m2_store_paths, auth_accounts, key):
    before = snapshot(m2_store_paths)
    for headers in ({}, {"Authorization": "Bearer not-a-real-token"},
                    {"Authorization": f"Bearer {auth_accounts.expired_token}"}):
        response = call(client, key, headers)
        assert (response.status_code, response.json()) == (401, {"detail": "Authentication required"}), key
        assert response.headers["www-authenticate"] == "Bearer"
    assert snapshot(m2_store_paths) == before


@pytest.mark.parametrize("key", [key for key in OPERATIONS if MATRIX[key] == PUBLIC])
def test_public_operations_need_no_token(client, key):
    response = call(client, key)
    # Sign-in with wrong credentials is a 401 about the credentials, never a token demand.
    assert response.status_code != 403, key
    assert response.json() != {"detail": "Authentication required"}, key


@pytest.mark.parametrize("role", [CUSTOMER, MANAGER, ADMIN])
@pytest.mark.parametrize("key", PROTECTED)
def test_each_role_is_refused_or_allowed_as_the_matrix_says(client, m2_store_paths, auth_accounts, key, role):
    before = snapshot(m2_store_paths)

    response = call(client, key, auth_accounts.headers(ROLE_KEYS[role]))

    if role in allowed_roles(MATRIX[key]):
        assert response.status_code not in (401, 403), (key, response.json())
    else:
        assert (response.status_code, response.json()) == REFUSED, key
        assert snapshot(m2_store_paths) == before


@pytest.mark.parametrize("key", [key for key in OPERATIONS if MATRIX[key] in (CUSTOMER, ACTIVE_CUSTOMER)])
def test_inactive_customers_keep_read_access_but_cannot_change_anything(
    client, m2_store_paths, auth_accounts, key
):
    headers = auth_accounts.headers("customer_a")
    assert client.post("/customers/me/deactivate", headers=headers).status_code == 200
    before = snapshot(m2_store_paths)

    response = call(client, key, headers)

    if MATRIX[key] == ACTIVE_CUSTOMER:
        assert (response.status_code, response.json()) == (403, {"detail": "Customer is inactive"}), key
        assert snapshot(m2_store_paths) == before
    else:
        assert response.status_code not in (401, 403), key


@pytest.mark.parametrize("key", RESTAURANT_SCOPED)
def test_managers_are_refused_at_restaurants_they_are_not_assigned_to(
    client, m2_store_paths, auth_accounts, key
):
    before = snapshot(m2_store_paths)

    response = call(client, key, auth_accounts.headers("restaurant_user"), restaurant=R2)

    assert (response.status_code, response.json()) == REFUSED, key
    assert snapshot(m2_store_paths) == before


@pytest.mark.parametrize("key", RESTAURANT_SCOPED)
def test_a_removed_assignment_applies_to_an_existing_session(client, m2_store_paths, auth_accounts, key):
    staff = json.loads(m2_store_paths["staff"].read_text())
    for account in staff:
        if account["role"] == "restaurant_user":
            account["restaurant_ids"] = []
    m2_store_paths["staff"].write_text(json.dumps(staff), encoding="utf-8")
    before = snapshot(m2_store_paths)

    response = call(client, key, auth_accounts.headers("restaurant_user"))

    assert (response.status_code, response.json()) == REFUSED, key
    assert snapshot(m2_store_paths) == before


def test_operations_document_their_authorization_errors():
    paths = TestClient(app).get("/openapi.json").json()["paths"]
    for method, path in PROTECTED:
        operation = paths[path][method]
        assert operation.get("security") == [{"HTTPBearer": []}], (method, path)
        assert {"401", "403"} <= set(operation["responses"]), (method, path)
    for method, path in [key for key in OPERATIONS if MATRIX[key] == PUBLIC]:
        assert "security" not in paths[path][method], (method, path)
