# Align Food4Thought's generated OpenAPI responses with the restaurant, menu and
# M2 cart/order contracts. Remove automatic 422 documentation only from explicitly listed
# operations with opaque string IDs, leaving runtime validation and other
# operations' schemas intact.

from collections.abc import Collection
from typing import Any

from fastapi import FastAPI

# Operations the contracts define as having no 422: their only path input is an
# opaque, non-empty string path segment, so request validation cannot fail.
# Add an operation here only when the contract says so; any other operation,
# including a GET with a validated path parameter, keeps FastAPI's 422.
CONTRACT_NO_VALIDATION_ERROR_OPERATIONS: frozenset[tuple[str, str]] = frozenset(
    {
        ("get", "/restaurants/{restaurant_id}"),
        ("get", "/restaurants/{restaurant_id}/menu"),
        ("get", "/customers/me/orders/{order_id}"),
        ("get", "/restaurants/{restaurant_id}/orders"),
        ("get", "/restaurants/{restaurant_id}/orders/{order_id}"),
        ("delete", "/customers/me/cart/items/{item_id}"),
        ("delete", "/restaurants/{restaurant_id}/menu/items/{item_id}"),
        # M3 delivery routes without a body (#152).
        ("get", "/restaurants/{restaurant_id}/drivers"),
        ("post", "/restaurants/{restaurant_id}/orders/{order_id}/delivery"),
        ("get", "/restaurants/{restaurant_id}/orders/{order_id}/delivery"),
    }
)


def remove_validation_errors(
    schema: dict[str, Any], operations: Collection[tuple[str, str]]
) -> dict[str, Any]:
    """Remove the automatic 422 response from each listed (method, path) operation."""
    for method, path in operations:
        operation = schema.get("paths", {}).get(path, {}).get(method)
        if operation is not None:
            operation.get("responses", {}).pop("422", None)
    return schema


def install_openapi(
    app: FastAPI,
    operations: Collection[tuple[str, str]] = CONTRACT_NO_VALIDATION_ERROR_OPERATIONS,
) -> None:
    """Post-process the generated schema once, when FastAPI first builds it."""
    generate_default_schema = app.openapi

    def openapi() -> dict[str, Any]:
        if app.openapi_schema is None:
            remove_validation_errors(generate_default_schema(), operations)
        return app.openapi_schema

    app.openapi = openapi
