"""Manage delivery creation, driver assignment, pickup and completion for restaurant staff.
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
from app.schemas.order import Delivery, DeliveryProgressTarget, DeliveryView, Driver, Order
from app.services.staff_access import StaffAccess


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
        self.access = StaffAccess(principal, staff)
        self.orders = orders if orders is not None else OrderRepository()
        self.drivers = drivers if drivers is not None else DriverRepository()

    def _require_assignment(self, restaurant_id: str) -> None:
        self.access.require_assigned_restaurant_user(restaurant_id)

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

    def advance_delivery(self, restaurant_id: str, order_id: str, target: DeliveryProgressTarget) -> DeliveryView:
        """Save the order and its delivery together, or return an already committed target."""
        with workflow_lock:
            self._require_assignment(restaurant_id)
            order = self._order(restaurant_id, order_id)
            delivery = order.delivery
            if delivery is None:
                raise DeliveryNotFoundError()
            if delivery.status == target:
                return DeliveryView.of(order)

            if target == "en_route" and order.status == "ready" and delivery.status == "driver_assigned":
                order_status = "picked_up"
            elif target == "delivered" and order.status == "picked_up" and delivery.status == "en_route":
                order_status = "delivered"
            else:
                raise DeliveryConflictError("Invalid delivery transition")

            # Both source states require a saved driver when the repository validates the order.
            updated = order.model_copy(update={
                "status": order_status,
                "delivery": delivery.model_copy(update={"status": target}),
            })
            self.orders.replace_order(updated)
            return DeliveryView.of(updated)
