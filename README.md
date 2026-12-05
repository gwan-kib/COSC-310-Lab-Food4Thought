# Food4Thought

**Team:** Agents Anonymous

Food4Thought is the COSC 310 team's JSON-backed food-delivery application. Restaurant discovery, menus and staff-authorized management extend the M1 vertical slice. The integrated M2 backend supports customer registration, authentication, profiles, account deactivation, carts, checkout with saved order receipts, and owner-scoped order history/details. The customer account, staff sign-in and cart/checkout browser pages are implemented; [PR #133](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/133) added the connected customer-to-order UI, including receipt recovery.

M3 adds restaurant order progression and cancellation, delivery creation and driver assignment, customer tracking, historical receipts, administrator reports, and a two-image Docker demo. See the [M3 evaluator guide](docs/milestone3/EVALUATOR_GUIDE.md) for the assessed workflow and evidence. Earlier milestones remain available in the [M2 handoff audit](docs/milestones/M2.md#m2-submission-readiness-audit-issue-104) and [M1 checkpoint](docs/milestones/M1.md).

## Docker demo (M3)

For assessment, start with the [M3 evaluator guide](docs/milestone3/EVALUATOR_GUIDE.md) and [Docker load/start instructions](docs/milestone3/DOCKER_SETUP.md#run-prebuilt-images-evaluator). The deployment uses isolated demo data and the shared sign-in page at `http://127.0.0.1:8080/app/`. The final archives and assessed tag are produced under [#166](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/166). Do not rebuild the submitted images for assessment.

## Requirements (local development)

- Python 3.12 (the version used by CI).
- Git.

Python dependencies are pinned in `requirements.txt`; browser-test dependencies are in `requirements-dev.txt`. The frontend pages are served by FastAPI without Node.js or a build step. No database, API keys, or external services are required.

## Setup

For a new machine or first clone, follow [First-Time Application Setup](docs/FIRST_TIME_SETUP.md). For later sessions, use [Quick Setup](docs/QUICK_SETUP.md).

From the repository root, create and activate a Python 3.12 virtual environment, then install dependencies:

```sh
python -m venv .venv
```

If `python` is not 3.12, use `py -3.12 -m venv .venv` on Windows or `python3.12 -m venv .venv` on macOS/Linux.

| Shell | Activate |
| --- | --- |
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |
| Windows Command Prompt | `.venv\Scripts\activate.bat` |
| macOS/Linux | `source .venv/bin/activate` |

```sh
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` in place of `python`. The full guide includes cloning, prerequisites, troubleshooting, and setup verification.

## Running the application

With the virtual environment active, run from the repository root:

```sh
python -m uvicorn app.main:app --reload
```

The server starts at `http://127.0.0.1:8000`; stop it with `Ctrl+C`.

| Page | URL |
| --- | --- |
| Default app entry: sign in, register, or resume an existing session | [Open Food4Thought](http://127.0.0.1:8000/) |
| Public: list, name search, cuisine filter, details, menu | [Browse restaurants](http://127.0.0.1:8000/app/index.html) |
| Customer: register, sign in, edit profile/address, deactivate | [Customer account](http://127.0.0.1:8000/app/account.html) |
| Customer: add menu items, edit/clear cart, checkout, view order confirmation | [My cart](http://127.0.0.1:8000/app/cart.html) |
| Customer: active and past orders, reopen any saved receipt (also from checkout's **View order**), and cancel a Pending or Confirmed order | [My orders](http://127.0.0.1:8000/app/orders.html) |
| Management: Staff sign-in | [Staff sign-in](http://127.0.0.1:8000/app/staff-sign-in.html) |
| Management: Create restaurant | [Create restaurant](http://127.0.0.1:8000/app/create-restaurant.html) |
| Administrator: revenue, most-ordered items and order counts (read-only; **Reports** in the staff header) | [Reports](http://127.0.0.1:8000/app/reports.html) |
| Management: Edit restaurant | Sign in as staff, select a restaurant in the [Browse restaurants](http://127.0.0.1:8000/app/index.html), and follow **Edit restaurant** |
| Interactive API documentation | [Swagger UI](http://127.0.0.1:8000/docs) |
| Generated API schema | [OpenAPI JSON](http://127.0.0.1:8000/openapi.json) |

The root URL opens the shared sign-in/account entry. Select a restaurant to view its details and menu; selection is retained in the URL. A menu-loading failure leaves successfully loaded details visible; selecting the restaurant again retries.

For the customer-to-order flow, sign in through **My account**, return to a restaurant menu, and choose **Add to cart** on an available item. Open **My cart** to review the delivery address and current prices, change a quantity, remove a line or clear the cart. **Refresh cart** shows the previous and current totals when the amount changes. If the address fails to load, refresh before placing a new order. If an item is unavailable, choose **Remove** beside it.

**Place order** submits the cart ID and revision. Checkout checks availability and prices again, then returns the saved receipt and order ID. Adding an item from another restaurant preserves the existing cart. If the checkout response is lost, the cart checks saved order history before offering a retry of that same revision. Use **Complete cart reset** to recover a saved order whose cart reset is pending. Use disposable copies of all six JSON stores for manual experiments.

Follow **Create restaurant**, enter name, cuisine, and description, then submit. Success offers **View restaurant**. Validation/server errors preserve entered values. If creation times out or its response is lost, check **Browse restaurants** before submitting again: the server may have saved the record, and retrying can create duplicates. The form does not retry automatically. To edit an existing restaurant, sign in as staff, select the restaurant under **Browse restaurants**, and follow **Edit restaurant**. The form loads the current name, cuisine, and description, sends only changed fields with `PATCH /restaurants/{restaurant_id}`, and links back to the updated details. Validation errors preserve input. If the response is lost, check the details page before retrying. The historical M1 form workflow now requires the staff authorization described below.

The default entry at `/` or `/app/` opens the shared sign-in form. An existing customer session resumes the account page; an existing staff session is checked against the API and resumes the current assigned workspace. Missing or expired sessions prompt sign-in. **Browse restaurants** explicitly opens `/app/index.html`; old `/app/#/restaurants/{id}` links still open the menu. **My account** routes ordinary sign-ins and local demo presets by role. An administrator opens **Create restaurant**. A manager opens their first assigned restaurant or sees guidance if none is assigned. **Staff sign in** is a separate entry for managers and administrators. On **Browse restaurants**, staff can read menus and use the header to return to their workspace. Managers can also open **Edit restaurant** on a restaurant assigned to them to add menu items or edit their names, descriptions, prices, and availability in **Menu items**. **Mark unavailable** keeps the item visible and can be reversed. **Remove** hides it from both menus. Customers can remove a retired item from an existing cart before checking out. **Switch account** opens the shared sign-in page. A successful account switch replaces the previous login in the tab, and **Sign out** clears the local session. If an older tab contains both a staff and customer login, both are cleared and a fresh sign-in is required. A rejected customer login on the staff form leaves the current session intact; **Customer sign in** opens a form for explicitly choosing a different account. The backend verifies authorization and current assignments on every management write. Staff sign-out clears browser storage while the bearer session expires on the server after 24 hours.

For fulfillment, sign in as a manager and choose **Manage orders** in the assigned restaurant editor. Confirm, prepare and mark orders ready; create a delivery, select a driver, mark picked up and mark delivered. Cancel only Pending or Confirmed orders. The queue refreshes from the server after each action; if a request cannot be confirmed, check the refreshed state before retrying. Completed and cancelled orders remain visible without action buttons.

## API endpoints

| Method and path | Purpose |
| --- | --- |
| `GET /health` | Liveness check; HTTP 200 with `{"status":"ok"}` |
| `GET /restaurants` | List restaurants; optional `?name=bowl` (part of the name) and `?cuisine=japanese` (whole cuisine), both case-insensitive and combinable |
| `GET /restaurants/{restaurant_id}` | Retrieve restaurant details |
| `GET /restaurants/{restaurant_id}/menu` | Retrieve a restaurant's menu and items |
| `POST /restaurants` | Create a restaurant |
| `PATCH /restaurants/{restaurant_id}` | Update supplied restaurant fields |
| `POST /restaurants/{restaurant_id}/menu/items` | Add a menu item |
| `PATCH /restaurants/{restaurant_id}/menu/items/{item_id}` | Update supplied menu-item fields |
| `DELETE /restaurants/{restaurant_id}/menu/items/{item_id}` | Remove an item from sale at the assigned restaurant |
| `POST /customers` | Register a customer (name, email, delivery address, password) |
| `POST /auth/login` | Sign in; returns a bearer token valid for 24 hours |
| `GET /auth/session` | Check a bearer session and read its current role and manager assignments |
| `GET /customers/me` | Read the signed-in customer's profile (`Authorization: Bearer <token>`) |
| `PATCH /customers/me` | Update the signed-in customer's name and/or delivery address |
| `POST /customers/me/deactivate` | Deactivate the signed-in account (it can still sign in and read, but not change the cart) |
| `PUT /customers/me/cart` | Create the cart (201) or return the existing one (200) |
| `GET /customers/me/cart` | Cart items with backend-calculated subtotal and total |
| `POST /customers/me/cart/items` | Add `restaurant_id`, `item_id`, `quantity`; one restaurant per cart |
| `DELETE /customers/me/cart/items` | Clear all lines and release the restaurant; preserve the cart ID, return zero totals; repeat is a no-op |
| `DELETE /customers/me/cart/items/{item_id}` | Remove an owned line; return current totals and release restaurant binding when empty |
| `POST /customers/me/checkout` | Purchase a cart revision (201) or retrieve its saved order on retry (200) |
| `GET /customers/me/orders` | Own saved orders in insertion order; `[]` if none; inactive customers retain read access |
| `GET /customers/me/orders/{order_id}` | Read an owned saved order, including original items, prices and address; inactive owners retain access |
| `PATCH /customers/me/orders/{order_id}/status` | Active owner: cancel a Pending or Confirmed order; send `{"status":"cancelled"}` |
| `GET /restaurants/{restaurant_id}/orders` | Assigned restaurant user: list saved orders |
| `GET /restaurants/{restaurant_id}/orders/{order_id}` | Assigned restaurant user: retrieve a scoped order |
| `PATCH /restaurants/{restaurant_id}/orders/{order_id}/status` | Assigned restaurant user: confirm, prepare, mark ready or cancel an eligible order |
| `PATCH /customers/me/cart/items/{item_id}` | Set an existing available line to the supplied positive integer `quantity` and return the repriced cart |
| `GET /admin/reports/restaurant-revenue` | Administrator only: saved totals of **delivered** orders per restaurant, highest first |
| `GET /admin/reports/most-ordered-items` | Administrator only: purchased quantities per restaurant item across all statuses, highest first |
| `GET /admin/reports/order-counts-by-status` | Administrator only: one row per lifecycle status (legacy `placed` counts as `pending`), zeros included |
| `GET /restaurants/{restaurant_id}/drivers` | Assigned restaurant user only: the demo driver roster, sorted by ID |
| `POST /restaurants/{restaurant_id}/orders/{order_id}/delivery` | Assigned restaurant user only: create the Pending delivery for a **Ready** order (201); repeating returns the existing delivery (200) |
| `GET /restaurants/{restaurant_id}/orders/{order_id}/delivery` | Assigned restaurant user only: read the order's delivery; 404 before it is created |
| `PATCH /restaurants/{restaurant_id}/orders/{order_id}/delivery/driver` | Assigned restaurant user only: assign a roster driver to a Pending delivery, saving their name; a different driver afterwards is a 409 |
| `PATCH /restaurants/{restaurant_id}/orders/{order_id}/delivery/status` | Assigned restaurant staff send `en_route` to record pickup after driver assignment, then `delivered` to complete the order. Each change saves both statuses together. Repeating the current target returns 200 without writing. |

For browser-based account management, open [Customer account](http://127.0.0.1:8000/app/account.html) or follow **My account** from restaurant browsing. Register with a name, email, delivery address and password, then sign in. You can view/update your own name and address, check the saved profile to verify an uncertain update, and deactivate after explicitly confirming the permanent inactive state. A profile refresh preserves fields you are editing and updates untouched fields from the server; saving sends only edited fields. Signing out or session expiration clears displayed personal information and the deactivation confirmation. Passwords are never stored in the browser's account profile; the bearer token is kept in tab-scoped `sessionStorage`. **Sign out of this tab** removes that local copy but does not revoke the server session, which expires after 24 hours. On an expired token, sign in again. Inactive customers can read their profiles but cannot edit or order. For manual browser experiments, use disposable copies of **all** six JSON stores (see [First-Time Setup](docs/FIRST_TIME_SETUP.md#disposable-data-for-manual-experiments)).

In `/docs`, sign in with `POST /auth/login`, then click **Authorize** and paste the `access_token` to call the `/customers/me` endpoints. The [authentication design](docs/AUTH_DESIGN.md) explains tokens, roles and errors. Restaurant users and administrators are created with `python -m app.scripts.create_staff_account` (see the [disposable-data steps](docs/FIRST_TIME_SETUP.md#disposable-data-for-manual-experiments)).

Order details return the same `404 Order not found` for missing and foreign IDs.
To create an order, sign in as an active customer and send the populated cart's
ID and revision to checkout. If `cart_reset_pending` is true, repeat the same
request to finish clearing the purchased revision.
See the [implemented detail contract](docs/M2_API_CONTRACT.md#implemented-order-details-93).

Use IDs returned by the API. The [adopted API/data contract](docs/M1_API_CONTRACT.md) maintains request/response models, cuisine matching, validation, decimal-string prices, partial updates, error precedence, and persistence decisions. `/docs` shows interactive forms and generated schemas.

## Data

The application uses six JSON-array stores: `restaurants.json` (sample restaurants and menus), `customers.json`, `sessions.json`, `staff.json`, `carts.json`, and `orders.json` under `data/`. The five non-restaurant stores are committed empty. Each has its own `*_DATA_PATH` override (`RESTAURANTS_DATA_PATH`, `CUSTOMERS_DATA_PATH`, `SESSIONS_DATA_PATH`, `STAFF_DATA_PATH`, `CARTS_DATA_PATH`, `ORDERS_DATA_PATH`). A seventh, read-only file, `drivers.json`, holds the demo driver roster (`DRIVERS_DATA_PATH`); deliveries are saved inside their order in `orders.json`, and the customer order responses add `delivery_status` and the saved `driver_name`. Passwords are stored only as Argon2id hashes and tokens only as SHA-256 digests. No override is required for normal startup. **For manual writes, redirect all six stores to disposable copies**, following [First-Time Setup](docs/FIRST_TIME_SETUP.md#disposable-data-for-manual-experiments); using the committed files changes repository data.

Menu items are stored inside their restaurant record. Writes persist before returning success and use atomic replacement with a process-wide mutation lock. This supports a single application process; multiple workers and external writers are not coordinated. Invalid/unavailable data produces generic HTTP 500 errors. Stored menu prices above `999.00` are invalid and must be corrected before data operations can succeed; the sample data satisfies the limit.

## Running tests

From the repository root with the virtual environment active:

```sh
python -m pytest
```

Tests use temporary data copies and check that committed `data/` files remain unchanged. Browser tests exercise the frontend pages (including account API workflows) in Chromium against a local test server. Without Playwright/Chromium they skip locally; CI installs both and requires them to run.

```sh
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python -m pytest
```

See [Testing](docs/TESTING.md) for required-browser mode, focused commands, isolation, and the actual CI steps. These are instructions, not a claim of a test run.

## Repository structure

```text
app/main.py             FastAPI entry point, routers, frontend serving
app/api/                Routes, error responses, OpenAPI handling
app/services/           Customer, auth, cart, checkout, order and restaurant rules
app/repositories/       Per-store JSON loading, validation and persistence
app/schemas/            Pydantic request, response and persistence models
app/core/               Shared configuration, security, pricing, locks and JSON helpers
app/scripts/            Local staff account provisioning (not a public endpoint)
frontend/               Discovery, account, cart/checkout, staff sign-in and restaurant management pages
data/                   Six writable JSON stores plus the read-only driver roster
tests/                  Backend/API tests; tests/browser/ for customer and management pages
scrum/                  Team agreement and milestone planning/review records
docs/                   Setup, testing, API contract, milestones, provenance
.github/                CI, issue templates, and PR template
requirements.txt        Pinned application/backend-test dependencies
requirements-dev.txt    Pinned browser-test dependencies
```

## Contributing and documentation

- [Contributor workflow and AI/provenance policy](CONTRIBUTING.md)
- [Testing conventions](docs/TESTING.md)
- [M0 checkpoint](docs/milestones/M0.md), [M1 checkpoint](docs/milestones/M1.md), and [M2 submission readiness](docs/milestones/M2.md#m2-submission-readiness-audit-issue-104)
- [M1 API/data contract](docs/M1_API_CONTRACT.md)
- [M2 API/persistence contract](docs/M2_API_CONTRACT.md), [data model](docs/DATA_MODEL.md), and [M2 evidence/status](docs/milestones/M2.md).
- [M1 Engineering Decision Receipt — menu-item price validation](docs/DECISION_RECEIPT.md)
- [Shared AI provenance record](docs/PROVENANCE.md)
- [M3 evaluator guide](docs/milestone3/EVALUATOR_GUIDE.md), [M3 workflow contract](docs/milestone3/M3_WORKFLOW_CONTRACT.md), and [M3 refactor decision](docs/milestone3/REFACTOR_164_STAFF_ACCESS.md)
- [M3 Scrum planning and review evidence](scrum/M3-SCRUM-PLANNING-2026-11-27.md), [M1 sprint plan](scrum/SPRINT-Planning-M1.md), and [signed team agreement](scrum/team-agreement.md)
- [Agent instructions](AGENTS.md)
