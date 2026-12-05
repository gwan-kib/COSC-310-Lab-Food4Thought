# Coordinate Food4Thought's restaurant filtering, resource lookups, and management
# operations without depending on HTTP. Apply changes to current records through
# repository mutation callbacks, keeping generated IDs and menu-item lookups scoped
# to the appropriate resource.

from uuid import uuid4

from app.core.workflow import workflow_lock
from app.repositories.staff import StaffRepository
from app.schemas.customer import Principal
# The two errors are re-exported for existing route and test imports.
from app.services.staff_access import AuthenticationRequired, PermissionDenied, StaffAccess  # noqa: F401
from app.repositories.restaurant import RestaurantRepository
from app.schemas.restaurant import (
    Menu,
    MenuItem,
    MenuItemCreate,
    MenuItemUpdate,
    Restaurant,
    RestaurantCreate,
    RestaurantRecord,
    RestaurantUpdate,
    StoredMenuItem,
)


class RestaurantNotFoundError(Exception):
    """No restaurant exists with the requested identifier."""


class MenuItemNotFoundError(Exception):
    """No item exists with the requested identifier under this restaurant."""


class RestaurantService:
    """Provide restaurant discovery and management through the repository boundary."""

    def __init__(
        self, repository: RestaurantRepository, *,
        principal: Principal | None = None, staff: StaffRepository | None = None,
    ) -> None:
        self.repository = repository
        self.principal = principal
        # Shared with the delivery workflow (#164) so staff rules are decided in one place.
        self.access = StaffAccess(principal, staff)

    def require_assigned_restaurant_user(self, restaurant_id: str) -> None:
        """Authorize fulfillment (#151) against the caller's current restaurant assignments."""
        self.access.require_assigned_restaurant_user(restaurant_id)

    def list_restaurants(
        self, cuisine: str | None = None, *, name: str | None = None
    ) -> list[Restaurant]:
        """Return restaurants in stored order, optionally narrowed by cuisine and name.

        Cuisine must match the whole value; name may match any part of the name
        (#158). Both compare case-insensitively with casefold(), which also handles
        letters such as "ß" that lower() leaves unchanged, and both must match.
        """
        restaurants = self.repository.list_restaurants()
        if cuisine is not None:
            wanted = cuisine.strip().casefold()
            restaurants = [r for r in restaurants if r.cuisine.casefold() == wanted]
        if name is not None:
            fragment = name.strip().casefold()
            restaurants = [r for r in restaurants if fragment in r.name.casefold()]
        return restaurants

    def get_restaurant(self, restaurant_id: str) -> Restaurant:
        record = self.repository.get_record(restaurant_id)
        if record is None:
            raise RestaurantNotFoundError(restaurant_id)
        return record.as_restaurant()

    def get_menu(self, restaurant_id: str) -> Menu:
        # The repository only reports absence; treating it as an error is an
        # application decision, so it is made here rather than in storage.
        record = self.repository.get_record(restaurant_id)
        if record is None:
            raise RestaurantNotFoundError(restaurant_id)
        return Menu(restaurant_id=record.id, items=[item for item in record.menu_items if item.active])

    def create_restaurant(self, request: RestaurantCreate) -> Restaurant:
        self.access.require("administrator")

        def add(records: list[RestaurantRecord]) -> None:
            existing_ids = {record.id for record in records}
            identifier = str(uuid4())
            while identifier in existing_ids:
                identifier = str(uuid4())

            record = RestaurantRecord(
                id=identifier, **request.model_dump(), menu_items=[]
            )
            records.append(record)

        return self.repository.mutate_records(add)[-1].as_restaurant()

    def update_restaurant(
        self, restaurant_id: str, request: RestaurantUpdate
    ) -> Restaurant:
        manager = self.access.require("restaurant_user")
        changes = request.model_dump(exclude_unset=True)

        def update(records: list[RestaurantRecord]) -> None:
            # Look up current state inside the mutation lock, never a stale snapshot.
            for record in records:
                if record.id == restaurant_id:
                    self.access.require_assignment(manager, restaurant_id)
                    for field, value in changes.items():
                        setattr(record, field, value)
                    return
            raise RestaurantNotFoundError(restaurant_id)

        saved = self.repository.mutate_records(update)
        return next(record for record in saved if record.id == restaurant_id).as_restaurant()

    def add_menu_item(self, restaurant_id: str, request: MenuItemCreate) -> MenuItem:
        """Append an item to an existing restaurant and return its persisted form."""
        created_id: str | None = None

        def add(records: list[RestaurantRecord]) -> None:
            nonlocal created_id
            # Check the current parent and IDs inside the locked mutation.
            record = next((r for r in records if r.id == restaurant_id), None)
            if record is None:
                raise RestaurantNotFoundError(restaurant_id)
            self.access.require_assignment(manager, restaurant_id)

            existing_ids = {item.id for item in record.menu_items}
            identifier = str(uuid4())
            while identifier in existing_ids:
                identifier = str(uuid4())
            created_id = identifier
            record.menu_items.append(StoredMenuItem(id=identifier, **request.model_dump()))

        with workflow_lock:
            manager = self.access.require("restaurant_user")
            saved = self.repository.mutate_records(add)
        parent = next(record for record in saved if record.id == restaurant_id)
        return next(item for item in parent.menu_items if item.id == created_id)

    def update_menu_item(
        self, restaurant_id: str, item_id: str, request: MenuItemUpdate
    ) -> MenuItem:
        return self._change_menu_item(restaurant_id, item_id, request.model_dump(exclude_unset=True))

    def deactivate_menu_item(self, restaurant_id: str, item_id: str) -> None:
        self._change_menu_item(restaurant_id, item_id, {"active": False})

    def _change_menu_item(
        self, restaurant_id: str, item_id: str, changes: dict[str, str | bool]
    ) -> StoredMenuItem:

        def update(records: list[RestaurantRecord]) -> None:
            # Resolve both IDs against current state inside the shared mutation lock.
            parent = next((r for r in records if r.id == restaurant_id), None)
            if parent is None:
                raise RestaurantNotFoundError(restaurant_id)
            self.access.require_assignment(manager, restaurant_id)
            item = next((i for i in parent.menu_items if i.id == item_id), None)
            if item is None or not item.active:
                raise MenuItemNotFoundError(item_id)
            for field, value in changes.items():
                setattr(item, field, value)

        with workflow_lock:
            manager = self.access.require("restaurant_user")
            saved = self.repository.mutate_records(update)
        parent = next(record for record in saved if record.id == restaurant_id)
        return next(item for item in parent.menu_items if item.id == item_id)
