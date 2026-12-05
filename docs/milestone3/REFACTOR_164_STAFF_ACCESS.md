# Refactor decision: one shared staff authorization check (#164)

**Milestone:** M3  
**Issue:** [#164](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/164)  
**Owner:** Sreeram Nara. Affected code: restaurant management (M1/M2) and deliveries (#152). Reviewers from those areas were requested on the PR.
**Affected-owner agreement:** *pending.* Thomas (restaurant workflows, #151/#153) was asked on [PR #182](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/182). Record his answer here, with a link, before merging.

## Evidence

- **The design and the code had drifted apart.** [AUTH_DESIGN](../AUTH_DESIGN.md) (#84) promised a shared helper so staff checks would not be duplicated. It was never added: `RestaurantService` kept private `_require_staff` / `_require_assignment` methods.
- **Integration repeated the logic.** Adding deliveries (#152) needed the same rule: a restaurant user, rechecked against the current staff record, assigned to the restaurant in the path. `DeliveryService` copied it, with its own `FulfillmentAccessDenied` / `FulfillmentAuthenticationRequired` errors and its own route mapping. #151 (restaurant order queue) and #153 (pickup and completion) need the rule again. Without a change there would be four copies, each able to drift. For example, one copy could forget to recheck the stored role after a session was issued.
- **The rule is security-relevant.** The [authorization audit](../../tests/test_authorization_matrix.py) (#160) checks it from the outside for every restaurant-scoped route. That includes an assignment removed during an existing session, which only works if every copy rereads the staff record.

## Change

`app/services/staff_access.py` now holds the one implementation:

- `StaffAccess.require(role)`: the caller's current `StaffAccount` if it still has `role`. It raises `AuthenticationRequired` for no caller or a deleted account, and `PermissionDenied` for a wrong role in either the session or the stored record.
- `StaffAccess.require_assignment(account, restaurant_id)` and `require_assigned_restaurant_user(restaurant_id)`, which check the current `restaurant_ids`.

`RestaurantService` and `DeliveryService` both delegate to it. The delivery-specific error classes are gone, so both routers map the same two errors. `RestaurantService` still exports `AuthenticationRequired` and `PermissionDenied`, so existing imports keep working.

**Behaviour is unchanged.** The order of checks inside restaurant management stays the same: a missing restaurant is still a 404 before the assignment check, as AUTH_DESIGN specifies.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Leave each service with its own copy | The duplication was already growing (two copies, two more due), and each copy can drift in a security check |
| A FastAPI dependency that checks the assignment from the path | It would move a business rule into the HTTP layer. Services could no longer be tested or reused without FastAPI. It would also change restaurant management's 404-before-403 order for missing restaurants |
| A base class shared by the services | It couples unrelated services through inheritance just to share two methods. A small collaborator object is easier to test on its own and to explain |

## Verification

- **Characterization:** `tests/test_authorization_matrix.py` (#160, 126 cases) and the existing restaurant management, demo and delivery tests ran before and after the refactor without changes.
- **New unit tests:** `tests/test_staff_access.py` (8 cases) checks the helper directly: an assigned manager, an unassigned restaurant, wrong roles, a session role that no longer matches the stored account, and a deleted account.
- **Result:** `python -m pytest -q --ignore=tests/browser` passed 1208 after integrating #179, #181 and `main` with #185 (2026-12-04).

## Remaining limitations

- Customer checks are still spread across `CustomerService.active_customer_for`, `require_history_customer` and the route pre-checks. They behave the same, but they were not merged here, to keep this change focused on staff access.
- `StaffAccess` rereads `staff.json` on every call. That is fine for the JSON-file scale of this project. The in-process workflow lock does not make the staff read and the later order write one transaction; the [M3 contract](M3_WORKFLOW_CONTRACT.md#json-durability-and-division-of-responsibility) documents this cross-file limit.
- #151 (PR #185) merged first with its own guard, `RestaurantService.require_assigned_restaurant_user`. That guard now delegates to `StaffAccess`, so order status changes, deliveries and restaurant management share one check. #153 should use it too.
