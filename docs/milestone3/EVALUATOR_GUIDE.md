# M3 evaluator guide

Food4Thought — Agents Anonymous | COSC 310 | [Repository](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought) | [Project board](https://github.com/users/gwan-kib/projects/2/views/1)

This is the entry point for the final demonstration. The final assessed tag, commit and image downloads are supplied by [#166](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/166). The instructions below apply to the submitted images and matching Compose file; development CI is not a substitute for archive-only verification.

## Start from the submitted release

1. Install Docker with Compose v2 and start Docker. Download both archives (`frontend-m3.tar`, `backend-m3.tar`) and the matching `compose.yaml` into a clean directory.
2. Open a terminal in that directory and follow [prebuilt-image startup](DOCKER_SETUP.md#run-prebuilt-images-evaluator). Load both images, inspect the Compose config, and start with `--no-build --pull never`. No Python, Node, source edits, custom passwords or external data are required. First startup seeds the writable demo volume and uses the packaged read-only driver roster.
3. Open [Food4Thought](http://127.0.0.1:8080/app/) in a browser. Confirm [health](http://127.0.0.1:8080/health) returns `{"status":"ok"}`; use [Swagger UI](http://127.0.0.1:8080/docs) and [OpenAPI JSON](http://127.0.0.1:8080/openapi.json) for API checks.
4. Select the **Demo customer**, **Demo manager**, or **Demo administrator** preset and then **Sign in**. These fill generated local demo credentials. See [accounts and seeded orders](DEMO_DATA.md#what-a-fresh-start-creates). For independent role sessions use separate browser profiles/private windows, or sign out and switch roles. The manager is assigned only to Cedar Bowl; the administrator uses **Reports** from the header.

The default port is 8080 and only the frontend is exposed on loopback. If port 8080 is occupied, stop the conflicting demo instance before evaluation. For a clean scenario reset, use `docker compose down -v` only in the disposable evaluation project, then restart with `docker compose up -d --wait --no-build --pull never`. This deletes that project's demo changes. Normal `docker compose down` preserves them.

## Five evaluation scenarios

Use [the seeded walkthrough](DEMO_DATA.md#the-five-m3-scenarios) for initial data and detailed fulfillment steps. Run each scenario on fresh demo data if the previous one affects its prerequisites.

| Scenario | Actions and expected result |
| --- | --- |
| Standard fulfillment and reports | Customer: Browse restaurants → Cedar Bowl → Add to cart → My cart → Place order. Save the order ID. Manager: assigned editor → Manage orders → Confirm → Prepare → Mark ready → Create delivery → select driver → assign → mark picked up → mark delivered. Customer: reopen My orders and check the same receipt and driver. Admin: Reports; delivered revenue increases by the saved total, item quantities include the purchase, and status counts reflect the delivered order. |
| Unavailable item | Customer adds a Cedar Bowl item; manager marks it unavailable in Menu items before checkout. Customer refreshes cart or attempts checkout with stale availability. New checkout is rejected (409 if attempted stale); no order is created; remove the unavailable line. Re-enable the item if continuing. |
| Authoritative price update | Customer adds a Vegetable bowl. Manager changes its price (e.g. to 15.00). Customer refreshes the cart, sees the changed total, checks out at the new server price. Earlier delivered receipt `demo-order-001` still totals 23.00. |
| Changed delivery address | Customer edits and saves their delivery address in My account, then places a new order. New receipt contains the new address; `demo-order-001` still shows 12 Old Street, Kelowna. |
| Cancellation and invalid transition | Cancel Pending `demo-order-006` from My orders; it moves to Past as Cancelled. Delivered `demo-order-001` has no cancellation/progression controls. To demonstrate backend enforcement, sign in as the owner or assigned manager via Swagger, authorize with the returned bearer token, and PATCH the delivered order's status to `cancelled`; expect 409 and unchanged receipt. |

For a faster demonstration, Ready `demo-order-005` and Picked Up `demo-order-004` are seeded shortcuts. For the full integrated path create a new order as above. See [automated scenario evidence](../TESTING.md#m3-integration-and-regression-evidence-163).

## API and authorization

The [README endpoint list](../../README.md#api-endpoints), [M3 workflow contract](M3_WORKFLOW_CONTRACT.md), and [authentication design](../AUTH_DESIGN.md) explain the current API. In Swagger, call `POST /auth/login` using the generated demo account credentials (the preset fills them in the browser), then use **Authorize** with `access_token`. Use returned resource IDs. Do not publish generated credentials or bearer tokens.

| Role | Scope |
| --- | --- |
| Visitor | Read public restaurant details/menu, register, sign in. |
| Customer | Own profile, cart, checkout and history; active owner only for eligible cancellation. |
| Restaurant user | Current assigned restaurants only: menu, order progression/cancellation, driver roster and delivery. |
| Administrator | Create restaurants, read all three reports; not a substitute for an assigned restaurant user. |

Errors: 401 for missing/invalid identity, 403 for wrong role or prohibited action, 404 for missing or foreign scoped resources, 409 for invalid workflow states or cart conflicts, 422 for invalid request data, and generic 500 for storage failures. Exact error text depends on route (e.g. inactive customer, invalid order transition, report data unavailable); do not infer all paths use the same detail. Swagger's live schema is authoritative for per-route response inventory.

Source inspection for this handoff compared order management and reports route declarations with the existing [live OpenAPI audit](../../tests/test_m2_openapi_contract.py), which checks the complete operation inventory, request/response schemas, bearer declaration and representative real HTTP errors. The [authorization matrix](../../tests/test_authorization_matrix.py) checks actual role/ownership/assignment behavior. The M3 order and delivery operations are included, as are menu deletion, report and session endpoints. See [data model](../DATA_MODEL.md) for saved snapshots, embedded delivery state and file-level durability.

## Testing and evidence

Developers can run from the source checkout with Python 3.12:

```sh
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m playwright install chromium
python -m pytest -q --ignore=tests/browser
python -m pytest -q tests/browser
```

Set `REQUIRE_BROWSER_TESTS=1` before the browser command (PowerShell: `$env:REQUIRE_BROWSER_TESTS = "1"`; POSIX: `export REQUIRE_BROWSER_TESTS=1`) to prevent missing Chromium from silently skipping tests. Tests use isolated stores; the CI data check ensures committed application data stays unchanged. Follow [testing guide](../TESTING.md) for focused commands and [Docker smoke procedure](DOCKER_SETUP.md#smoke-verification) for developers; evaluators do not need Python to use the submitted images.

| Evidence | Verified record |
| --- | --- |
| Integrated regression | [#163 / PR #194](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/194), [scenario-to-test matrix](../TESTING.md#m3-integration-and-regression-evidence-163) |
| Seeded walkthrough | [Sreeram's five-scenario API walkthrough](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/162#issuecomment-7432331720) on its recorded revision |
| CI and Docker | [CI](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/47489188005) and [Docker smoke](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/47489187968) passed on main `fe845ec` |
| Engineering decision | [Shared staff access #164](REFACTOR_164_STAFF_ACCESS.md), original [PR #182](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/182) and evidence [PR #195](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/195) |
| Scrum and contributions | [M3 planning/review record](../../scrum/M3-SCRUM-PLANNING-2026-11-27.md), [AI provenance](../PROVENANCE.md) |

## Limitations and outstanding release gates

Single backend process and local demo only; JSON files are atomically replaced individually, not a multi-file transaction. Checkout persists its receipt before conditional reset, and recovery is tied to the original cart revision. Delivery and order state are embedded together; the backend enforces transitions. The demo presets are intentionally local, not production authentication provisioning.

- Independent teammate: follow this guide from the actual packaged images, record revision/tag, steps, results and any problem in #165 or the documentation PR. No independent packaged-run sign-off is claimed yet.
- [#166](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/166): exact archive-only run, download links, assessed tag/SHA, Canvas team PDF and agreed contribution percentages.
- [#167](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/167): rehearsal and presentation. Each student must be able to explain their own work and validate AI-generated artifacts.
- Verify final formats directly against [team Canvas assignment](https://canvas.ubc.ca/courses/196634/assignments/2501642) and [individual rubric](https://canvas.ubc.ca/courses/196634/assignments/2619583). The issue records conflicting M1-tag wording in the team rubric; do not silently substitute an M1 tag for the M3 release. This handoff uses existing repository scenario evidence and issue acceptance criteria; Canvas was not independently reopened for this revision.
