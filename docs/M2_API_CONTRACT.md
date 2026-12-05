# M2 API and persistence contract (design baseline)

M3 checkout creates `pending` orders. Customer history, detail and checkout replay also return `pending` for a saved M2 `placed` receipt. The [order data model](DATA_MODEL.md#order-receipts) describes current behavior. The M2 examples below retain the original format.

## Status, sources, and limits

Prepared for [#77](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/77)
on 2026-11-03. **This file preserves the original proposed interface, followed by implemented-feature notes, including the [merged #103 OpenAPI reconciliation](#implemented-openapi-reconciliation-103).** Since the baseline was written, authentication, customer/cart/order routes, a connected cart/checkout browser frontend and six-store persistence have merged. Use the [current README](../README.md#api-endpoints), [data model](DATA_MODEL.md), actual routes/tests and [M2 handoff audit](milestones/M2.md#m2-submission-readiness-audit-issue-104) to distinguish implemented behavior from outstanding end-to-end/release reviews. Historical “proposed” wording records the design stage.
[Thomas's review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/105#pullrequestreview-5791463356) on 2026-11-05 identified the checkout lock ordering,
adoption criteria and source traceability changes. See the
[adoption checklist](#contract-adoption) for the decisions still to record.

Source review:

- [M2 assignment](https://canvas.ubc.ca/courses/196634/assignments/2501640),
  inspected from the text captured on 2026-10-22: §2 workflow; §3 customer,
  authentication, cart, checkout and order scope; §4 cross-subsystem rules;
  §6 persistence; §7 tests; §8 API documentation. The live course page could not
  be verified for this revision.
- Historical `main` snapshot inspected on 2026-11-03, `87ce91c1a28648f849063a46620a7321a6d2e637`:
  [routes](../app/api/routes/restaurants.py), [schemas](../app/schemas/restaurant.py),
  [services](../app/services/restaurant.py), [repository](../app/repositories/restaurant.py),
  [configuration](../app/core/config.py), [frontend](../frontend/app.js), and
  [test isolation](../tests/conftest.py). It implements M1, not customers/carts/orders.
- [M1 adopted contract](M1_API_CONTRACT.md), [workflow](../CONTRIBUTING.md),
  [testing](TESTING.md), and the live M2 issues. No open PRs existed at inspection.
  Live Project field values were unavailable; no board fields were changed.

### Requirements verified against available sources

- M2 §3 **Customer Accounts** requires registration, sign-in, retrieval and
  updates of customer information, updates to the delivery address, and
  deactivation. The proposed profile schema and PATCH field list below are
  engineering choices. §3 leaves the exact fields and address shape unspecified.
- M2 §3 **Authentication and Authorization** requires the backend to identify
  callers, enforce role restrictions and return appropriate responses for
  unauthenticated and unauthorized requests. It delegates the sign-in mechanism
  to the full project brief. Bearer transport is a proposed choice.
- M2 §3 **Restaurant and Menu** retains restaurant and menu management and adds
  availability changes or menu-item deactivation where required. The
  [repository's summary of backend authority](../CONTRIBUTING.md#backend-authority-and-reliability)
  names customers, restaurant users and system administrators and calls for
  backend ownership checks. The summary leaves each role's exact permissions and
  how restaurant ownership is assigned to the project requirements.
- M2 §4 **Customer → Cart** bars deactivated customers from creating or editing
  carts. **Customer → Checkout** requires a valid current customer state.
  The active-customer checks below enforce those constraints.

The repository contains the brief's summary. Exact required profile/address
fields, sign-in mechanism, role permissions and restaurant ownership assignment
were reconciled against the project brief in
[#78](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/78); see the [adopted authentication and authorization design](AUTH_DESIGN.md) and merged [PR #106](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/106). No reactivation capability was added.
The original paths, status literals, transport, quantity semantics, money policy and retry rules were design choices; compare the implemented routes, live schema and tests before treating every detail as verified.

## Ownership and parallel work

| Owner | Implementation responsibility | Independent starting point |
| --- | --- | --- |
| Sreeram / `SreeramNara` | Customer identity/authentication (#78–#84); customer and cart repositories/services (#85–#90) | Customer/cart examples; fake catalog and order-receipt lookup |
| Thomas / `Tc2006415` | Order repository, checkout/retrieval (#91–#93), restaurant/menu availability (#94) | Fake customer/cart access; existing restaurant service |
| Gwantana / `gwan-kib` | Coordinate this contract, frontend/integration and evidence | JSON examples and test support; no duplicate customer/cart/order repository |

Each feature owner implements their own schemas, business rules and isolated
tests. The [test-only models and ports](../tests/contracts/m2.py) are a handoff
aid; production code must not import `tests/`. They are not a new application
framework or an alternative persistence implementation.

The proposed service boundaries return validated snapshots or `None` for absence;
storage failures remain exceptions, not absence. `CustomerAccess.get_customer(id)`
reloads identity/status. `CatalogAccess.get_restaurant(id)` and
`get_item(restaurant_id, item_id)` distinguish parent/item absence;
`get_menu(restaurant_id)` returns every item of one restaurant from a single read, and
carts and checkout price all lines from that one snapshot.
`CartAccess.get_cart(customer_id)` returns the stored ID/revision/items;
`reset_after_order(customer_id, cart_id, expected_revision)` returns true on a
matching reset, false when it no longer matches, and raises on storage failure.
`OrderAccess` supplies `find_for_cart(cart_id, revision)`, `save_order(order)`,
`get_order(id)` and `list_for_customer(customer_id)`. `save_order` returns only
after saving the validated snapshot; the service returns that same saved value.
These interfaces do not authorize callers: services enforce the matrix and
perform coordinated calls under the workflow lock. Routes map errors to HTTP.

## Customer identity and allowed changes

Proposed public customer fields: `id`, `name`, `email`, `delivery_address`,
`status`. Text is a nonempty string. New user text is trimmed; the address is
initially one string, not an invented postal-address schema. `id` is server-owned
and stable; `status` is `active` or `inactive`, initially `active`. Registration
also accepts `password`; it is never returned. Profile PATCH allows only `name`
and `delivery_address`: at least one supplied, no nulls or unknown fields.
`email`, `id`, `role`, `status`, and password are not profile-edit fields.

Proposed email identity: trim and casefold for unique login lookup, preserve the
trimmed original for display, require one nonempty local and domain part around
`@`, and reject whitespace/control characters. Passwords are case-sensitive and
never trimmed. Credential rules, the hashing library, the token mechanism, expiry and fixtures
are proposed in [AUTH_DESIGN.md](AUTH_DESIGN.md#mechanism) (#78).
No plaintext passwords or tokens may enter public examples, logs or orders;
the example strings in [m2.json](examples/m2.json) are explicit dummy values.

Proposed HTTP identity boundary: `Authorization: Bearer <token>`. Authentication
resolves a server-trusted principal with `user_id` and server-owned role, then
customer operations reload current customer status. Never accept customer identity,
ownership, role, price, total or status from an editable request body. A token
does not freeze account status. Transport agreement does not select JWT, a
signing algorithm, or an authentication library.

### Proposed access matrix

| Operation | Anonymous | Active customer, own resource | Inactive customer, own resource | Other customer / noncustomer role |
| --- | --- | --- | --- | --- |
| M1 discovery/details/menu | Allow existing reads | Allow | Allow | Allow existing reads |
| Register/login | Public entry; credentials still validated | Login allowed | Login allowed for read-only access, proposed | No customer-role creation through body fields |
| Read own profile, existing cart, order history/detail | 401 | Allow | Allow, proposed | Deny; never expose another customer's record |
| Update own profile | 401 | Name/address only | 403, proposed | 403 |
| Deactivate own account | 401 | Set inactive; retain related records | 200, already inactive | 403 |
| Create cart, add/update/remove/clear, checkout | 401 | Allow subject to rules | 403 | 403 |
| Restaurant/menu management, including availability | 401 | 403 | 403 | Proposed: owning restaurant user; administrator creates restaurants only ([#78](AUTH_DESIGN.md#access-matrix)) |

This table covers customer operations. The complete matrix, including restaurant
users and administrators and the protection of the M1 management routes, is in
[AUTH_DESIGN.md](AUTH_DESIGN.md#access-matrix) (#78). Restaurant mutation routes
keep their paths and payloads and require a staff token. Do not
treat the existing unauthenticated M1 management routes as proof that
unauthenticated writes are acceptable for final M2 integration.
No public role-assignment, customer listing, deletion, password-reset, or
reactivation endpoint is proposed. Foreign order IDs return the same 404 as
missing IDs; role denials use 403.

## Cart, pricing, and availability

- One persisted active cart per customer. It is lazily created by an explicit
  create/retrieve operation; GET alone never writes. The cart keeps its ID when
  cleared or checked out. A nonnegative `revision` starts at 0 and increases by
  one for each actual content change, including a successful checkout reset.
  No-op quantity updates and clearing an already empty cart keep the revision.
- An empty cart has `restaurant_id: null`, `items: []`, and `"0.00"` totals.
  Adding the first item binds its restaurant. Clearing/removing the last item
  releases that binding. Adding a different restaurant to a nonempty cart is
  409; do not silently replace the cart.
- Identify each item by `(restaurant_id, item_id)`, preserving M1's scoped IDs.
  One line per scoped item. Add takes a **positive strict JSON integer** quantity
  and increments an existing line; quantity PATCH sets the absolute quantity.
  Reject zero, negative, fractional, boolean and string quantities with 422.
  Zero never means delete. Removal of a missing line is 404; clear is idempotent.
- Persist only item IDs and quantities in carts. Resolve names, prices and
  availability from current restaurant/menu data. Proposed menu `available: bool`
  defaults to `true` for valid legacy items and new requests omitting it. Explicit
  null/nonboolean values are invalid; unavailable items remain stored and visible.
  M2 used this single flag. M3 also checks whether the item is active.
- Add and quantity PATCH require the selected item to exist under the bound
  restaurant and be available. PATCH returns 409 `Menu item is unavailable`
  for an unavailable target, including a decrease or the same quantity. For an
  available line, repeating its quantity returns the current priced view without
  saving or advancing the revision. Remove/clear are the recovery operations.
  Viewing an existing unavailable item is allowed: show `available: false` and
  its current price. It still contributes to displayed totals; checkout rejects it.
  M3 menu removal retains the underlying item for these lookups. Missing stored references are storage
  inconsistency (500), never silently skipped or priced at zero.
- Unit prices retain M1's decimal-string input/normalization and inclusive
  `999.00` cap. Views/snapshots use exactly two decimal places. Calculate with
  integer cents or exact `Decimal` arithmetic, never binary floats. Line total =
  unit price × quantity; subtotal = sum of lines; **total = subtotal**. No tax,
  fee, currency conversion, discount or payment amount is introduced. Totals
  can exceed `999.00`; that limit applies to unit prices only.
- Recalculate on each view and checkout. A viewed quote is not a price promise;
  checkout uses current prices without trusting client totals. A price change
  alone does not increment cart revision. The frontend must state that current
  prices apply and show the returned order. Price acceptance/versioning is not
  added silently to this proposal.

## Minimum HTTP handoff

These are the proposed externally consumed operations; internal helpers and
additional endpoints are not prescribed. Success bodies are JSON. All mutation
bodies forbid unknown fields. IDs are opaque nonempty strings, not UUID-only.

| Method/path | Request | Success |
| --- | --- | --- |
| `POST /customers` | Proposed registration fields above | 201, public customer |
| `POST /auth/login` | `email`, `password` | 200, `access_token`, `token_type: "bearer"`, `role`; one endpoint for customers, restaurant users and administrators ([#78](AUTH_DESIGN.md#mechanism)) |
| `GET /customers/me` | Bearer identity | 200, public customer |
| `PATCH /customers/me` | Changed `name` and/or `delivery_address` | 200, persisted customer |
| `POST /customers/me/deactivate` | No body | 200, inactive customer |
| `PUT /customers/me/cart` | No body | 201 new / 200 existing, cart view |
| `GET /customers/me/cart` | No body | 200, cart view; 404 if never created |
| `POST /customers/me/cart/items` | `restaurant_id`, `item_id`, `quantity` | 200, updated cart view; cart must already exist |
| `PATCH /customers/me/cart/items/{item_id}` | `quantity` | 200, updated cart view; parent comes from cart |
| `DELETE /customers/me/cart/items/{item_id}` | No body | 200, updated cart view |
| `DELETE /customers/me/cart/items` | No body | 200, empty cart view |
| `POST /customers/me/checkout` | `cart_id`, `cart_revision` | 201 new / 200 replay, checkout response |
| `GET /customers/me/orders` | No body | 200, own orders in persisted insertion order; `[]` if none |
| `GET /customers/me/orders/{order_id}` | No body | 200, own saved order |

Preserve all eight M1 restaurant/menu operations, response projections, paths,
decimal-string prices, filtering, partial-update and 404/422/500 semantics.
The #94 catalog implementation adds `available` to menu item create/read/update models;
old valid create/PATCH requests remain valid and omitted PATCH fields retain their
value. Legacy items read as available, with no read-time rewrite. Successful whole-file saves include the default on legacy items. A supplied
`available` must be a JSON boolean. Restaurant creation requires an administrator bearer token. Restaurant edits and both menu item write operations require a bearer token from the assigned restaurant user.
For a parseable body, identity and role checks precede body validation. The service
checks the parent exists and verifies current staff ownership under the workflow
lock before editing its menu. An unknown parent returns 404 and an existing
unmanaged parent returns 403. Public menu reads include unavailable items.
Cart addition and checkout both read current availability under the same
single-process workflow lock. A rejected purchase preserves the cart and orders.

### Implemented item removal (#88)

`DELETE /customers/me/cart/items/{item_id}` uses the existing bearer identity and
active-customer pre-check, then `CartService.remove_item` rechecks current customer
status under the shared workflow lock. Ownership is selected by the server-resolved
customer ID; request bodies or query parameters cannot select another cart. The
opaque item ID selects a line in that cart, not an arbitrary menu entry.

Success is 200 `CartView`. Other quantities and cart/customer IDs remain unchanged;
revision increases once and totals use the current menu. Removing the last line
sets null restaurant, empty items and `"0.00"` totals. A valid unavailable line can
be removed. Missing stored menu references remain a generic 500 rather than being
silently repaired. One menu snapshot validates references and prices the response
before the repository performs its atomic save.

Missing cart or line returns 404 `Cart not found` or `Cart item not found`, including
repeated removal. After finding the line, an order receipt for the current revision
returns 409 `Cart checkout recovery required`; checkout replay must finish recovery
before another removal. Identity/role/inactive denials retain the shared 401/403
semantics. Failed reads or saves return generic data errors and preserve stored state.

[Removal tests](../tests/test_cart_remove.py) cover the real API/stores, reload,
cross-customer isolation, failure and checkout recovery. Availability tests use
#94's manager-authorized API and real persisted menu data. #88 extends
the existing shared cart service/repository; Thomas's live issue assignment takes
precedence over the earlier workstream ownership table for this capability.

### Implemented cart clear (#89)

`DELETE /customers/me/cart/items` requires an active customer bearer identity and
no body. The route passes only the authenticated customer ID to
`CartService.clear_cart`; client-supplied owner/cart IDs cannot select another cart.
Within the shared workflow lock, the service reloads customer status and the owned
cart, checks the real order receipt, and validates current stored references.
Unavailable items may be cleared; missing restaurant/item references remain 500
data errors. A never-created cart returns 404 without creating one.

A nonempty clear saves one complete empty record: unchanged cart/customer IDs,
revision incremented once, null restaurant, no lines. The 200 `CartView` has
`subtotal: "0.00"`, `total: "0.00"`, and `checkout_order_id: null`. Clearing an already
empty cart returns the same view/revision without saving. The service builds the
response before saving through the existing atomic cart repository; a failed save
returns a generic 500 and preserves the original lines. No stored schema changes.
If mismatched backups leave an order receipt for the proposed next revision,
clear returns a generic 500 without writing instead of reusing that purchased revision.

Missing/invalid/expired identity is 401, wrong role or inactive customer is 403,
and a saved order for the current revision is 409 `Cart checkout recovery required`.
Ordinary clear never invokes checkout's conditional `reset_after_order` and never
edits orders. Real checkout-service replay recovers that revision before normal
mutations resume. HTTP clients can replay the purchased revision through checkout.
The generated OpenAPI and [clear tests](../tests/test_clear_cart.py) cover the
route, errors, no-op semantics, persistence and recovery integration.

### Concrete examples

The machine-readable [example bundle](examples/m2.json) contains registration,
login, profile update, add/quantity/availability requests, a customer, a minimal
stored cart, a priced cart, an empty cart, a checkout request/response and errors.
Descriptive IDs are valid seed IDs; new entity IDs are collision-checked UUID4s.

Example checkout request: `{"cart_id":"cart-001","cart_revision":2}`.
The saved order has two Vegetable bowls at `"12.50"` and one Noodle bowl at
`"14.00"`: line totals `"25.00"` and `"14.00"`, subtotal/total `"39.00"`.
The response is `{"order": <saved order>, "cart_reset_pending": false}`.
If the reset reports an error after the save, the customer still receives the
persisted order. For example, if a fresh read finds cart `cart-001` still at
revision 2, return `cart_reset_pending: true` so the client can retry that
revision. If the read confirms the purchased revision is gone, return
`cart_reset_pending: false`. If the cart cannot be read, return `true`.

> **Later change (M3, #152).** Checkout, order history and order details now return the
> [M3 contract](milestone3/M3_WORKFLOW_CONTRACT.md#api-handoff)'s `OrderView`: the saved
> snapshot below plus nullable `delivery_status` and `driver_name`. The stored delivery
> record and driver IDs are never included. The M2 text below is kept as history.

## Order history implementation (#92)

[`OrderHistoryService.list_orders(principal)`](../app/services/order_history.py)
uses the existing order repository from #91. It acquires the shared workflow
lock, resolves the authorized customer through `require_history_customer`, then
calls `list_for_customer(customer.id)`. The helper rechecks the customer role
and reloads the customer from `CustomerRepository`, allowing inactive customers.
This adapts the actual merged auth interfaces; the earlier proposed
`app/services/access.py` helper is not present. Token/session resolution stays
in the shared auth foundation, and no authentication implementation is duplicated.

Results are saved `Order` snapshots in persisted insertion order, with `[]` for
a customer with no orders. Reads do not recalculate historical values, consult
the current cart/catalog, or write files. Access/customer-store failures propagate
from the helper; missing, unreadable or corrupt order storage raises
`OrderDataError("Order data is unavailable")` rather than returning an empty list.

[`GET /customers/me/orders`](../app/api/routes/order_history.py) uses the shared
`CurrentCustomer` dependency and returns `200` with an array of `Order` snapshots.
No request body or customer-ID parameter selects the owner. Missing, invalid,
expired or removed-customer identities return `401 Authentication required`
with `WWW-Authenticate: Bearer`; noncustomer roles return
`403 Operation not permitted`. Auth-store corruption returns
`500 Authentication data is unavailable`. A failed customer reload inside the
service returns `500 Customer data is unavailable`; failed order reads return
`500 Order data is unavailable`. No storage diagnostics are exposed. Generated
OpenAPI documents the response array, bearer security and these error statuses.

[Service tests](../tests/test_order_history_service.py) retain independent
A1/B1/A2 persisted fixtures. [API tests](../tests/test_order_history_api.py)
exercise real bearer resolution and stores, inactive reads and direct denials,
and registration/login → cart API → real checkout service → history HTTP. The
purchase integration uses no auth/customer/cart/catalog/repository doubles and
reopens history with a fresh application and repositories. Checkout itself is
called at its service boundary in the #92 suite.

## Implemented order details (#93)

`GET /customers/me/orders/{order_id}` returns the existing `Order` snapshot with
200. The opaque ID may be a seed ID such as `order-001`; it is not UUID-only. The
route accepts no request body and documents bearer security and 200/401/403/404/500
in generated OpenAPI. No new fields or persistence format are introduced.

The route uses `CurrentCustomer` from `app/api/auth.py`. `OrderDetailsService`
independently rejects noncustomer principals, then reloads the current customer
and reads the order under `workflow_lock`. Active and inactive owners are allowed.
The proposed `app/services/access.py` helper is not present in this implementation;
the checkout-only `active_customer_for` cannot be used for read-only order access.

Missing/invalid/expired identity or a vanished account returns 401
`Authentication required` with `WWW-Authenticate: Bearer`. Staff get 403
`Operation not permitted`. Missing and foreign orders both return 404
`Order not found`. Authentication storage failures return 500
`Authentication data is unavailable`; a customer-store failure during the service's
recheck returns 500 `Customer data is unavailable`; an invalid/unreadable order
store returns 500 `Order data is unavailable`, even for an unknown order ID.
Denied identity/role checks precede private order reads, and GET writes nothing.

Details use only the saved transaction: current catalog/cart contents are not
looked up or used to reconstruct names, amounts, address or relationships.
`tests/test_order_details.py` covers independent fixture orders and real
registration/login/cart plus checkout-service-created orders. The [checkout HTTP
tests](../tests/test_checkout_api.py) also retrieve the purchased snapshot through detail and history.

## Checkout ordering, failures, and retry contract

The [checkout route](../app/api/routes/checkout.py) accepts a bearer token and
a strict `CheckoutRequest` at `POST /customers/me/checkout`. The response includes
the saved `order` and `cart_reset_pending` for both a new purchase (201) and a replay (200).
The route uses the shared active-customer precheck and binds
`CustomerService.active_customer_for` to the [checkout service](../app/services/checkout.py).
The service reloads the customer inside `app.core.workflow.workflow_lock` and uses
the real cart repository, catalog and [order repository](../app/repositories/order.py).
Cart access must return validated records, distinguish absence from storage failure,
and signal storage failures with `app.core.storage.StorageFailure`. The active
customer resolver uses the same signal for storage errors and propagates its
own authorization errors. A reset storage failure after saving the order triggers
a fresh cart read to determine whether the purchased revision is still pending.
Cart, menu and customer writers must adopt the same outer lock before integration.

Checkout returns 404 `Cart not found` for a foreign receipt or an unknown cart.

The durable attempt identity is **`(source_cart_id, source_cart_revision)`**,
unique across orders. No client-supplied order ID or arbitrary retry token.
Each order also has its own stable ID and customer/restaurant/item relationships;
snapshot and storage details are in [the proposed data model](DATA_MODEL.md).

1. Authenticate the caller, acquire the shared single-process workflow mutation
   lock, then reload the customer and validate their current active status, role
   and ownership. Hold the lock through receipt lookup, checkout validation,
   order persistence and any conditional cart reset. Account deactivation uses
   the same lock, so checkout sees a deactivation that completed before it
   acquired the lock.
2. Look up an already saved order for the requested cart/revision. Verify its
   customer ownership. If present, return that order unchanged: do not recalculate
   historical prices/address or save another order. Try only the conditional
   reset described below; a later cart revision must remain untouched.
3. For a new attempt, load/validate the current owned cart and all required stores;
   require matching ID/revision, a nonempty single-restaurant cart, valid parent/
   item references, quantities and current availability. Use the current address
   from the customer record reloaded under the lock and read current menu prices.
   Build and validate the complete order snapshot before the first write.
   Rejected checkout leaves the cart unchanged.
4. Persist the order atomically, enforcing unique order ID and unique attempt.
   An order-save failure returns generic 500 and preserves the cart. If a write
   reports an uncertain result, do not reset the cart; retry checks the durable
   attempt record to discover whether the order was actually saved.
5. Only after order persistence succeeds, reset the cart **conditionally** using
   `(customer_id, cart_id, expected_revision)`. Set empty items and null restaurant,
   increment revision once. Return the persisted order with 201. If the reset
   reports an error, read the cart again. Set `cart_reset_pending` to true if
   the purchased revision remains or the read fails. Set it to false if the
   read confirms the purchased revision is gone. In all cases, keep the order.
6. Retry with the identical cart ID/revision returns 200 and the same order ID.
   This still works after restart, after cart reset, or after later menu/address
   changes. A repeated conditional reset that no longer matches is a no-op.
   `cart_reset_pending` is true only if the purchased revision remains uncleared
   or its current state cannot be read; a later revision is never cleared.

While a saved order's purchased revision remains in the cart, normal add/PATCH/
remove/clear requests return 409 `Cart checkout recovery required` without writes.
The frontend keeps the original checkout request for retry, displays the saved
order, and can also recover `checkout_order_id` from the cart view. A fresh page
can retry using that view's cart ID/revision. Do not create a second order or
let a cart edit relabel already purchased items as a new attempt.

This requires a read-only order-receipt lookup in Sreeram's cart mutation service,
injected behind the same `find_for_cart` boundary Thomas owns. Develop against
the fake until integration; final wiring must use real order persistence, not a
default "no receipts" stub. Lock order-receipt checks, cart edits, checkout and
customer/menu changes that affect checkout under one application workflow lock.
Always acquire workflow lock before repository locks; never the reverse or
reentrantly. Snapshot reads also use this boundary when multiple stores are read.
Repository implementations stay with their owners. This is a proposed small
single-process consistency boundary, not an assertion of cross-file atomicity,
multiple-worker safety, or full M3 crash-recovery infrastructure.

## Shared errors and precedence

Keep `{"detail":"..."}` for domain/storage errors and the existing FastAPI
`detail` **array** for request-validation 422s. Never expose credentials, file
paths, exception strings, private records or rejected passwords in diagnostics.
#78 must ensure credential validation errors redact secret input; do not reuse
the current general-purpose handler on passwords without that check.

| Condition | Status / exact proposed detail |
| --- | --- |
| Missing/invalid/expired identity, including unknown customer identity | 401 / `Authentication required`; `WWW-Authenticate: Bearer` |
| Login with unknown email or wrong password | 401 / `Invalid email or password`; `WWW-Authenticate: Bearer` |
| Wrong role | 403 / `Operation not permitted` |
| Inactive customer attempts a restricted mutation | 403 / `Customer is inactive` |
| Existing normalized email at registration | 409 / `Email is already registered` |
| Missing active cart / missing cart line | 404 / `Cart not found` / `Cart item not found` |
| Missing or foreign order | 404 / `Order not found` |
| Restaurant/item lookup absent for an add | 404 / M1 `Restaurant not found` / `Menu item not found` |
| Empty checkout / mixed restaurant / unavailable item | 409 / `Cart is empty` / `Cart belongs to another restaurant` / `Menu item is unavailable` |
| New checkout uses stale revision / mutation on purchased pending revision | 409 / `Cart revision changed` / `Cart checkout recovery required` |
| Invalid request, unknown fields, nonpositive quantity | 422 / validation `detail` array |
| Malformed/unreadable store, invalid stored references, save failure | 500 / operation-specific generic data error |

Generic storage details: `Customer data is unavailable`, `Cart data is unavailable`,
`Checkout data is unavailable`, `Order data is unavailable`; existing M1 routes
retain `Restaurant data is unavailable`. Do not map corruption to empty data.

Precedence for protected M2 operations: identity → role/current customer state →
structural request validation → required storage validation → resource ownership/
existence → business-state checks → writes. Native FastAPI dependency/body
validation ordering must be implemented and tested explicitly in #78/#84; a
handler-local check alone does not establish this order. Unknown/foreign order
responses must be indistinguishable, including with malformed unrelated input.
Unauthenticated requests must not load private resource stores. M1 request
validation-before-storage behavior stays as adopted. For cart additions, check
cart/receipt and mixed restaurant before selected restaurant/item existence;
inside that selected restaurant check parent before item, then availability.
For new checkout, check matching cart revision before empty cart, then parent,
items in persisted line order, availability, and calculations. A receipt replay
precedes current-cart/menu checks; authentication and customer-state checks still
apply. Failures after a persisted order use the success/recovery policy above.
An owned current cart whose ID differs from the supplied `cart_id` returns 404
`Cart not found`; only a matching cart with the wrong revision returns 409.

## Verification and adoption gate

[Contract checks](../tests/contracts/test_m2_contract.py) parse the example
customer/cart/order models, verify exact arithmetic and relationships, reject
invalid quantities/money/duplicate lines, and exercise isolated fake read/save/
conditional-reset behavior including a saved order plus failed reset. They do
**not** prove real authorization, checkout orchestration, locking, HTTP semantics,
atomic persistence, restart behavior or frontend integration. Feature owners
must add those tests; #95/#101 integrate real implementations and every store.

### Contract adoption

This checklist records the shared decisions developers need for implementation.

- [x] Record the customer and authorization requirements verified in M2 §§3–4.
- [x] Address the checkout lock sequence and separate the adoption and issue
  completion gates raised in [Thomas's review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/105#pullrequestreview-5791463356).
- [ ] Reconcile the remaining customer fields, sign-in mechanism, role permissions
  and restaurant ownership rules in #78 and cite the relevant project sections.
  Proposed in [AUTH_DESIGN.md](AUTH_DESIGN.md); check this item once its review is recorded.
- [ ] Record the scope and evidence of developer agreement on the customer/cart
  and order/availability interfaces. Carry agreed changes into the contract,
  examples and test doubles.

### Issue #77 completion

- [ ] Wire the feature implementations to the agreed interfaces and real stores.
- [ ] Verify the real workflow in #95/#101, including restart, order-save and
  cart-reset failures, and checkout racing with customer deactivation. When
  deactivation acquires the lock and finishes first, checkout must reject the
  now-inactive customer without writing an order or resetting the cart.
- [ ] Link the integrated tests, passing CI, peer review and final merge from
  [M2 evidence](milestones/M2.md) before closing #77.


## Implemented OpenAPI reconciliation (#103)

This section audits the **implemented** API rather than retroactively treating the
earlier proposed #77 interface as team-adopted. The source snapshot is
[main at aa8087a](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/aa8087acacb615e49556ff37ac7448b3a53e9611)
on 2026-11-20 (America/Vancouver). The source of truth for documented runtime
behavior is [app/main.py](../app/main.py), the [route modules](../app/api/routes),
their [Pydantic models](../app/schemas), and the
[shared bearer dependency](../app/api/auth.py). The original M2 assignment
text, not its currently inaccessible live Canvas page, remains the course source.

The [live-schema regression audit](../tests/test_m2_openapi_contract.py)
requests both /docs and /openapi.json from the actual FastAPI TestClient and
checks operation descriptions, required parameters, JSON request/response
schemas, status declarations, authorization and M1 retention. It also
exercises representative 401/403/404/409/422/500 results with disposable
stores; the existing feature tests below cover the other cases and persistence
failure consequences. The table is a review of route declarations, **not a
claim that CI, peer review, or browser execution passed**.

### Operation, security and response matrix

In the following table, **public** means no bearer security requirement and
**bearer** means the OpenAPI HTTPBearer scheme. Every response body on success
is JSON. Documented 422 means FastAPI's validation-error response, with a list
of field errors in detail; other documented 4xx/500 errors have a string
detail. Request schemas reject extra fields where the write contract requires
it. Opaque path IDs are strings, not UUID-only.

| Method / path | Security | Request / parameters | Successful response | Documented errors |
| --- | --- | --- | --- | --- |
| GET /health | public | none | 200 liveness JSON | none |
| GET /restaurants | public | optional cuisine filter | 200 Restaurant[] | 422, 500 |
| POST /restaurants | bearer (administrator) | RestaurantCreate | 201 Restaurant | 401, 403, 422, 500 |
| GET /restaurants/{restaurant_id} | public | opaque restaurant ID | 200 Restaurant | 404, 500 |
| PATCH /restaurants/{restaurant_id} | bearer (assigned manager) | ID, RestaurantUpdate | 200 Restaurant | 401, 403, 404, 422, 500 |
| GET /restaurants/{restaurant_id}/menu | public | opaque restaurant ID | 200 Menu | 404, 500 |
| POST /restaurants/{restaurant_id}/menu/items | bearer (assigned manager) | ID, MenuItemCreate | 201 MenuItem | 401, 403, 404, 422, 500 |
| PATCH /restaurants/{restaurant_id}/menu/items/{item_id} | bearer (assigned manager) | IDs, MenuItemUpdate | 200 MenuItem | 401, 403, 404, 422, 500 |
| POST /customers | public | CustomerRegistration | 201 Customer | 409, 422, 500 |
| POST /auth/login | public | LoginRequest | 200 LoginResponse | 401, 422, 500 |
| GET /customers/me | bearer (customer) | none | 200 Customer | 401, 403, 500 |
| PATCH /customers/me | bearer (active customer) | CustomerProfileUpdate | 200 Customer | 401, 403, 422, 500 |
| POST /customers/me/deactivate | bearer (customer) | none | 200 Customer | 401, 403, 500 |
| PUT /customers/me/cart | bearer (active customer) | none | 201 new / 200 existing CartView | 401, 403, 404, 409, 500 |
| GET /customers/me/cart | bearer (customer) | none | 200 CartView | 401, 403, 404, 409, 500 |
| POST /customers/me/cart/items | bearer (active customer) | AddCartItemRequest | 200 CartView | 401, 403, 404, 409, 422, 500 |
| PATCH /customers/me/cart/items/{item_id} | bearer (active customer) | ID, UpdateCartQuantityRequest | 200 CartView | 401, 403, 404, 409, 422, 500 |
| DELETE /customers/me/cart/items/{item_id} | bearer (active customer) | opaque item ID | 200 CartView | 401, 403, 404, 409, 500 |
| DELETE /customers/me/cart/items | bearer (active customer) | none | 200 CartView | 401, 403, 404, 409, 500 |
| POST /customers/me/checkout | bearer (active customer) | CheckoutRequest | 201 new / 200 receipt replay CheckoutResponse | 401, 403, 404, 409, 422, 500 |
| GET /customers/me/orders | bearer (customer) | none | 200 Order[] | 401, 403, 500 |
| GET /customers/me/orders/{order_id} | bearer (customer) | opaque order ID | 200 Order | 401, 403, 404, 500 |

### Validation, missing resources and failure evidence

- **Validation / 422:** Filter whitespace, invalid/empty write bodies,
  strict quantities and invalid checkout revisions return structured 422;
  authorized request validation is distinct from the 401/403 identity-first
  precedence. Tests:
  [restaurant validation](../tests/test_validation_errors.py),
  [account validation](../tests/test_customer_accounts_api.py),
  [cart validation](../tests/test_cart_api.py),
  [checkout](../tests/test_checkout_api.py), and the
  [live-schema audit](../tests/test_m2_openapi_contract.py). **Do not
  blanket-remove 422:** write operations and the cuisine query must retain it.
- **Missing / scope / 404:** Restaurant/menu reads, missing owned carts and
  items, and missing or foreign orders are documented. Foreign order IDs
  deliberately have the same public 404 as unknown IDs.
  [Restaurant tests](../tests/test_restaurant_details.py),
  [cart tests](../tests/test_cart_remove.py),
  [history](../tests/test_order_history_api.py),
  [details](../tests/test_order_details.py).
- **Authorization / 401/403:** Bearer identity is declared on every
  protected operation. Missing/invalid/expired identity is 401; wrong
  role, inactive writes and unmanaged restaurant mutations are 403.
  OpenAPI indicates authentication, while *role/ownership and inactive
  state* are enforced by dependencies/services rather than an OpenAPI
  scope declaration. See [auth](../tests/test_customer_resource_protection.py),
  [management](../tests/test_restaurant_management_auth.py) and
  [accounts](../tests/test_customer_accounts_api.py).
- **State / business rules / 409:** Duplicate registration, mixed
  restaurants, unavailable items, pending checkout recovery, stale
  revisions and empty checkout are separate 409 cases.
  See [cart](../tests/test_cart_api.py),
  [availability](../tests/test_menu_availability.py),
  [checkout](../tests/test_checkout_api.py).
- **Storage / 500:** Broken/corrupt isolated stores and failed writes
  return generic errors rather than reporting missing resources or success.
  See [cart](../tests/test_cart_repository.py),
  [checkout](../tests/test_checkout_api.py),
  [order repository](../tests/test_order_repository.py),
  [history](../tests/test_order_history_api.py) and
  [details](../tests/test_order_details.py).

### Schema and example reconciliation

The public Customer schema contains id, name, email, delivery_address and
status, not password or its hash. Registration accepts a password, and login
returns an opaque bearer token; neither token nor password is copied into
public customer/cart/order models. The [example bundle](examples/m2.json)
uses explicitly dummy values, not live credentials, and its previously stale
claim that no M2 routes were implemented has been corrected.

Menu prices, cart unit/line/totals and order amounts use decimal **strings**.
Menu write prices normalize to two decimals with an inclusive 999.00
unit-price cap; totals may be larger. Cart views reprice against the
catalog and carry current availability. Purchased orders retain restaurant
name, delivery address, line prices, quantities, source cart ID/revision and
status "placed" as a snapshot; order reads never substitute current catalog
values. The existing [Pydantic order model](../app/schemas/order.py) and
[pricing helper](../app/core/pricing.py) enforce the snapshot/money shapes.

### Documentation fix, remaining gates

The generated schema formerly listed an automatic 422 on
DELETE /customers/me/cart/items/{item_id}, even though this endpoint has
only a nonempty opaque string path segment and no validating body/query.
[The explicit OpenAPI allowlist](../app/api/openapi.py) now handles this
operation alongside the existing three opaque-ID GETs. It does **not**
remove 422 from a validating quantity PATCH or any other input boundary.
This is a documentation-only correction; no route, service, repository,
authorization, persistence or response behavior was changed.

The automated audit and [M2 milestone index](milestones/M2.md#openapi-evidence-for-issue-103)
track verification. Source-derived error behavior is already covered by the
named implementation owners' existing tests; any later **behavioral**
mismatch belongs in that feature owner's PR, not in this documentation
audit. The original #77 adoption/review checklist above remains open
where its evidence is still missing. Required-browser CI, human peer review,
student explanation and merge are separate gates; do not infer them from a
document or a newly opened PR.


### M3 additive session check (#170)

`GET /auth/session` is a bearer-protected, read-only endpoint for session restoration. It returns 200 with `SessionView` (`role`, plus current `restaurant_ids` for managers only), 401 for missing/invalid/expired identity, or 500 for storage failure. It changes no M2 route or response and does not issue a new token. See [Authentication design](AUTH_DESIGN.md).
