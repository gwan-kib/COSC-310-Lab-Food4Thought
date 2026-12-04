"""Authorize order fulfillment and serialize transitions with customer and checkout changes."""

from collections.abc import Callable

from app.core.workflow import workflow_lock
from app.repositories.order import OrderRepository
from app.schemas.customer import Principal
from app.schemas.order import Order, normalized_status
from app.services.customer import CustomerService
from app.services.order_details import OrderNotFoundError
from app.services.restaurant import PermissionDenied


class InvalidOrderTransition(Exception):
    """The requested action conflicts with the latest saved order status."""


# Delivery pickup and completion have additional preconditions in the delivery workflow.
NEXT_STATES = {
    "pending": {"confirmed", "cancelled"},
    "confirmed": {"preparing", "cancelled"},
    "preparing": {"ready"},
}


class OrderManagementService:
    def __init__(self, orders: OrderRepository):
        self.orders = orders

    def restaurant_orders(self, restaurant_id: str, require_assignment: Callable[[str], None]) -> list[Order]:
        with workflow_lock:
            require_assignment(restaurant_id)
            return [order for order in self.orders.list_orders() if order.restaurant_id == restaurant_id]

    def _scoped_order(self, restaurant_id: str, order_id: str) -> Order:
        order = self.orders.get_order(order_id)
        if order is None or order.restaurant_id != restaurant_id:
            raise OrderNotFoundError()
        return order

    def restaurant_order(self, restaurant_id: str, order_id: str, require_assignment: Callable[[str], None]) -> Order:
        with workflow_lock:
            require_assignment(restaurant_id)
            return self._scoped_order(restaurant_id, order_id)

    def change_status(self, restaurant_id: str, order_id: str, target: str,
                      require_assignment: Callable[[str], None]) -> Order:
        with workflow_lock:
            require_assignment(restaurant_id)
            return self._transition(self._scoped_order(restaurant_id, order_id), target)

    def cancel_owned_order(self, principal: Principal, customers: CustomerService, order_id: str) -> Order:
        with workflow_lock:
            if principal.role != "customer":
                raise PermissionDenied()
            customer = customers.active_customer_for(principal)
            order = self.orders.get_order(order_id)
            if order is None or order.customer_id != customer.id:
                raise OrderNotFoundError()
            return self._transition(order, "cancelled")

    def _transition(self, order: Order, target: str) -> Order:
        current = normalized_status(order.status)
        if current == target and target in {"confirmed", "preparing", "ready", "cancelled"}:
            return order
        if target not in NEXT_STATES.get(current, ()):
            raise InvalidOrderTransition()
        updated = order.model_copy(update={"status": target})
        self.orders.replace_order(updated)
        return updated
