"""Compute Food4Thought's three administrator reports from saved order snapshots (#156).
Every report reads the order store once and never writes, joins live catalog data,
or reprices anything: names, quantities and totals come from what was purchased.
"""

from collections import Counter
from typing import Protocol

from app.core.pricing import cents, money
from app.schemas.order import LIFECYCLE_STATUSES, Order, normalized_status
from app.schemas.report import MostOrderedItem, OrderStatusCount, RestaurantRevenue


class OrderSource(Protocol):
    def list_orders(self) -> list[Order]: ...


class ReportService:
    """Read-only reports; storage errors from the order source propagate unchanged."""

    def __init__(self, orders: OrderSource) -> None:
        self.orders = orders

    def restaurant_revenue(self) -> list[RestaurantRevenue]:
        """Delivered orders only, each saved total counted once per restaurant.

        Sorted by revenue (highest first), then restaurant ID. The name is the one in
        the last contributing snapshot, so a later rename shows its newest label.
        """
        revenue: dict[str, int] = {}
        names: dict[str, str] = {}
        for order in self.orders.list_orders():
            if normalized_status(order.status) != "delivered":
                continue
            revenue[order.restaurant_id] = revenue.get(order.restaurant_id, 0) + cents(order.total)
            names[order.restaurant_id] = order.restaurant_name
        ranked = sorted(revenue, key=lambda rid: (-revenue[rid], rid))
        return [RestaurantRevenue(restaurant_id=rid, restaurant_name=names[rid], revenue=money(revenue[rid]))
                for rid in ranked]

    def most_ordered_items(self) -> list[MostOrderedItem]:
        """Purchased quantities across every status, grouped by (restaurant ID, item ID).

        Sorted by quantity (highest first), then restaurant ID, then item ID. Labels
        come from the last contributing snapshot, like revenue.
        """
        quantities: Counter[tuple[str, str]] = Counter()
        labels: dict[tuple[str, str], tuple[str, str]] = {}
        for order in self.orders.list_orders():
            for item in order.items:
                key = (order.restaurant_id, item.item_id)
                quantities[key] += item.quantity
                labels[key] = (order.restaurant_name, item.name)
        ranked = sorted(quantities, key=lambda key: (-quantities[key], key[0], key[1]))
        return [MostOrderedItem(restaurant_id=key[0], restaurant_name=labels[key][0], item_id=key[1],
                                item_name=labels[key][1], quantity=quantities[key])
                for key in ranked]

    def order_counts_by_status(self) -> list[OrderStatusCount]:
        """One row per lifecycle state in display order, including zero counts."""
        counts = Counter(normalized_status(order.status) for order in self.orders.list_orders())
        return [OrderStatusCount(status=status, count=counts[status]) for status in LIFECYCLE_STATUSES]
