"""Restaurant order queue, preparation, and customer or staff cancellation."""

from contextlib import contextmanager
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException

from app.api.auth import ActiveCustomer, authentication_required
from app.api.routes.restaurants import get_manager_service
from app.core.storage import StorageFailure
from app.repositories.customer import CustomerRepository
from app.repositories.order import OrderRepository
from app.schemas.order import OrderModel, OrderView
from app.schemas.restaurant import ErrorResponse
from app.services.customer import CustomerInactiveError, CustomerNotFoundError, CustomerService
from app.services.order_details import OrderNotFoundError
from app.services.order_management import InvalidOrderTransition, OrderManagementService
from app.services.restaurant import AuthenticationRequired, PermissionDenied, RestaurantService


class RestaurantOrderStatusChange(OrderModel):
    status: Literal["confirmed", "preparing", "ready", "cancelled"]


class CustomerCancellation(OrderModel):
    status: Literal["cancelled"]


router = APIRouter(tags=["orders"])
QUEUE = "/restaurants/{restaurant_id}/orders"
ERRORS = {
    401: {"model": ErrorResponse, "description": "Missing or invalid identity",
          "headers": {"WWW-Authenticate": {"schema": {"type": "string"}}}},
    403: {"model": ErrorResponse, "description": "Wrong role, missing assignment or inactive customer"},
    500: {"model": ErrorResponse, "description": "Fulfillment data is unavailable"},
}
DETAIL_ERRORS = ERRORS | {404: {"model": ErrorResponse, "description": "Order missing or outside caller's scope"}}
STATUS_ERRORS = DETAIL_ERRORS | {409: {"model": ErrorResponse, "description": "Invalid order transition"}}


def get_order_management_service() -> OrderManagementService:
    return OrderManagementService(OrderRepository())


Service = Annotated[OrderManagementService, Depends(get_order_management_service)]
Manager = Annotated[RestaurantService, Depends(get_manager_service)]


@contextmanager
def fulfillment_errors():
    try:
        yield
    except (CustomerNotFoundError, AuthenticationRequired):
        raise authentication_required() from None
    except CustomerInactiveError:
        raise HTTPException(403, "Customer is inactive") from None
    except PermissionDenied:
        raise HTTPException(403, "Operation not permitted") from None
    except OrderNotFoundError:
        raise HTTPException(404, "Order not found") from None
    except InvalidOrderTransition:
        raise HTTPException(409, "Invalid order transition") from None
    except StorageFailure:
        raise HTTPException(500, "Fulfillment data is unavailable") from None


@router.get(QUEUE, response_model=list[OrderView], responses=ERRORS, summary="List assigned restaurant orders")
def restaurant_orders(restaurant_id: str, manager: Manager, service: Service) -> list[OrderView]:
    """Return the restaurant's saved receipts in insertion order, including delivered and cancelled orders."""
    with fulfillment_errors():
        orders = service.restaurant_orders(restaurant_id, manager.require_assigned_restaurant_user)
        return [OrderView.of(order) for order in orders]


@router.get(QUEUE + "/{order_id}", response_model=OrderView, responses=DETAIL_ERRORS,
            summary="Read an assigned restaurant order")
def restaurant_order(restaurant_id: str, order_id: str, manager: Manager, service: Service) -> OrderView:
    """Read current status and purchased values. A missing or foreign order returns 404."""
    with fulfillment_errors():
        order = service.restaurant_order(restaurant_id, order_id, manager.require_assigned_restaurant_user)
        return OrderView.of(order)


@router.patch(QUEUE + "/{order_id}/status", response_model=OrderView, responses=STATUS_ERRORS,
              summary="Advance or cancel an assigned restaurant order")
def change_status(restaurant_id: str, order_id: str, request: RestaurantOrderStatusChange,
                  manager: Manager, service: Service) -> OrderView:
    """Confirm a Pending order, prepare a Confirmed order, mark a Preparing order Ready, or cancel
    a Pending or Confirmed order. Repeating the current target returns the saved receipt.
    """
    with fulfillment_errors():
        order = service.change_status(restaurant_id, order_id, request.status, manager.require_assigned_restaurant_user)
        return OrderView.of(order)


@router.patch("/customers/me/orders/{order_id}/status", response_model=OrderView, responses=STATUS_ERRORS,
              summary="Cancel my Pending or Confirmed order")
def cancel_my_order(order_id: str, request: CustomerCancellation, principal: ActiveCustomer, service: Service) -> OrderView:
    """Cancel an eligible owned order or retrieve the same receipt if it was already cancelled."""
    with fulfillment_errors():
        order = service.cancel_owned_order(principal, CustomerService(CustomerRepository()), order_id)
        return OrderView.of(order)
