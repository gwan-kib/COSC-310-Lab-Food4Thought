# M3 demonstration data and accounts (#162)

The demo setup (`python -m app.scripts.run_demo` locally, or the backend container from [#161](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/161)) prepares everything the five M3 scenarios need. Nothing has to be provisioned by hand.

## What a fresh start creates

A demo directory that has no `orders.json` yet is treated as a first start. It then gets:

| Data | Source | Notes |
| --- | --- | --- |
| Restaurants and menus | Copy of `data/restaurants.json` | Cedar Bowl (`restaurant-001`) and Harbour Slice (`restaurant-002`), all items available |
| Driver roster | `data/drivers.json`, read in place | `driver-001` Sam Patel, `driver-002` Alex Chen, `driver-003` Jordan Lee |
| Demo customer | Registered through the normal account service | `customer@food4thought.invalid`, address `100 Demo Lane, Kelowna` |
| Demo manager | Provisioned staff account | `manager@cedarbowl.invalid`, assigned to Cedar Bowl only |
| Demo administrator | Provisioned staff account | `admin@food4thought.invalid`, no restaurant assignment |
| Passwords | Generated once, saved in the demo directory | The **Demo customer / manager / administrator** buttons on the sign-in page fill them in |
| Six orders for the demo customer | Saved through the normal order repository | See below |

Empty carts and sessions are created alongside them. A demo directory that already has `orders.json` is never reseeded, so restarts keep every change made during a demonstration.

`orders.json` is written last, in one step, and only after every seed order has been built and validated. If the first start fails partway (for example, account setup fails or the disk is full), no order store is left behind, and the next start seeds again from scratch.

### Seeded orders

| Order | Restaurant | Status | Delivery | Why it is there |
| --- | --- | --- | --- | --- |
| `demo-order-001` | Cedar Bowl | Delivered | Delivered by Sam Patel | Bought at an older price (11.50) and sent to an older address (`12 Old Street, Kelowna`), so history visibly differs from the current menu and profile |
| `demo-order-002` | Cedar Bowl | Cancelled | None | Counts in item rankings and status counts but adds no revenue |
| `demo-order-003` | Harbour Slice | Delivered | Delivered by Jordan Lee | Gives revenue for a second restaurant |
| `demo-order-004` | Cedar Bowl | Picked Up (customers see **Out for delivery**) | En route with Sam Patel | Ready to be marked delivered |
| `demo-order-005` | Cedar Bowl | Ready | None yet | Staff can create its delivery and assign a driver |
| `demo-order-006` | Cedar Bowl | Pending | None | Can be confirmed, or cancelled by the customer or staff |

With this data, **Reports** shows revenue of 28.50 for Harbour Slice and 23.00 for Cedar Bowl, plus counts of Pending 1, Ready 1, Picked Up 1, Delivered 2 and Cancelled 1.

## Resetting to the starting state

- **Local demo:** stop the server, delete the `.demo-data/` directory, and start `python -m app.scripts.run_demo` again.
- **Docker:** `docker compose down -v` removes this Compose project's demo volume. The next `docker compose up` starts fresh. See the [Docker setup](DOCKER_SETUP.md) for the project-name rules.

Both reset all demo data, including new accounts, carts and orders.

## The five M3 scenarios

| Scenario | Starting point in the seeded data | Steps |
| --- | --- | --- |
| Standard fulfillment | A new checkout (full path), or `demo-order-005` (Ready) as a shortcut | See [the full sequence](#standard-fulfillment-step-by-step) below |
| Unavailable item | Any item in a customer cart | As the customer, add an item. As the manager, mark it unavailable. Checkout is refused, and no order is created |
| Price update | One Cedar Bowl Vegetable bowl in the customer's open cart | In a separate manager session, open **Manage restaurant**, edit Vegetable bowl, and save a new price. As the customer, select **Refresh cart**, verify the changed total, and place the order. Open the earlier delivered receipt `demo-order-001` in **My orders**. Its two Vegetable bowls still total $23.00. |
| Address change | `demo-order-001` (old address) | As the customer, change the delivery address in **My account** and place an order. The new order uses the new address; earlier orders keep theirs |
| Cancellation and invalid transition | `demo-order-006` (Pending), `demo-order-001` (Delivered) | Cancel the Pending order; it moves to **Past** as Cancelled. Progressing or cancelling the Delivered order is refused |

### Standard fulfillment, step by step

1. **Customer:** add items, then check out. The new order is **Pending**.
2. **Manager:** confirm the order (**Confirmed**), start preparing it (**Preparing**), then mark it **Ready**.
3. **Manager:** create its delivery (**Pending** delivery), then assign a driver from the roster (**Driver assigned**).
4. **Manager:** mark it picked up. The order becomes **Picked Up** (customers see **Out for delivery**) and the delivery **En route**.
5. **Manager:** mark it delivered. The order and the delivery are both **Delivered**.
6. **Administrator:** refresh **Reports**. The order's total is added to its restaurant's revenue, and the status counts move by one.

To start part-way, `demo-order-005` is already Ready (go to step 3), and `demo-order-004` is already Picked Up (go to step 5).

### What each scenario relies on

- Delivery creation, driver assignment, the roster and the customer's delivery stage come from [#152](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/152).
- Pending → Confirmed → Preparing → Ready, cancellation and the staff order queue come from [#151](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/151) (merged in PR #185).
- Pickup and completion come from [#153](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/153).
- The manager's order and menu screens come from [#155](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/155) and [#169](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/169).

For the staff steps, sign in as the demo manager, choose **Manage orders** in the assigned restaurant editor, and use the action buttons on the relevant order. For driver assignment, select a roster driver first. The queue refreshes from the API after each action. To demonstrate cancellation, cancel `demo-order-006` while it is Pending; confirm the prompt and check it appears under Completed and cancelled orders. Delivered orders have no action buttons. To demonstrate a stale request, open the same Pending order in two manager tabs, advance it to Preparing in one, then attempt cancellation from the stale tab; the API rejects it and the second queue refreshes. Read the same order in the customer’s history after pickup and completion. The [evaluator guide](EVALUATOR_GUIDE.md) uses these fixtures and records the expected outcomes. Use separate browser profiles or private windows for the different roles; switching accounts in one tab replaces its session. Reset a disposable Compose project between independent scenarios if earlier changes would affect the starting data.

## Verification

`tests/test_demo_data.py` starts the demo from an empty directory. It checks that:

- the six orders are valid and belong to the demo customer
- the history keeps the old price and address
- every report has data
- the manager can dispatch the Ready order
- restarts never reseed or overwrite existing orders
