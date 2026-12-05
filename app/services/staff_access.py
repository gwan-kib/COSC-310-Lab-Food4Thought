"""Decide whether a signed-in staff member may act, for every Food4Thought staff workflow (#164).
The session's role is rechecked against the current staff record on each call, so a deleted
account, changed role or removed restaurant assignment applies without signing in again.
"""

from app.repositories.staff import StaffAccount, StaffRepository
from app.schemas.customer import Principal


class AuthenticationRequired(Exception):
    """The caller has no current authenticated account."""


class PermissionDenied(Exception):
    """The caller lacks the required role or restaurant assignment."""


class StaffAccess:
    def __init__(self, principal: Principal | None, staff: StaffRepository | None = None) -> None:
        self.principal = principal
        self.staff = staff if staff is not None else StaffRepository()

    def require(self, role: str) -> StaffAccount:
        """The caller's current staff record, if it still has `role`."""
        if self.principal is None:
            raise AuthenticationRequired()
        if self.principal.role != role:
            raise PermissionDenied()
        account = self.staff.get_staff(self.principal.account_id)
        if account is None:
            raise AuthenticationRequired()
        if account.role != role:
            raise PermissionDenied()
        return account

    @staticmethod
    def require_assignment(account: StaffAccount, restaurant_id: str) -> None:
        if restaurant_id not in account.restaurant_ids:
            raise PermissionDenied()

    def require_assigned_restaurant_user(self, restaurant_id: str) -> StaffAccount:
        """A restaurant user currently assigned to `restaurant_id`."""
        account = self.require("restaurant_user")
        self.require_assignment(account, restaurant_id)
        return account
