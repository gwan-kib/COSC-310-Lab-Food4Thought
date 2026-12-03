"""Expose Food4Thought's read-only administrator reports over HTTP (#156).
Only administrators may read them; storage failures become one generic 500.
"""

from collections.abc import Callable
from typing import Annotated, TypeVar

from fastapi import APIRouter, Depends, HTTPException

from app.api.auth import require_administrator
from app.repositories.order import OrderDataError, OrderRepository
from app.schemas.customer import Principal
from app.schemas.report import MostOrderedItem, OrderStatusCount, RestaurantRevenue
from app.schemas.restaurant import ErrorResponse
from app.services.reports import ReportService

router = APIRouter(prefix="/admin/reports", tags=["reports"])

ERRORS = {
    401: {"model": ErrorResponse, "description": "Missing, invalid or expired token"},
    403: {"model": ErrorResponse, "description": "Caller is not an administrator"},
    500: {"model": ErrorResponse, "description": "Order data is unavailable or invalid"},
}
Administrator = Annotated[Principal, Depends(require_administrator)]
Row = TypeVar("Row")


def get_report_service() -> ReportService:
    return ReportService(OrderRepository())


Service = Annotated[ReportService, Depends(get_report_service)]


def _report(compute: Callable[[], list[Row]]) -> list[Row]:
    try:
        return compute()
    except OrderDataError as exc:
        raise HTTPException(500, "Report data is unavailable") from exc


@router.get("/restaurant-revenue", response_model=list[RestaurantRevenue], responses=ERRORS,
            summary="Revenue by restaurant (delivered orders)",
            description="Administrator only. Sums the saved totals of **delivered** orders per restaurant; "
                        "cancelled and unfinished orders add nothing. Sorted by revenue (highest first), then "
                        "restaurant ID. Returns `[]` when nothing has been delivered.")
def restaurant_revenue(_: Administrator, service: Service) -> list[RestaurantRevenue]:
    return _report(service.restaurant_revenue)


@router.get("/most-ordered-items", response_model=list[MostOrderedItem], responses=ERRORS,
            summary="Most-ordered items (all statuses)",
            description="Administrator only. Sums purchased quantities across every saved order, cancelled "
                        "included, grouped by restaurant ID and item ID. Sorted by quantity (highest first), "
                        "then restaurant ID and item ID. Names come from the latest saved snapshot.")
def most_ordered_items(_: Administrator, service: Service) -> list[MostOrderedItem]:
    return _report(service.most_ordered_items)


@router.get("/order-counts-by-status", response_model=list[OrderStatusCount], responses=ERRORS,
            summary="Order counts by status",
            description="Administrator only. Counts each saved order once in its current status, with "
                        "legacy `placed` counted as `pending`. Always returns all seven lifecycle states in "
                        "order, Cancelled last, including zero counts.")
def order_counts_by_status(_: Administrator, service: Service) -> list[OrderStatusCount]:
    return _report(service.order_counts_by_status)
