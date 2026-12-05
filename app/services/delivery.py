"""Create deliveries for Ready orders and assign roster drivers for Food4Thought staff (#152).
The service checks the caller's current restaurant assignment, resolves the order inside that
restaurant, enforces the M3 delivery rules against fresh records, and saves each change as a
single replacement of the order that holds the delivery.
"""

from uuid import uuid4

from app.core.workflow import workflow_lock
from app.repositories.driver import DriverRepository
from app.repositories.order import OrderRepository
from app.repositories.staff import StaffRepository
from app.schemas.customer import Principal
from app.schemas.order import Delivery, DeliveryView, Driver, Order


class FulfillmentAccessDenied(Exception):
    """The caller is not a restaurant user assigned to this restaurant."""


class FulfillmentAuthenticationRequired(Exception):
    """The staff account behind the session no longer exists."""


class OrderNotFoundError(Exception):
    """No order with this ID belongs to the restaurant in the path."""


class DeliveryNotFoundError(Exception):
    """The order has no delivery yet."""


class DriverNotFoundError(Exception):
    """The driver ID is not on the roster."""


class DeliveryConflictError(Exception):
    """The current order or delivery state does not allow this change."""


class DeliveryService:
    def __init__(self, principal: Principal, *, orders: OrderRepository | None = None,
                 drivers: DriverRepository | None = None, staff: StaffRepository | None = None) -> None:
        self.principal = principal
        self.orders = orders if orders is not None else OrderRepository()
        self.drivers = drivers if drivers is not None else DriverRepository()
        self.staff = staff if staff is not None else StaffRepository()

    def _require_assignment(self, restaurant_id: str) -> None:
        # Read the staff record on every request so a removed assignment applies at once.
        if self.principal.role != "restaurant_user":
            raise FulfillmentAccessDenied()
        account = self.staff.get_staff(self.principal.account_id)
        if account is None:
            raise FulfillmentAuthenticationRequired()
        if account.role != "restaurant_user" or restaurant_id not in account.restaurant_ids:
            raise FulfillmentAccessDenied()

    def _order(self, restaurant_id: str, order_id: str) -> Order:
        order = self.orders.get_order(order_id)
        # Another restaurant's order is indistinguishable from a missing one.
        if order is None or order.restaurant_id != restaurant_id:
            raise OrderNotFoundError()
        return order

    def list_drivers(self, restaurant_id: str) -> list[Driver]:
        self._require_assignment(restaurant_id)
        return self.drivers.list_drivers()

    def get_delivery(self, restaurant_id: str, order_id: str) -> DeliveryView:
        self._require_assignment(restaurant_id)
        order = self._order(restaurant_id, order_id)
        if order.delivery is None:
            raise DeliveryNotFoundError()
        return DeliveryView.of(order)

    def create_delivery(self, restaurant_id: str, order_id: str) -> tuple[DeliveryView, bool]:
        """Return the order's delivery and whether this call created it.

        An existing delivery is returned unchanged, even after pickup, so a retried request
        after a lost response can never create a second one.
        """
        self._require_assignment(restaurant_id)
        with workflow_lock:
            order = self._order(restaurant_id, order_id)
            if order.delivery is not None:
                return DeliveryView.of(order), False
            if order.status != "ready":
                raise DeliveryConflictError("Order is not ready for delivery")
            updated = order.model_copy(update={
                "delivery": Delivery(id=f"delivery-{uuid4()}", status="pending")})
            self.orders.replace_order(updated)
            return DeliveryView.of(updated), True

    def assign_driver(self, restaurant_id: str, order_id: str, driver_id: str) -> DeliveryView:
        self._require_assignment(restaurant_id)
        with workflow_lock:
            order = self._order(restaurant_id, order_id)
            delivery = order.delivery
            if delivery is None:
                raise DeliveryNotFoundError()
            if delivery.driver is not None:
                # Repeating the saved driver is a no-op at any stage; a replacement is not.
                if delivery.driver.id == driver_id:
                    return DeliveryView.of(order)
                raise DeliveryConflictError("A different driver is already assigned")
            driver = self.drivers.get_driver(driver_id)
            if driver is None:
                raise DriverNotFoundError()
            updated = order.model_copy(update={
                "delivery": delivery.model_copy(update={"status": "driver_assigned", "driver": driver})})
            self.orders.replace_order(updated)
            return DeliveryView.of(updated)
