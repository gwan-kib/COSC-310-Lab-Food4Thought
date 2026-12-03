"""Unit tests for Food4Thought's shared staff authorization (#164), used by restaurant
management and delivery workflows. Decisions come from the current staff record, not the session.
"""

import pytest

from app.repositories.staff import StaffRepository
from app.schemas.customer import Principal
from app.services.staff_access import AuthenticationRequired, PermissionDenied, StaffAccess


@pytest.fixture
def staff(auth_accounts):
    return StaffRepository(auth_accounts.paths["staff"])


def principal(auth_accounts, key, role=None):
    record = auth_accounts.accounts[key].record
    return Principal(account_id=record.id, role=role or record.role)


def test_assigned_manager_is_allowed_and_gets_their_record(auth_accounts, staff):
    access = StaffAccess(principal(auth_accounts, "restaurant_user"), staff)
    assert access.require_assigned_restaurant_user("restaurant-001").restaurant_ids == ["restaurant-001"]


@pytest.mark.parametrize(("key", "role", "restaurant", "error"), [
    (None, None, "restaurant-001", AuthenticationRequired),
    ("restaurant_user", None, "restaurant-002", PermissionDenied),
    ("administrator", None, "restaurant-001", PermissionDenied),
    ("customer_a", None, "restaurant-001", PermissionDenied),
    # A session claiming a role the stored account no longer has is refused.
    ("administrator", "restaurant_user", "restaurant-001", PermissionDenied),
])
def test_everyone_else_is_refused(auth_accounts, staff, key, role, restaurant, error):
    caller = None if key is None else principal(auth_accounts, key, role)
    with pytest.raises(error):
        StaffAccess(caller, staff).require_assigned_restaurant_user(restaurant)


def test_a_deleted_staff_account_needs_to_sign_in_again(auth_accounts, staff):
    caller = Principal(account_id="staff-deleted", role="restaurant_user")
    with pytest.raises(AuthenticationRequired):
        StaffAccess(caller, staff).require("restaurant_user")


def test_administrator_role_check(auth_accounts, staff):
    assert StaffAccess(principal(auth_accounts, "administrator"), staff).require("administrator").role == "administrator"
    with pytest.raises(PermissionDenied):
        StaffAccess(principal(auth_accounts, "restaurant_user"), staff).require("administrator")
