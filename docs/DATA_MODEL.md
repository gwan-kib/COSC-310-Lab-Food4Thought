# Data model and persistence

## Authority and implementation status

The [M1 contract](M1_API_CONTRACT.md#persistence-and-layer-boundaries) describes the restaurant/menu baseline. The [M2 contract](M2_API_CONTRACT.md) began as the #77 proposal; the customer, cart, session, staff and order repositories now implement the six-store baseline described below. Staff accounts are provisioned with `python -m app.scripts.create_staff_account` (#107). Cross-subsystem persistence/relationship checks for [#95](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/95) are now merged in [PR #132](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/132), with a [real-store verification matrix](CROSS_SUBSYSTEM_VERIFICATION.md). Complete customer-to-order workflow testing and final assessed-revision sign-off remain under [#101](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/101) and the [M2 handoff audit](milestones/M2.md#m2-submission-readiness-audit-issue-104). Historical proposals are not proof that the final release passed.

## Store ownership and configuration

| Store | Existing / proposed file and override | Owner / format |
| --- | --- | --- |
| Restaurant/menu | Implemented `data/restaurants.json`, `RESTAURANTS_DATA_PATH` | Existing repository; Thomas owns #94 availability extension; JSON array of complete restaurant records |
| Customer | Implemented `data/customers.json`, `CUSTOMERS_DATA_PATH` (`app/repositories/customer.py`, #79–#82) | Sreeram; JSON array of public profile fields plus private password hash and server-owned customer role |
| Cart | Implemented `data/carts.json`, `CARTS_DATA_PATH` (`app/repositories/cart.py`, #85/#86) | Sreeram; JSON array of `CartRecord` objects |
| Order | Implemented `data/orders.json`, `ORDERS_DATA_PATH` | Thomas owns the JSON order array. Each checked-out cart revision has one purchase snapshot. Since #152 a fulfillment update replaces one order's `status`/`delivery` in a single atomic write and never changes the purchase snapshot |
| Delivery | Nested optional `delivery` inside its order in `data/orders.json` (#152) | Sreeram; `id`, `status` (`pending`, `driver_assigned`, `en_route`, `delivered`) and, once assigned, the saved `driver` `{id, name}`. The order and delivery states must agree (M3 workflow contract) or the store is treated as corrupt |
| Driver roster | Implemented read-only `data/drivers.json`, `DRIVERS_DATA_PATH` (`app/repositories/driver.py`, #152) | Sreeram; JSON array of `{id, name}` demo drivers with unique IDs; no credentials |
| Staff account | Implemented `data/staff.json`, `STAFF_DATA_PATH` (`app/repositories/staff.py`, #107) | Sreeram (#78); provisioned restaurant users and administrators: `id`, `name`, `email`, `role`, `restaurant_ids`, Argon2id `password_hash` |
| Session | Implemented `data/sessions.json`, `SESSIONS_DATA_PATH` (#80) | Sreeram (#78); `token_sha256`, `account_id`, `account_type`, `issued_at`, `expires_at`; never the token itself |

New repositories should match M1's explicit `path: Path | str | None` injection,
resolve overrides at construction rather than import time, and keep file I/O out
of routes/services. The staff repository validates, reads and adds provisioned accounts; the
provisioning command is #107. Session storage, Argon2id password hashing and bearer-token
identity are implemented as agreed in [AUTH_DESIGN.md](AUTH_DESIGN.md) (#78).
The [shared fixtures](../tests/conftest.py) isolate project stores in tests. New JSON-array stores should use `app/core/json_file.py` (#96) for strict UTF-8 parsing, exact large-integer round trips, store-specific failures, and atomic replacement with best-effort temporary-file cleanup. Customer, session and cart repositories use the helper for writes and reads; staff uses its reader, the order reader uses `loads_exact`, and restaurant/order writes retain their existing implementations.

Feature PRs must initialize deliberately empty new stores and explain first-run
configuration in both setup guides when implemented. Once configured, a missing,
malformed or unreadable file is an error, not an automatic empty database.
No new representative data files are introduced by #77. Keep private credentials
out of public projections; demo customers/addresses must be fictional.

## Identifiers and relationships

| Entity/key | Scope and invariant | Validation owner |
| --- | --- | --- |
| Restaurant `id` | Unique among restaurants, opaque and stable; M1 IDs retained | Existing restaurant repository |
| Menu item `(restaurant_id, id)` | ID unique inside its containing restaurant; no independently stored menu ID | Existing repository plus #94 |
| Customer `id` | Unique and stable; normalized login email also unique | Sreeram |
| Cart `id`, `customer_id` | Unique cart ID; at most one active cart record per customer; customer reference exists | Sreeram / integration #95 |
| Cart item `(cart.restaurant_id, item_id)` | One line per item; positive strict integer quantity; item belongs to that parent | Sreeram against catalog boundary |
| Order `id`, `customer_id`, `restaurant_id` | Unique stable order ID, valid customer and restaurant at creation | Thomas |
| Order `(source_cart_id, source_cart_revision)` | Unique durable checkout attempt; must correspond to the owned cart at initial save | Thomas against customer/cart boundary |
| Order item `(order.restaurant_id, item_id)` | Valid purchased parent/item at checkout; names/prices/quantity frozen | Thomas |

Services generate collision-checked UUID4s for new entity IDs. Seed IDs like
`customer-001` remain valid; never require UUID-only lookups, regenerate IDs on
reload, or derive them from mutable text/array positions. Duplicate IDs, duplicate
cart customers, duplicate scoped lines or duplicate attempt keys in stored data
are corruption, not a reason to choose the first record. Structural repository
validation precedes writes. Services validate cross-store references under the
workflow lock; repositories do not import each other to own business rules.

## Records and projections

`Customer`: implemented `id`, `name`, `email`, `delivery_address`, `status`.
The complete stored record additionally holds a library-produced `password_hash`
and server-assigned customer role. Never serialize the complete record through a
public response model. Deactivation (#115) sets `inactive`, preserves the ID,
cart and orders, and does not support reactivation or cascade deletion. See the
contract's source gap before treating any field/permission as final.

`CartRecord`: `id`, `customer_id`, nonnegative integer `revision`, nullable
`restaurant_id`, `items: [{item_id, quantity}]`. Prices, names, totals and
`checkout_order_id` are read projections, not stored authorities. The empty state
requires null restaurant and empty items together. Normal edits and successful
checkout reset increment revision on actual change; reset preserves the cart ID.
Item removal (#88) uses the same record and atomic save: it removes only the selected
line, preserves all IDs and other quantities, increments revision once, and sets
`restaurant_id` to null only when no lines remain. No migration or new store is needed.

`CartView` adds current line `name`, `unit_price`, `line_total`, `available`, and
`subtotal`, `total`, plus nullable `checkout_order_id`. The latter is derived by
querying orders for the current cart/revision. It signals an order already saved
whose cart reset needs recovery. Reads of inconsistent references fail; do not
silently omit items. A valid unavailable item stays visible with its current price.

### Order receipts

| Data | When it is read or saved |
| --- | --- |
| Order ID, customer ID, restaurant ID and name, source cart ID and revision | Saved at checkout. The restaurant ID together with the item ID identifies the purchased menu item. The cart ID and revision identify the receipt when checkout is retried. |
| Item ID and name, quantity, unit price, line total, subtotal and total | Saved at the prices validated for this purchase. Renaming, repricing or taking an item off sale leaves the receipt readable. |
| Delivery address | Copied from the customer at checkout. A subsequent purchase uses the address and prices current at that checkout. |
| Account, session and ownership | Checked on each request. Inactive customers retain access to their own history and details. Checkout, including replay, requires an active customer. Receipt reads use the saved order for all purchase details. |
| Order status | Fulfillment state. New orders start at `pending`. Customer history, detail and checkout replay report the saved state, including `delivered` and `cancelled`. They display an M2 `placed` receipt as `pending` without rewriting the stored order. |

Restaurant order lists and details use the same saved receipt and preserve insertion order.
Assigned restaurant staff can confirm a Pending order, start preparing a Confirmed order,
and mark a Preparing order Ready. The active owner or assigned staff can cancel a Pending
or Confirmed order. A repeat of the current allowed target returns the saved receipt without
writing. A conflicting transition returns 409. Customer cancellation and restaurant changes
share the workflow lock across the scope check, status check, and save. The repository
compares all `PurchaseSnapshot` fields before replacing the record at its original position.
Delivered and Cancelled receipts remain readable.

The [M2 example bundle](examples/m2.json) contains public response and stored cart examples with fictional credentials. Its receipt records two items totaling `39.00`, status `placed`, and no delivery or driver fields.
The [receipt tests](../tests/test_checkout_api.py) exercise both purchases around a price and address change and reread mixed M2 and terminal records.
The [M3 workflow contract](milestone3/M3_WORKFLOW_CONTRACT.md) and merged #151–#153 implement cancellation and delivery writes. Delivery creation is Ready-only; the saved driver is assigned before pickup; pickup writes `picked_up` / `en_route` and completion writes `delivered` / `delivered` in one order-file replacement. Repeating an already committed target returns the saved view. All updates preserve the purchase snapshot. The [staff-access refactor](milestone3/REFACTOR_164_STAFF_ACCESS.md) centralizes current-role and assignment checks. Reports read the saved order store: revenue counts delivered orders only; item quantities count all saved purchases (including cancelled); status counts normalize legacy `placed` to `pending`. Report reads do not mutate stores.

## Consistency and compatibility

Each repository reads and validates the complete store before a mutation and
validates the complete result before saving. Atomic same-directory replacement
and a process-shared repository mutation lock retain M1's failure guarantees.
Unknown complete restaurant fields remain preserved; do not write public read
models back over full stored records. Legacy omitted `menu_items` still means an
empty menu; an omitted menu `available` now reads as true. A successful full-file save materializes that default on legacy items, including unrelated items. An explicit false is preserved.
Explicit null/invalid values are corruption. Reads never migrate data implicitly.

Removing a menu item stores `active: false` on its existing record. An omitted
`active` means the item is on the menu. The separate `available` flag controls
temporary availability. Both flags must be true to order an item. An existing
cart still resolves a removed line by ID so the customer can see and remove it.
Order history reads names, quantities and prices from the saved purchase.

Multiple files are not a transaction. The contract's workflow lock serializes
customer status/address changes, menu changes, cart changes, and checkout in one
process, acquiring repository locks only inside that boundary. Validate before
writing, save the immutable order first, then conditionally reset the exact cart
revision. The saved order is the durable receipt for lost responses or failed
reset. Cart mutations consult that receipt and reject edits until recovery.
The full [retry policy](M2_API_CONTRACT.md#checkout-ordering-failures-and-retry-contract)
also prevents clearing a later cart revision. No claim of multiworker/external
writer coordination or power-loss durability is made. An embedded delivery and its parent order are one atomic file replacement, not a separate two-file transaction. The [M3 test matrix](TESTING.md#m3-integration-and-regression-evidence-163) records the exercised failure/retry boundaries; final image-archive verification remains #166.

Checkout acquires [the workflow lock](../app/core/workflow.py). The other
writers must acquire that same lock for cross-store serialization to hold in the
integrated app. Customer authentication and repository adapters are implemented,
and cart create/read/add HTTP routes are provided by #115, with item removal in #88.
The [checkout route](../app/api/routes/checkout.py) uses the same cart and order stores for purchases and retries.

## Verification responsibilities

Use the [disposable store fixture](../tests/conftest.py) as a starting
point for feature tests. It points all proposed customer/cart/order paths into
`tmp_path` and reuses the existing isolated restaurant copy. The root test guard
already hashes **all** files under `data/`, so it covers future stores without a
second guard; new owners must extend configuration assertions and any auth-store
isolation. Never execute a default-backed writer against committed seed data.

Feature repository tests verify serialization, corrupt/duplicate records,
preservation on failure, fresh-instance reload and ID stability. #95/#101 test
real cross-store relationships, concurrent edits/checkout and recovery after
restart. The current contract doubles exercise none of those file-backed
guarantees and are not final integration evidence.
