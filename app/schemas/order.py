"""Validated checkout inputs, historical order snapshots and their deliveries for Food4Thought.
Money is stored in canonical decimal strings and checked with integer cents. A delivery is
stored inside its order so the pair always changes in one write (M3 workflow contract).
"""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, StringConstraints, model_validator

from app.core.pricing import Money, cents, line_total, sum_line_totals

Identifier = Annotated[str, StringConstraints(min_length=1)]
Revision = Annotated[int, Field(ge=0)]

# M3 lifecycle states in display order (docs/milestone3/M3_WORKFLOW_CONTRACT.md).
# Saved M2 orders say `placed`, which readers treat as `pending`.
LIFECYCLE_STATUSES = ("pending", "confirmed", "preparing", "ready", "picked_up", "delivered", "cancelled")
LifecycleStatus = Literal["pending", "confirmed", "preparing", "ready", "picked_up", "delivered", "cancelled"]
OrderStatus = Literal["placed"] | LifecycleStatus


def normalized_status(status: str) -> str:
    """The M3 status for a saved order: legacy `placed` reads as `pending`."""
    return "pending" if status == "placed" else status


DeliveryStatus = Literal["pending", "driver_assigned", "en_route", "delivered"]

# Which delivery states may be stored with each order state. Orders before Ready, and
# cancelled orders, never have a delivery; Ready may not have one yet.
ALLOWED_DELIVERY_STATES = {
    "ready": {None, "pending", "driver_assigned"},
    "picked_up": {"en_route"},
    "delivered": {"delivered"},
}


class OrderModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)


class CheckoutRequest(OrderModel):
    cart_id: Identifier
    cart_revision: Revision


class PurchasedItem(OrderModel):
    item_id: Identifier
    name: Identifier
    quantity: Annotated[int, Field(gt=0)]
    unit_price: Money
    line_total: Money

    @model_validator(mode="after")
    def verify_amounts(self) -> Self:
        if cents(self.unit_price) > 99900:
            raise ValueError("Unit price exceeds 999.00")
        if self.line_total != line_total(self.unit_price, self.quantity):
            raise ValueError("Line total does not match price and quantity")
        return self


class Driver(OrderModel):
    """A driver from the roster, or the copy saved on a delivery at assignment time."""

    id: Identifier
    name: Identifier


class Delivery(OrderModel):
    id: Identifier
    status: DeliveryStatus
    # The name is captured when the driver is assigned, so later roster edits never
    # change a saved assignment.
    driver: Annotated[Driver | None, Field(exclude_if=lambda value: value is None)] = None

    @model_validator(mode="after")
    def driver_matches_status(self) -> Self:
        if (self.status == "pending") != (self.driver is None):
            raise ValueError("Only a pending delivery has no driver")
        return self


class PurchaseSnapshot(OrderModel):
    """Values captured once when this cart revision becomes an order."""

    id: Identifier
    customer_id: Identifier
    restaurant_id: Identifier
    restaurant_name: Identifier
    source_cart_id: Identifier
    source_cart_revision: Revision
    delivery_address: Identifier
    items: Annotated[
        tuple[PurchasedItem, ...],
        BeforeValidator(lambda items: tuple(items) if isinstance(items, list) else items),
        Field(min_length=1),
    ]
    subtotal: Money
    total: Money

    @model_validator(mode="after")
    def verify_purchase(self) -> Self:
        if len({item.item_id for item in self.items}) != len(self.items):
            raise ValueError("Purchased item IDs must be unique within the restaurant")
        if self.subtotal != sum_line_totals(item.line_total for item in self.items):
            raise ValueError("Subtotal does not match the purchased items")
        if self.total != self.subtotal:
            raise ValueError("Total must equal subtotal")
        return self


class Order(PurchaseSnapshot):
    """The stored order: the purchase snapshot plus its fulfillment state."""

    status: OrderStatus
    # Fulfillment data, absent until staff create a delivery for a Ready order. Leaving it
    # out of dumps when absent keeps pre-M3 records and receipts byte-for-byte unchanged.
    delivery: Annotated[Delivery | None, Field(exclude_if=lambda value: value is None)] = None

    @model_validator(mode="after")
    def delivery_agrees_with_status(self) -> Self:
        # A contradictory pair is corrupt data, so the repository rejects it on read.
        delivery_status = self.delivery.status if self.delivery else None
        if delivery_status not in ALLOWED_DELIVERY_STATES.get(self.status, {None}):
            raise ValueError("Delivery state does not match the order state")
        return self


class OrderView(PurchaseSnapshot):
    """Customer receipt. Translate the M2 status only at the public response boundary, and
    expose only the customer-facing delivery fields: driver IDs and the delivery record stay
    staff-only (#152)."""

    status: Annotated[LifecycleStatus, BeforeValidator(normalized_status)]
    delivery_status: DeliveryStatus | None = None
    driver_name: Identifier | None = None

    @classmethod
    def of(cls, order: Order) -> "OrderView":
        delivery = order.delivery
        return cls(
            **order.model_dump(exclude={"delivery", "items"}), items=order.items,
            delivery_status=delivery.status if delivery else None,
            driver_name=delivery.driver.name if delivery and delivery.driver else None,
        )


class DeliveryView(OrderModel):
    """Staff view of one order's delivery (M3 contract `DeliveryView`)."""

    id: Identifier
    order_id: Identifier
    status: DeliveryStatus
    driver: Driver | None
    order_status: LifecycleStatus

    @classmethod
    def of(cls, order: Order) -> "DeliveryView":
        assert order.delivery is not None
        return cls(id=order.delivery.id, order_id=order.id, status=order.delivery.status,
                   driver=order.delivery.driver, order_status=normalized_status(order.status))


class AssignDriverRequest(OrderModel):
    driver_id: Identifier


DeliveryProgressTarget = Literal["en_route", "delivered"]


class DeliveryProgressRequest(OrderModel):
    status: DeliveryProgressTarget


class CheckoutReceipt(OrderModel):
    """The checkout service's result: the saved order record and the cart reset outcome."""

    order: Order
    cart_reset_pending: bool


class CheckoutResponse(OrderModel):
    order: OrderView
    cart_reset_pending: bool

    @classmethod
    def of(cls, receipt: CheckoutReceipt) -> "CheckoutResponse":
        return cls(order=OrderView.of(receipt.order), cart_reset_pending=receipt.cart_reset_pending)
