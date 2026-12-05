# Testing

These are team testing conventions. The supplied course brief specifies pytest for backend tests; current authoritative course material takes precedence. See [CONTRIBUTING.md](../CONTRIBUTING.md) for workflow and completion criteria.

## M0 minimum coverage

The supplied [M0 specification](milestones/M0.md) requires a working pytest suite covering the health endpoint, the restaurant-list operation, restaurant data/repository behaviour, and at least one meaningful invalid or failure case. Tests must use temporary or isolated data and must not modify committed representative data. Document the verified test command in the root README.

The test-first cycle below is a team convention; the supplied M0 specification requires tests but does not explicitly require that development order. The repository contains this coverage; historical results are recorded in [provenance](PROVENANCE.md). Existence of tests does not establish a passing run on the current checkout.

## Current setup and commands

Follow the [README setup](../README.md#setup) and [first-time setup](FIRST_TIME_SETUP.md#6-verify-the-test-suite). CI installs `requirements.txt` and `requirements-dev.txt` plus Playwright's Chromium on Python 3.12, runs `python -m compileall app`, then `python -m pytest --ignore=tests/browser` and, in a separate process, `python -m pytest tests/browser` with `REQUIRE_BROWSER_TESTS=1`, then rejects tracked changes, untracked files and ignored files under `data/` (even if pytest fails). If any single test runs longer than 120 seconds, CI prints every thread's stack and stops pytest (`faulthandler_timeout`), and each test step is cancelled after 10 minutes, so an intermittent hang fails quickly with a clue instead of running for six hours. The browser tests run in their own process because the one hang captured so far (an in-process `TestClient` waiting for its event-loop thread) happened only after them in the same process. Browser tests in `tests/browser/` skip locally if Playwright or Chromium is unavailable and fail instead when `REQUIRE_BROWSER_TESTS=1`. CI installs Chromium with `python -m playwright install --with-deps chromium`; local setup uses `python -m playwright install chromium`. On Linux, if browser launch reports missing system libraries, use the CI installation command where supported. Run the suite from the repository root in its virtual environment:

```sh
python -m pytest
```

To require both browser modules locally after installing their dependencies:

```powershell
$env:REQUIRE_BROWSER_TESTS = '1'
python -m pytest
Remove-Item Env:REQUIRE_BROWSER_TESTS
```

```sh
REQUIRE_BROWSER_TESTS=1 python -m pytest
```

To reproduce CI's process isolation locally (with Chromium installed):

```sh
python -m pytest --ignore=tests/browser -o faulthandler_timeout=120 -o faulthandler_exit_on_timeout=true
REQUIRE_BROWSER_TESTS=1 python -m pytest tests/browser -o faulthandler_timeout=120 -o faulthandler_exit_on_timeout=true
```

```powershell
python -m pytest --ignore=tests/browser -o faulthandler_timeout=120 -o faulthandler_exit_on_timeout=true
$env:REQUIRE_BROWSER_TESTS = '1'
python -m pytest tests/browser -o faulthandler_timeout=120 -o faulthandler_exit_on_timeout=true
Remove-Item Env:REQUIRE_BROWSER_TESTS
```

The fixtures also accept `PLAYWRIGHT_CHROMIUM_EXECUTABLE` as an optional executable-path override; it is not needed for the normal Playwright install.

Target a real test path/node or behaviour name while developing:

```text
python -m pytest <actual-test-file>
python -m pytest <actual-test-file>::<actual-test-name>
python -m pytest -k <actual-behaviour-name>
```

Replace placeholders; do not run them literally. Use the project's interpreter so pytest and application dependencies resolve from the same environment. No tests collected is not successful feature verification.

`tests/conftest.py` automatically selects temporary paths for all five M2 stores in every test, alongside a temporary restaurant-data copy. Customers, carts, staff and sessions start as empty JSON files. `ORDERS_DATA_PATH` points to a disposable path but `orders.json` is absent by default; it is created only when a test requests the `m2_store_paths` fixture. Tests can request `isolated_restaurants_path` for the restaurant copy or `auth_accounts` to seed test accounts and sessions. A session check detects changes to committed data. CI additionally rejects new and ignored files under `data/`. Group further tests by the responsibilities they exercise.

The create-restaurant browser tests in `tests/browser/test_create_restaurant_browser.py` use the shared live-server and isolated-data fixtures. They cover navigation, real API creation and repository reload, required fields and backend validation, field-error correction before resubmission, recoverable storage errors, stalled-request timeout and lost responses without automatic retries, unexpected responses, duplicate-submit protection, safe text rendering, and keyboard use at a phone viewport. The timeout case advances Playwright's browser clock while holding the POST pending, then verifies restored controls, preserved values, no automatic retry, and a successful later manual submission. Run them with `python -m pytest -q tests/browser/test_create_restaurant_browser.py` after installing the browser dependencies described above. Set `REQUIRE_BROWSER_TESTS=1` to fail rather than skip if Chromium is unavailable.

The Edit restaurant browser tests in `tests/browser/test_edit_restaurant_browser.py` cover navigation from the selected restaurant, prefilled fields, partial PATCH persistence without changing IDs or menu items, no-op edits, validation corrections, missing restaurants, load/save errors, stalled PATCH requests without automatic retries, malformed successful responses, browser-normalized multiline/CRLF values that must not trigger edits to untouched fields, backend-normalized Unicode whitespace on successful writes, and narrow-screen safe rendering. They reuse the same isolated server and data fixtures. Run the focused checks with `python -m pytest -q tests/browser/test_edit_restaurant_browser.py`, or run them with all other tests under required-browser mode.

The [cart/checkout browser tests](../tests/browser/test_cart_checkout_browser.py) exercise real sign-in, cart updates, receipt recovery and inactive-customer denial using six disposable stores. They check that a known unavailable line disables checkout, a later availability change is rejected by the server, and a price-only refresh shows the old and new totals. Profile-read failures block a new order while customers can still remove items or finish a saved order's reset. Run `REQUIRE_BROWSER_TESTS=1 python -m pytest -q tests/browser/test_cart_checkout_browser.py` with Chromium installed.

The [menu editor browser tests](../tests/browser/test_menu_editor_browser.py) cover item creation, partial updates, draft correction, restaurant-scoped access, and removal from staff and customer menus. A manager and a customer use separate Chromium sessions. The customer buys the new item for $6.00 and adds it to a fresh cart. The manager edits it to $7.50. The customer refreshes the cart, checks out at $7.50, and reopens the original $6.00 receipt. Run `python -m pytest -q tests/browser/test_menu_editor_browser.py` with required Chromium to reproduce the workflow for #169 and #163.

The staff sign-in browser suite covers read-only public availability, the assigned manager's two availability actions, read-only controls for known restrictions, and feedback after the backend denies an unassigned manager. Run `python -m pytest -q tests/browser/test_staff_sign_in_browser.py` with required Chromium to verify those paths.

The [role navigation browser suite](../tests/browser/test_role_navigation_browser.py) covers both staff roles browsing a menu and returning to perform an allowed action, tab sign-out, wrong-role feedback, switching with an existing customer session, unassigned managers, and demo sign-in. Run `REQUIRE_BROWSER_TESTS=1 python -m pytest -q tests/browser/test_role_navigation_browser.py` with Chromium installed.

## Write tests before implementation

### M2 contract handoff support

`tests/contracts/` checks the original [M2 contract baseline](M2_API_CONTRACT.md) and
[example bundle](examples/m2.json). Run `python -m pytest -q tests/contracts`.
Its models and in-memory customer/catalog/cart/order doubles originally supported independent
feature development. They are **contract test aids**, not production checkout or authorization implementations
and must not be imported by application code. Each test automatically
receives temporary restaurant, customer, cart, order, staff and session paths.
Only customers, carts, staff and sessions are created as empty JSON files by
default. The order file is initialized when a test requests `m2_store_paths`;
ordinary order-repository tests deliberately exercise the missing-file case.

The session guard snapshots files under `data/`; the CI guard additionally
detects untracked and ignored files. Feature owners still need real
save/reload, failure, authorization and service/API tests. Final #95/#101 integration tests must use the real implementations, not these doubles. The [M2 handoff matrix](milestones/M2.md#m2-submission-readiness-audit-issue-104) identifies the implemented browser/HTTP suites and remaining integration PR gates.

Run `python -m pytest -q tests/test_order_repository.py tests/test_checkout_service.py`
for #91. These tests use a temporary order file, reopen the repository for retry,
and check current pricing, authorization timing and conditional reset failures.
Customer, cart and menu inputs in that focused suite are doubles.
Run `python -m pytest -q tests/test_checkout_api.py` for HTTP coverage with
real bearer authentication and all six temporary stores. It checks 201/200,
price and address snapshots, restart and replay after new cart edits, history
and detail reads, access denials, validation, OpenAPI and both write-failure paths.

Run `python -m pytest -q tests/test_order_history_service.py` for the #92 service.
Independent A1/B1/A2 JSON fixtures verify customer scoping, persisted insertion
order, empty history, unchanged files, stable snapshots after reload, and errors
for missing/unreadable/corrupt stores even when a customer has no orders. The
authorization-boundary tests verify delegation under the workflow lock and
denial before private order reads; they do not implement or prove real auth.
One test connects the real checkout service and order repository to history,
including a second read through a fresh repository. Customer/cart/catalog/auth
remain doubles in that service-only module.
The default full-suite command above includes these tests.

Run `python -m pytest -q tests/test_order_history_api.py` for #92's real-auth
HTTP tests. Independent stored orders verify customer filtering, insertion order,
empty results, inactive access with old/new tokens, invalid/expired/removed
identities, staff denial, corrupt stores and the generated bearer/response schema.
A customer disappearing or becoming unreadable after token resolution is checked
again under the service's workflow lock. Read/denial tests compare every store's
bytes. The integration case registers and signs in through HTTP, adds to the real
cart through HTTP, purchases through the real checkout service, then retrieves
the snapshot through history HTTP and a fresh application. Customer, cart,
catalog, auth and persistence are real; only the clock is fixed. Later address
and menu-price changes do not rewrite historical orders. Checkout's HTTP route
is not part of this test or issue.

Run `python -m pytest -q tests/test_order_details.py` for #93. Independent fixture
orders cover owner/inactive access, missing/foreign 404 equivalence, identity/role
denials before private storage, generic storage failures, current-account rechecks,
fresh repository reload, exact large quantities, and OpenAPI. Its multisubsystem
test registers/signs in, creates/fills a cart via HTTP, invokes the real checkout
service with real stores, changes profile/menu values, and retrieves the original
snapshot through the detail API. All participating files are isolated.

For #89, run `python -m pytest -q tests/test_clear_cart.py`. These tests use real
authentication, cart/customer/catalog/order services and temporary JSON stores to
check clear/repeat, restaurant release, restart, active ownership, generic storage
failures and unchanged state on failed save. The checkout recovery scenario calls
the real checkout service directly, blocks ordinary clear
after an order save/reset failure, then replays the receipt and permits later clear
without changing historical orders. No frontend clear workflow is claimed.

### Test-first cycle

**Team convention:** use a test-first cycle for new or changed behaviour and bug fixes. Tests come before the implementation code they verify.

1. Derive expected behaviour from the acceptance criteria and confirmed requirements.
2. Write a focused automated test using isolated data, then run it before implementing the behaviour. Confirm it fails because the behaviour is missing or incorrect; unrelated environment or setup failures are not evidence of this.
3. Write the smallest implementation needed to make the test pass, then run it again.
4. Repeat for relevant edge and failure cases. Refactor only with passing tests, and re-run affected tests after refactoring.
5. Run broader applicable checks before review and record the actual failing-before and passing-after commands/results in the PR.

For behaviour-preserving refactoring, run existing tests first and add any missing characterization tests before changing implementation. Those tests should pass against the existing behaviour; do not manufacture a failure.

Documentation-only changes do not require application tests. If a behaviour cannot reasonably be automated, explain the limitation, define reproducible manual checks before implementation, and record their outcomes afterward. Missing test infrastructure is a setup task to resolve before implementing testable behaviour, not a reason to defer tests until after the code.

## Naming and assertions

Use behaviour-oriented names, such as `test_add_item_rejects_unavailable_item` when that rule is confirmed. Keep arrange, action, and meaningful assertions clear. A test should verify observable behaviour, not mirror every implementation step.

Ask: **If this behaviour were broken, would this test fail?** Avoid assertions that only prove a mock returned its configured value. Mock external boundaries where useful, but do not mock away the rule, storage operation, or authorization being tested.

## Coverage by responsibility

| Test focus | Verify where relevant |
| --- | --- |
| Services | Business rules, calculations, current-state validation, ownership, permitted transitions, orchestration. |
| Routes/API | Parsing, status/response contracts, authentication and authorization, direct requests that bypass frontend restrictions. |
| Repositories | Serialization, stable IDs, relationships, isolated reads/writes, malformed data, failure behaviour, restart survival. |
| Integration | Important workflows across actual layers, persisted outcomes, historical integrity, and partial failures. |
| Frontend/manual | User workflows, loading/error feedback, keyboard/interaction behaviour, and relevant responsive states. |

Cover normal behaviour, invalid input, boundary values, missing resources, wrong roles or resource owners, invalid state transitions, persistence, and failures as appropriate. Derive expected results from requirements; do not invent rules to justify test cases.

## One default for file isolation

**Team convention:** file-backed tests use pytest's `tmp_path` and a fresh repository instance configured to use that temporary location. Copy required fixture data into it before invoking application code. Tests must never write to representative committed JSON/CSV data.

- Provide an explicit storage-path injection mechanism when implementing repositories; its API is not prescribed here.
- For route/integration tests, use the application's actual dependency mechanism to inject the isolated repository. Verify that no default path falls back to application data.
- Treat committed fixtures as read-only sources, even when testing an edit or migration.
- Ensure every write in a multi-step workflow uses isolated storage.
- Avoid shared mutable fixtures, test-order dependencies, uncontrolled time/randomness, global-machine state, and unnecessary network calls.
- Clean up through fixture lifetimes rather than deleting application data.
- Verify persistence by creating a fresh repository/application instance using the same temporary storage, not only by inspecting cached in-memory state.

If a different isolation mechanism becomes necessary, document the reason and update this convention in the same PR. Never run a suspected unsafe test against application data to see whether it writes there.

## Failures and regression tests

For a bug:

1. Reproduce the specific behaviour using safe data.
2. Before changing implementation code, add and run a focused regression test; confirm it fails for the defect where automation is reasonable.
3. Fix the root cause within the issue's scope.
4. Confirm the regression test and applicable existing tests pass.

Test both errors and resulting state. For checkout, cover order persistence failing before cart clearing, and an order write succeeding before a cart update fails. Check preserved cart/order state, historical meaning, and the agreed retry behaviour. Do not assume multiple JSON/CSV writes are transactional.

When a regression cannot reasonably be automated, explain why and provide reproducible manual evidence plus the remaining risk. Manual verification alone is insufficient for behaviour reasonably covered by automated tests.

## Verification before review

Run focused tests during development and broader applicable tests before review. Re-run affected checks after conflict resolution or changes that invalidate earlier evidence. Use actual configured lint, build, and frontend checks when applicable; the current CI uses compileall and pytest, with no separate configured lint or frontend build step.

Record:

- Exact command and working directory/environment context where relevant.
- Actual result, including relevant pass/fail/skip counts when available.
- Behaviour covered and important checks not performed.
- Manual steps and observed outcomes for changed UI/workflows.
- Any environment limitation, pre-existing failure, product failure, and remaining risk.

Never fabricate output, report an unrun command as passing, weaken assertions to hide a defect, or treat API tests as proof that a frontend works. Documentation-only changes need appropriate link/template/content checks, not invented application test results.

## #101 full workflow integration checks

The backend [complete-workflow tests](../tests/test_complete_workflow.py) run
real account creation and sign-in through the HTTP application, catalog/menu,
cart, checkout and saved-order reads through a fresh API instance. They also
check authorized/unauthorized paths, changed catalog values, rejected requests
and both persistence failure stages. The associated
[browser journey](../tests/browser/test_complete_workflow_browser.py) uses the
real frontend merged through #100 / PR #133 and verifies a visible saved receipt and an owned
order-detail read. These tests do not mock application services, repositories
or HTTP responses; only the clock and deliberate filesystem failures are
controlled. All six data paths are isolated by `tests/conftest.py`.

Focused commands from the repository root (with dependencies and Chromium
installed):

```sh
REQUIRE_BROWSER_TESTS=1 python -m pytest -q tests/test_complete_workflow.py tests/browser/test_complete_workflow_browser.py
python -m compileall app
REQUIRE_BROWSER_TESTS=1 python -m pytest
git status --porcelain --untracked-files=all --ignored -- data/
```

These are verification commands, not claims that a particular execution passed.
PR #136's earlier stacked revision `ec2e271` passed [hosted CI run 44877877769](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44877877769). The branch was synchronized again with `main` after #100 / PR #133, #103 / PR #134, #95 / PR #132, #102 / PR #135 and #104 / PR #137 merged; validate the resolved revision in CI before merging. The browser test now follows the actual Browse restaurants and My cart links instead of opening those pages directly.


### Sign-in-first entry (#170)

Run `REQUIRE_BROWSER_TESTS=1 python -m pytest -q tests/browser/test_entry_browser.py tests/test_frontend.py tests/test_m2_openapi_contract.py` with Chromium installed. The entry suite covers clean launch through both local URLs, role-aware sign-in and session restoration, invalid/expired tokens, changed manager assignments, visitor browsing, legacy restaurant links and demo presets. The two-service Compose packaging and clean packaged-browser verification are tracked in #161 and #162. Its frontend must serve the shared account page at the advertised entry (preserving the /app/ path for entry routing), preserve /app/index.html for browsing and forward /auth/session along with existing API requests.

The staff fulfillment browser tests (`tests/browser/test_staff_orders_browser.py`) cover the real manager queue, order transitions, delivery creation and assignment, pickup/completion, cancellation, stale-state conflicts, uncertain writes, failed reloads, and access restrictions. Run `REQUIRE_BROWSER_TESTS=1 python -m pytest -q tests/browser/test_staff_orders_browser.py` with Chromium installed.

## M3 integration and regression evidence (#163)

The [M3 assignment](https://canvas.ubc.ca/courses/196634/assignments/2501642) scenarios are also described in the [seeded demo walkthrough](milestone3/DEMO_DATA.md#the-five-m3-scenarios). The automated checks below use isolated stores and run in the existing pytest CI jobs.

| M3 scenario | Automated evidence |
| --- | --- |
| Standard fulfillment and reporting | [Delivery integration](../tests/test_deliveries.py) checks one real purchase from checkout through manager progression, dispatch and delivery. The customer sees the same receipt through each stage. All three administrator reports read that order, with zero revenue before completion and the purchased amount and item name after a live menu edit. The [staff fulfillment](../tests/browser/test_staff_orders_browser.py) and [report](../tests/browser/test_admin_reports_browser.py) browser tests exercise the corresponding screens. |
| Unavailable item | [Cart and checkout browser tests](../tests/browser/test_cart_checkout_browser.py) cover a manager marking an item unavailable while it is in a customer's cart. A stale checkout gets 409, creates no order and leaves the cart available for correction. [Checkout API tests](../tests/test_checkout_api.py) also cover menu removal and verify that earlier receipts stay readable. |
| Authoritative price update | [Menu editor browser tests](../tests/browser/test_menu_editor_browser.py) use separate manager and customer sessions. The manager browses and returns to edit the item. The customer refreshes an existing cart, checks out at the new price and reopens the receipt from before the edit at the old price. |
| Changed delivery address | [Checkout API tests](../tests/test_checkout_api.py) place purchases before and after changing the profile address. The second purchase uses the new address while replay, history and details preserve the earlier purchase's address. |
| Cancellation and invalid transition | [Order management tests](../tests/test_order_management.py) cover cancellation of a real purchase, invalid progression from terminal states and unchanged saved data on rejection. [Cancellation browser tests](../tests/browser/test_cancel_order_browser.py) check the move to Past and a 409 if preparation has already started. |

The [complete workflow API tests](../tests/test_complete_workflow.py) cover checkout validation and both checkout write-failure boundaries. The [delivery tests](../tests/test_deliveries.py) inject a failed order-file replacement during pickup and completion, check that the saved order, delivery and reports still agree, then verify retry and replay. The [role navigation tests](../tests/browser/test_role_navigation_browser.py) check manager and administrator sign-in from both entry points, browsing, returning to the workspace and making a permitted change. The [entry tests](../tests/browser/test_entry_browser.py) also cover the customer path, expired sessions and deep links.

Run these focused suites from the repo root. With Chromium installed, set `REQUIRE_BROWSER_TESTS=1` for the browser command.

```sh
python -m pytest -q tests/test_deliveries.py tests/test_checkout_api.py tests/test_complete_workflow.py tests/test_order_management.py tests/test_reports.py
python -m pytest -q tests/browser/test_role_navigation_browser.py tests/browser/test_entry_browser.py tests/browser/test_menu_editor_browser.py tests/browser/test_cart_checkout_browser.py tests/browser/test_cancel_order_browser.py tests/browser/test_staff_orders_browser.py tests/browser/test_admin_reports_browser.py
```

The [clean Compose smoke run on main](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/47484280316) at `6292423` built both development images, verified the sign-in entry and three role actions against isolated demo data, and verified persistence after recreating the containers. The [#162 walkthrough](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/162#issuecomment-7432331720) records all five scenarios on seeded data. The final image archives are verified separately in [#166](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/166).
