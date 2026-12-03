"""Read Food4Thought's driver roster, the demo drivers restaurant staff can assign (#152).
The roster is read-only reference data; assignments copy a driver's name onto the delivery.
"""

from pathlib import Path

from pydantic import TypeAdapter, ValidationError

from app.core.config import get_drivers_data_path
from app.core.json_file import loads_exact
from app.core.storage import StorageFailure
from app.schemas.order import Driver


class DriverDataError(StorageFailure):
    """The driver roster could not be read or validated."""


_drivers = TypeAdapter(list[Driver])


class DriverRepository:
    def __init__(self, path: Path | str | None = None) -> None:
        self.path = Path(path) if path is not None else get_drivers_data_path()

    def list_drivers(self) -> list[Driver]:
        """Every driver, sorted by ID; duplicate IDs make the roster unusable."""
        try:
            drivers = _drivers.validate_python(loads_exact(self.path.read_bytes()))
        except (OSError, ValueError, ValidationError) as exc:
            raise DriverDataError("Driver data is unavailable") from exc
        if len({driver.id for driver in drivers}) != len(drivers):
            raise DriverDataError("Driver data is unavailable")
        return sorted(drivers, key=lambda driver: driver.id)

    def get_driver(self, driver_id: str) -> Driver | None:
        return next((driver for driver in self.list_drivers() if driver.id == driver_id), None)
