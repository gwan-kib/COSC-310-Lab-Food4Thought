"""Response rows for Food4Thought's administrator reports (#156).
Each row is computed from saved order snapshots; money is a two-decimal string.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.core.pricing import Money


class ReportRow(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class RestaurantRevenue(ReportRow):
    restaurant_id: str
    restaurant_name: str
    revenue: Money


class MostOrderedItem(ReportRow):
    restaurant_id: str
    restaurant_name: str
    item_id: str
    item_name: str
    quantity: int


class OrderStatusCount(ReportRow):
    status: Literal["pending", "confirmed", "preparing", "ready", "picked_up", "delivered", "cancelled"]
    count: int
