"""Convert between saved order records and the customer order view in Food4Thought tests.
Since #152 the customer API adds `delivery_status` and `driver_name` to the saved snapshot
and never exposes the stored delivery record, so tests compare the two through these helpers.
"""

VIEW_FIELDS = ("delivery_status", "driver_name")


def stored(view: dict) -> dict:
    """The saved record behind an order view with no delivery (pre-#152 shape)."""
    return {key: value for key, value in view.items() if key not in VIEW_FIELDS}


def view_of(record: dict) -> dict:
    """The customer view of a saved record that has no delivery yet. A legacy `placed`
    order reads as `pending` (#150); the saved record itself is never rewritten."""
    status = "pending" if record["status"] == "placed" else record["status"]
    return {**record, "status": status, "delivery_status": None, "driver_name": None}
