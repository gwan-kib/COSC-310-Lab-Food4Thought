"""Expose delivery creation, driver assignment and the driver roster to restaurant staff (#152).
Route dependencies require a signed-in restaurant user; the delivery service checks the
current restaurant assignment and delivery rules, and this module maps its errors to HTTP.
"""

from contextlib import contextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.api.auth import authentication_required, require_restaurant_user
from app.core.storage import StorageFailure
from app.repositories.staff import StaffDataError
from app.schemas.customer import Principal
from app.schemas.order import AssignDriverRequest, DeliveryView, Driver
from app.schemas.restaurant import ErrorResponse
from app.services.delivery import (
    DeliveryConflictError, DeliveryNotFoundError, DeliveryService, DriverNotFoundError,
    FulfillmentAccessDenied, FulfillmentAuthenticationRequired, OrderNotFoundError,
)

router = APIRouter(prefix="/restaurants/{restaurant_id}", tags=["deliveries"])

FULFILLMENT_ERROR = "Fulfillment data is unavailable"
ERRORS = {
    401: {"model": ErrorResponse, "description": "Missing, invalid or expired identity",
          "headers": {"WWW-Authenticate": {"schema": {"type": "string"}, "description": "Bearer"}}},
    403: {"model": ErrorResponse, "description": "Caller is not a restaurant user assigned to this restaurant"},
    500: {"model": ErrorResponse, "description": "Order, driver or staff data is unavailable"},
}
NOT_FOUND = {404: {"model": ErrorResponse,
                   "description": "Order missing or at another restaurant, delivery not created, or unknown driver"}}
CONFLICT = {409: {"model": ErrorResponse,
                  "description": "Order is not Ready, or a different driver is already assigned"}}


def get_delivery_service(
    principal: Annotated[Principal, Depends(require_restaurant_user)],
) -> DeliveryService:
    return DeliveryService(principal)


Service = Annotated[DeliveryService, Depends(get_delivery_service)]


@contextmanager
def fulfillment_errors():
    try:
        yield
    except FulfillmentAuthenticationRequired:
        raise authentication_required() from None
    except FulfillmentAccessDenied:
        raise HTTPException(403, "Operation not permitted") from None
    except OrderNotFoundError:
        raise HTTPException(404, "Order not found") from None
    except DeliveryNotFoundError:
        raise HTTPException(404, "Delivery not found") from None
    except DriverNotFoundError:
        raise HTTPException(404, "Driver not found") from None
    except DeliveryConflictError as exc:
        raise HTTPException(409, str(exc)) from None
    except StaffDataError:
        raise HTTPException(500, "Authentication data is unavailable") from None
    except StorageFailure:
        raise HTTPException(500, FULFILLMENT_ERROR) from None


@router.get("/drivers", response_model=list[Driver], summary="List drivers", responses=ERRORS,
            description="The assigned restaurant user reads the demo driver roster, sorted by ID.")
def list_drivers(restaurant_id: str, service: Service) -> list[Driver]:
    with fulfillment_errors():
        return service.list_drivers(restaurant_id)


@router.post(
    "/orders/{order_id}/delivery", response_model=DeliveryView, status_code=status.HTTP_201_CREATED,
    summary="Create the delivery for a Ready order",
    description=(
        "The assigned restaurant user creates a Pending delivery for a Ready order; the order "
        "stays Ready. Repeating the request returns the existing delivery with 200 and does "
        "not write again, even after the delivery has progressed."
    ),
    responses={**ERRORS, **NOT_FOUND, **CONFLICT,
               200: {"model": DeliveryView, "description": "The delivery already existed"}},
)
def create_delivery(restaurant_id: str, order_id: str, service: Service, response: Response) -> DeliveryView:
    with fulfillment_errors():
        view, created = service.create_delivery(restaurant_id, order_id)
    if not created:
        response.status_code = status.HTTP_200_OK
    return view


@router.get("/orders/{order_id}/delivery", response_model=DeliveryView, summary="Read an order's delivery",
            responses={**ERRORS, **NOT_FOUND},
            description="The assigned restaurant user reads the delivery saved with the order.")
def get_delivery(restaurant_id: str, order_id: str, service: Service) -> DeliveryView:
    with fulfillment_errors():
        return service.get_delivery(restaurant_id, order_id)


@router.patch(
    "/orders/{order_id}/delivery/driver", response_model=DeliveryView, summary="Assign a driver",
    description=(
        "The assigned restaurant user assigns a roster driver to a Pending delivery, saving "
        "the driver's current name. Repeating the same driver returns 200 without a write; a "
        "different driver after assignment is a 409."
    ),
    responses={**ERRORS, **NOT_FOUND, **CONFLICT,
               422: {"description": "The body must be exactly `{\"driver_id\": \"...\"}`"}},
)
def assign_driver(restaurant_id: str, order_id: str, request: AssignDriverRequest,
                  service: Service) -> DeliveryView:
    with fulfillment_errors():
        return service.assign_driver(restaurant_id, order_id, request.driver_id)
