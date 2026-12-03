# Compose Food4Thought's health, restaurant, account, cart, checkout and order APIs
# with shared validation and OpenAPI settings. Serve the frontend alongside them.

from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.api.errors import request_validation_error
from app.api.openapi import install_openapi
from app.api.routes import (
    carts, checkout, customers, deliveries, health, order_details, order_history, reports, restaurants,
)

# Resolved from this file, not the working directory, so uvicorn can start anywhere.
FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"

app = FastAPI(
    title="Food4Thought API",
    description="COSC 310 food-delivery application backend.",
)

app.add_exception_handler(RequestValidationError, request_validation_error)

app.include_router(health.router)
app.include_router(restaurants.router)
app.include_router(customers.router)
app.include_router(carts.router)
app.include_router(checkout.router)
app.include_router(order_history.router)
app.include_router(order_details.router)
app.include_router(reports.router)
app.include_router(deliveries.router)

install_openapi(app)

# The static customer page calls the same REST API as any other client.
app.mount("/app", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")


@app.get("/", include_in_schema=False)
def open_frontend() -> RedirectResponse:
    return RedirectResponse("/app/")
