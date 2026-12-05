# Define Food4Thought's request models, public restaurant/menu responses, and
# complete stored records. Write models validate text, prices, and supplied update
# fields; stored restaurant records retain legacy values and project to restaurant
# responses without exposing embedded menus or extras.

from decimal import Decimal
from typing import Annotated, Self

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StringConstraints,
    model_validator,
)
from pydantic.json_schema import SkipJsonSchema


WriteText = Annotated[
    str, StringConstraints(strict=True, strip_whitespace=True, min_length=1)
]
MAX_MENU_ITEM_PRICE = Decimal("999.00")


def normalize_price(value: str) -> str:
    price = Decimal(value)
    if price > MAX_MENU_ITEM_PRICE:
        raise ValueError(f"Price must be at most {MAX_MENU_ITEM_PRICE}")
    return format(price, ".2f")


WritePrice = Annotated[
    str,
    StringConstraints(strict=True, pattern=r"^[0-9]+(\.[0-9]{1,2})?$"),
    AfterValidator(normalize_price),
    Field(description=(
        f"Decimal string from 0 to {MAX_MENU_ITEM_PRICE} inclusive, "
        "with at most two fractional digits."
    )),
]


class Restaurant(BaseModel):
    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    cuisine: str = Field(min_length=1)
    description: str = Field(min_length=1)


class RestaurantCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: WriteText
    cuisine: WriteText
    description: WriteText


class RestaurantUpdate(BaseModel):
    """Supply at least one mutable field; omission preserves its stored value."""

    model_config = ConfigDict(extra="forbid", json_schema_extra={"minProperties": 1})

    # None represents omission internally, but is not valid request input.
    # Factories avoid documenting a null default in the non-nullable schema.
    name: WriteText | SkipJsonSchema[None] = Field(default_factory=lambda: None)
    cuisine: WriteText | SkipJsonSchema[None] = Field(default_factory=lambda: None)
    description: WriteText | SkipJsonSchema[None] = Field(default_factory=lambda: None)

    @model_validator(mode="after")
    def validate_changes(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("At least one restaurant field must be supplied")
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Supplied restaurant fields cannot be null")
        return self


class MenuItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: WriteText
    description: WriteText
    price: WritePrice
    available: StrictBool = True


class MenuItemUpdate(BaseModel):
    """Supply only changed item fields; null is not an alternative to omission."""

    model_config = ConfigDict(extra="forbid", json_schema_extra={"minProperties": 1})

    # Match RestaurantUpdate: omission is internal None, never a documented default.
    name: WriteText | SkipJsonSchema[None] = Field(default_factory=lambda: None)
    description: WriteText | SkipJsonSchema[None] = Field(default_factory=lambda: None)
    available: StrictBool | SkipJsonSchema[None] = Field(default_factory=lambda: None)
    price: WritePrice | SkipJsonSchema[None] = Field(default_factory=lambda: None)

    @model_validator(mode="after")
    def validate_changes(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("At least one menu item field must be supplied")
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Supplied menu item fields cannot be null")
        return self


class MenuItem(MenuItemCreate):
    id: str = Field(min_length=1)


class StoredMenuItem(MenuItem):
    # Write the marker only for removed rows. Legacy and current active rows share a format.
    active: StrictBool = Field(default=True, exclude_if=lambda active: active)


class RestaurantRecord(BaseModel):
    """Complete stored record; legacy records may omit their empty menu."""

    # Existing M0 reads ignored extra fields; retain them across new writes.
    model_config = ConfigDict(extra="allow")

    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    cuisine: str = Field(min_length=1)
    description: str = Field(min_length=1)
    menu_items: list[StoredMenuItem] = Field(default_factory=list)

    def as_restaurant(self) -> Restaurant:
        return Restaurant.model_validate(self.model_dump(exclude={"menu_items"}))


class Menu(BaseModel):
    """Read projection of one restaurant's single menu; not stored separately."""

    restaurant_id: str
    items: list[MenuItem]


class ErrorResponse(BaseModel):
    detail: str
