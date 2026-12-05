# M3 workflow, API, and persistence contract

Integration contract for [#148](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/148), originally proposed against M2 baseline `e1de8d8e` and merged through [PR #171](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/171). The M3 operations below are now implemented; the generated `/openapi.json` and [live contract tests](../../tests/test_m2_openapi_contract.py) are authoritative for exact schemas/statuses. See the [evaluator guide](EVALUATOR_GUIDE.md#api-and-authorization) for verification and current limitations.

Sources reviewed: [M3 assignment and team rubric](https://canvas.ubc.ca/courses/196634/assignments/2501642) §§3–4, 6, 8; [project features and business rules](https://canvas.ubc.ca/courses/196634/pages/project#features); [course workflow mockup](https://saved-camp-64731504.figma.site/); [M2 contract](../M2_API_CONTRACT.md) ([#77](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/77)) and [authentication design](../AUTH_DESIGN.md) ([#78](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/78)). The course requires eligible cancellation, ready-only delivery creation, a driver before dispatch, synchronized completion, and delivered-only restaurant revenue. The mockup supplies workflow and display details. Route names, retry semantics, and storage layout below are engineering decisions for team review.

## Order and delivery workflow

The API uses lowercase snake_case. On read, normalize legacy `placed` to `pending` for checkout responses, customer and restaurant order views, transition checks, and reports. New orders start at `pending`. Reading legacy orders requires no rewrite. Treat the absence of a stored delivery as null. Clients that accept old and new backend responses during development should display both `placed` and `pending` as **Pending**.

| Operation | Actor | Required current state | Saved result and display |
| --- | --- | --- | --- |
| Checkout | Active customer | Owned saved receipt, or valid current cart, restaurant and menu for a new purchase | New order `pending` (**Pending**), delivery absent; replay returns the saved order |
| Confirm | Assigned restaurant user | Order `pending` (including legacy `placed`) | Order `confirmed` (**Confirmed**) |
| Start preparing | Assigned restaurant user | Order `confirmed` | Order `preparing` (**Preparing**) |
| Mark ready | Assigned restaurant user | Order `preparing` | Order `ready` (**Ready**, awaiting pickup) |
| Cancel | Active customer who owns the order, or assigned restaurant user | Order `pending` or `confirmed` | Order `cancelled` (**Cancelled**), remains retrievable |
| Create delivery | Assigned restaurant user | Order `ready`, delivery absent | Order stays `ready`, delivery `pending` (**Pending**) |
| Assign driver | Assigned restaurant user | Order `ready`, delivery `pending` | Order stays `ready`, delivery `driver_assigned` (**Driver Assigned**) |
| Mark picked up | Assigned restaurant user | Order `ready`, delivery `driver_assigned` with a driver | Order `picked_up` (**Picked Up** for staff; **Out for delivery** for customers); delivery `en_route` (**En Route**) |
| Mark delivered | Assigned restaurant user | Order `picked_up`, delivery `en_route` | Order and delivery `delivered` (**Delivered**) |

The mockup offers Cancel Order to the owner in My Orders and order detail while Pending or Confirmed. Staff can also cancel in those states; Preparing and later states cannot be cancelled. Delivered and Cancelled are terminal. Customer tracking shows Pending through Picked Up under **Active**, and Delivered and Cancelled under **Past**. Show Cancel Order in both customer views only for active owners in an eligible state. After success, display the returned Cancelled order in Past. On a 409, display the error and refresh the order so the UI reflects any concurrent staff progression. Customer tracking shows the assigned driver's saved display name when available, without exposing the driver roster or staff delivery endpoint.

The mockup creates a Pending delivery as soon as staff mark an order Ready. This contract proposes an explicit create operation so a failed delivery write can be retried independently. A backend/UI owner can present that call as a separate action in the ready-order queue. A ready order with no delivery is valid and can be resumed after reload. The milestone requires at most one active delivery per order. One retained delivery per order is sufficient because this contract has no delivery cancellation or reassignment flow.

## API handoff

Protected requests use the existing bearer token from `POST /auth/login`. Resolve the caller server-side. A restaurant user must have a **current assignment to the restaurant in the path**. Resolve orders and deliveries through that restaurant ID and the saved order ID. An administrator can read the three reports and retains their existing restaurant-creation permission. They receive no manager actions through the reporting role. Customers, including inactive customers, may read their own orders. Checkout and customer cancellation require an active customer; inactive customers retain read-only access to their own order history. The M2 role identifiers remain `customer`, `restaurant_user`, and `administrator`.

In the table, `R` is `/restaurants/{restaurant_id}` and `O` is `R/orders/{order_id}`. IDs are opaque, nonempty strings. JSON mutation bodies require the listed fields and reject unknown fields. Routes that list data return arrays. Keep M2 customer history in saved insertion order and use the same order for the scoped staff queue. The frontend can filter that queue locally.

| Method and path | Actor | Input | Success JSON |
| --- | --- | --- | --- |
| `POST /customers/me/checkout` | Active customer | `{"cart_id":"cart-1","cart_revision":4}` | 201 new or 200 replay, `{order: OrderView, cart_reset_pending: boolean}` |
| `GET /customers/me/orders` | Customer, own | No body | 200 `OrderView[]` |
| `GET /customers/me/orders/{order_id}` | Customer, own | No body | 200 `OrderView` |
| `PATCH /customers/me/orders/{order_id}/status` | Active customer, own | `{"status":"cancelled"}` only | 200 `OrderView` with `status: cancelled` |
| `GET R/orders` | Assigned restaurant user | No body | 200 `OrderView[]` |
| `GET O` | Assigned restaurant user | No body | 200 `OrderView` |
| `PATCH O/status` | Assigned restaurant user | `{"status":"confirmed"}`; targets `confirmed`, `preparing`, `ready`, `cancelled` | 200 `OrderView` |
| `GET R/drivers` | Assigned restaurant user | No body | 200 `Driver[]` sorted by ID |
| `POST O/delivery` | Assigned restaurant user | No body | 201 `DeliveryView`; 200 existing delivery if already created for that order |
| `GET O/delivery` | Assigned restaurant user | No body | 200 `DeliveryView`; 404 if absent |
| `PATCH O/delivery/driver` | Assigned restaurant user | `{"driver_id":"driver-1"}` | 200 `DeliveryView` |
| `PATCH O/delivery/status` | Assigned restaurant user | `{"status":"en_route"}`; targets `en_route`, `delivered` | 200 `DeliveryView` |
| `GET /admin/reports/restaurant-revenue` | Administrator | No body | 200 rows `{restaurant_id, restaurant_name, revenue}` |
| `GET /admin/reports/most-ordered-items` | Administrator | No body | 200 rows `{restaurant_id, restaurant_name, item_id, item_name, quantity}` |
| `GET /admin/reports/order-counts-by-status` | Administrator | No body | 200 rows `{status, count}` in lifecycle table order, with Cancelled last |

`OrderView` is the existing [Order response](../../app/schemas/order.py) with the expanded `status`, nullable `delivery_status`, and nullable `driver_name` (string or null). The customer and restaurant endpoints share this shape. Derive `driver_name` from the saved delivery's driver name, never from a live roster lookup. It is null when no delivery or driver exists (including legacy orders, Pending delivery, and Cancelled orders), and remains available from Driver Assigned through Delivered. Do not expose driver IDs, the roster, or staff-only delivery data through customer order routes. Here is an order after pickup. The same object can be placed inside a checkout receipt with the status at the time of the response.

```json
{
  "id": "order-1",
  "customer_id": "customer-1",
  "restaurant_id": "restaurant-1",
  "restaurant_name": "Cedar Bowl",
  "source_cart_id": "cart-1",
  "source_cart_revision": 4,
  "delivery_address": "12 Example Avenue",
  "status": "picked_up",
  "delivery_status": "en_route",
  "driver_name": "Sample Driver",
  "items": [
    {"item_id": "item-1", "name": "Tofu Bowl", "quantity": 2, "unit_price": "12.50", "line_total": "25.00"}
  ],
  "subtotal": "25.00",
  "total": "25.00"
}
```

`Driver` has `id` and `name`. Use a backend-owned roster of demo drivers with stable IDs, no credentials, and the same available roster for each assigned manager. The project and mockup use customer, restaurant, and administrator sign-in. Driver selection is a restaurant action. Resolve the submitted ID against the roster and capture the name at assignment. If a roster entry changes later, the saved assignment remains readable. `DeliveryView` includes `id`, `order_id`, `status`, `driver` (null before assignment), and the associated current `order_status`. Addresses can be displayed from the owned order and the restaurant record where available.

```json
{
  "id": "delivery-1",
  "order_id": "order-1",
  "status": "en_route",
  "driver": {"id": "driver-1", "name": "Sample Driver"},
  "order_status": "picked_up"
}
```

### Errors and retries

Retain M2's public envelopes. Clients make decisions from the HTTP status and display the returned detail. For 422, `detail` is a list of field diagnostics with `loc`, `msg`, and `type`, plus framework fields when present.

| HTTP | Meaning | Example JSON |
| --- | --- | --- |
| 401 | Missing, invalid, or expired identity; `WWW-Authenticate: Bearer` | `{"detail":"Authentication required"}` |
| 403 | Wrong role, missing restaurant assignment, or inactive customer attempting checkout or cancellation | `{"detail":"Operation not permitted"}` |
| 404 | Unknown owned resource or order under a different restaurant/customer; unknown roster ID | `{"detail":"Order not found"}` |
| 409 | Stale checkout revision, unorderable cart, invalid transition, delivery creation before Ready, or attempted driver replacement | `{"detail":"Invalid order transition"}` |
| 422 | Body or allowed-value validation failure | `{"detail":[{"loc":["body","status"],"msg":"Invalid status","type":"literal_error"}]}` |
| 500 | Unavailable, corrupt, or unsaved data | `{"detail":"Fulfillment data is unavailable"}` |

Resolve identity and role first. For restaurant fulfillment routes (including the driver roster), require the `restaurant_user` role and check the caller's current assignment to the restaurant in the path, then resolve the target inside that scope before evaluating state. For platform report routes (`GET /admin/reports/*`), require the `administrator` role without any restaurant-assignment check; administrators have platform-wide report access, not restaurant fulfillment permissions. For customer cancellation, revalidate the active customer and resolve the order by owner under the shared workflow lock before checking the current state. A missing or foreign order returns 404; a non-cancellation target or extra body field returns 422. Cancellation and staff progression use the same transition rule and lock: if staff have already moved the order to `preparing` or later (other than `cancelled`), return 409 without modifying the order. If cancellation wins first, a subsequent staff progression returns 409. Repeating cancellation of an owned, already-cancelled order returns 200 without another write. Missing and foreign order IDs share a 404 within the caller's authorized scope. Route dependencies enforce identity and role. Services enforce scope and state against fresh records. Storage errors return a generic message and remain distinguishable from absent records.

Current-target repeats of status PATCH return 200 with the saved result and do not write again. An earlier target after later progression returns 409, with no rollback. Repeating assignment with the same driver returns 200 without a write, including after pickup. A different driver after assignment returns 409. Delivery creation returns the existing delivery even after progression, so loss of a 201 cannot create a second record. After an uncertain customer or staff mutation, the client should read the order or delivery before trying again.

## Report definitions

Compute all reports from persisted orders and their purchased lines. Money is represented with two-decimal strings and summed in cents. Normalize `placed` to `pending` before aggregation. Any invalid stored data produces a storage error. Reports read a consistent order-store snapshot and do not trigger recovery writes.

| Report | Inclusion and grouping | Sorting and empty response |
| --- | --- | --- |
| Restaurant revenue | Delivered only. Sum the saved `total` once per order, grouped by `restaurant_id`. | Revenue descending, then restaurant ID ascending. `[]` without delivered orders. |
| Most-ordered items | All statuses, including Cancelled, matching the mockup's all-status scope. Sum saved line quantities by `(restaurant_id, item_id)`. | Quantity descending, then restaurant ID and item ID ascending. `[]` without orders. |
| Order counts by status | Count each order once in its normalized current state. | Pending, Confirmed, Preparing, Ready, Picked Up, Delivered, Cancelled, including zero-count rows. |

Use the historical display name from the last contributing record in saved insertion order for each group. Compare stable IDs lexically, case-sensitively. Names are labels rather than grouping keys. Status changes preserve record position, so delivery completion does not reorder existing snapshots. Avoid joining current catalog data for names, quantities, or revenue.

For the example order above, item rankings return `[{"restaurant_id":"restaurant-1","restaurant_name":"Cedar Bowl","item_id":"item-1","item_name":"Tofu Bowl","quantity":2}]` and revenue returns `[]`. After marking it delivered, revenue returns `[{"restaurant_id":"restaurant-1","restaurant_name":"Cedar Bowl","revenue":"25.00"}]`, and the counts move one order from `picked_up` to `delivered`. A second cancelled order increases its status and item counts but contributes no revenue.

## JSON durability and division of responsibility

**Order snapshot.** Preserve the saved order ID, customer and restaurant IDs, restaurant name, source cart ID/revision, delivery address, item IDs and names, quantities, unit and line prices, and subtotal/total. For a new purchase, checkout reads the current customer, restaurant and menu, validates and prices once, then saves those values. A receipt replay never reprices or changes the purchase snapshot. Subsequent restaurant, menu, and customer edits never rewrite purchase fields. Live account status, restaurant assignments, cart contents, and catalog availability remain in their existing stores. Order status and delivery data are fulfillment fields. Delivery references its parent order and uses the order's saved destination.

**Checkout touches two files.** Keep the M2 protocol in [CheckoutService](../../app/services/checkout.py). Hold the shared workflow lock across both branches. Revalidate the active customer first, then look up the unique receipt by cart ID/revision before validating the live cart, restaurant or menu.

1. **Owned receipt found:** Return 200 with the saved order (including current fulfillment state) and the result of conditionally resetting only its purchased cart revision. Do not validate the live cart revision, quantities, current restaurant, menu or prices again. A foreign receipt is not replayable and follows the M2 private-cart lookup and 404 `Cart not found` behavior.
2. **No receipt found:** Resolve the owned cart and validate its exact revision, nonempty contents and restaurant reference. Load the parent restaurant using the cart's `restaurant_id` and verify that the returned restaurant exists and its ID matches. A missing or mismatched restaurant is inconsistent stored data: return 500 (`Checkout data is unavailable`) without saving an order or resetting the cart. Only after this check, load one current menu snapshot for that restaurant, validate the purchased lines and quantities, recalculate totals, and save a new order. Only after a successful order save, conditionally reset that revision and return 201 with the saved order. Order-save failure leaves the cart intact and returns 500.

In both branches, if the reset fails, re-read the cart when possible and return the saved receipt with `cart_reset_pending: true` only when the old cart may remain. Replay the original request to finish the reset, including after restart or a lost response. A newer cart stays intact; a missing or advanced cart needs no reset and returns `cart_reset_pending: false`. The checkout service owns this ordering; cart and order repositories own their own persistence and invariants.

**Fulfillment touches one file.** Extend the existing [order repository](../../app/repositories/order.py) to store an optional nested delivery in each order record in `orders.json`. The service validates actor, ownership, current order/delivery states and driver, then constructs a single updated record preserving snapshot fields. The repository validates the full JSON array and replaces it once. Persisted delivery state must agree with the parent order: Ready allows absent, Pending or Driver Assigned; Picked Up requires En Route; Delivered requires a Delivered record; all earlier and Cancelled orders have no delivery. Pending delivery has no driver; Driver Assigned, En Route and Delivered require the saved driver. Reject contradictory records as storage errors. Pickup saves `picked_up/en_route` together. Completion saves `delivered/delivered` together. If replacement fails, both states stay at the previous saved pair. Readers see one complete version at a time. There is no separate deliveries file or new persistence mount in this proposal. The frontend should fetch the updated data rather than independently infer a committed transition.

**Locking and limits.** Acquire the [shared workflow lock](../../app/core/workflow.py) before any repository mutation lock. For same-process workflow writers this serializes read, validate, and replace. Keep the existing temp-file-in-target-directory and atomic-replace approach. Clean up failed temporary writes and return a generic API error while preserving diagnostics at the storage boundary. Keep one backend process owning the writable data. In-process locks do not coordinate additional workers, external writers, or multiple containers sharing the same data volume. Atomic replacement is a single-file guarantee and does not promise power-loss durability or a cross-file transaction. Use the checkout receipt to bridge the two-file gap.

| Work | Issue |
| --- | --- |
| Checkout validation, old-revision receipt recovery and cart UI | [#149](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/149) |
| Snapshot compatibility and historical integrity | [#150](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/150) |
| Restaurant order queue, shared transitions and customer/staff cancellation API | [#151](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/151) |
| Delivery creation and driver assignment | [#152](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/152) |
| Pickup/completion and atomic paired update | [#153](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/153) |
| Customer tracking, cancellation controls and driver display; restaurant controls | [#154](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/154), [#155](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/155) |
| Read-only reports and admin display | [#156](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/156), [#157](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/157) |
| Direct API authorization, Docker persistence, integrated regressions | [#160](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/160), [#161](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/161), [#163](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/163) |

For implementation verification, start from a legacy `placed` record, run the confirmed-to-delivered workflow, and verify eligible cancellation by both the owner and assigned staff, including legacy Pending, Confirmed, repeated cancellation, inactive customer, foreign order, wrong role, invalid target and Preparing-or-later conflicts. Verify competing cancellation and preparation requests cannot both succeed. Test both customer cancellation controls, refresh after 409, and confirm the cancelled receipt remains in Past. Check `driver_name` is null before assignment and equals the saved display name from assignment through delivery, even after a roster rename; verify customers cannot access staff delivery or roster routes. Exercise other-customer and other-restaurant requests directly. Verify that an administrator with no restaurant assignments can read all three platform reports, that non-administrators cannot, and that administrators cannot perform restaurant fulfillment actions. For a new checkout, simulate a missing or mismatched parent restaurant and expect 500 with no order save or cart reset. Verify that an owned receipt still replays after the parent restaurant is missing or changed. Fail checkout save and cart reset independently, and fail fulfillment replacement just before pickup and completion. Simulate a lost checkout response after reset, then replay the original revision after cart edits, menu changes and restart; expect 200 with the same saved order ID and prices and no change to newer cart contents. Reload persisted data after failure and replay to check the same order and delivery IDs, unchanged snapshots, and consistent reports.

The original contract requested team sign-off on cancellation eligibility, explicit Ready-to-delivery action, roster, public payloads, report rules and embedded delivery storage. The implementation and peer-review evidence are linked from the [M3 evaluator guide](EVALUATOR_GUIDE.md) and [Scrum record](../../scrum/M3-SCRUM-PLANNING-2026-11-27.md). This documentation update does not assert any unrecorded agreement.
