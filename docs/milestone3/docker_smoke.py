"""Exercise the packaged app through its public Nginx URL using real browser sessions.
Use only a disposable Compose project: the smoke test deliberately changes demo data.
"""

import argparse

from playwright.sync_api import expect, sync_playwright

CUSTOMER_NAME = "Compose Smoke Customer"
MANAGER_DESCRIPTION = "Compose smoke test menu"
CAFE_NAME = "Compose Smoke Cafe"
DELIVERY_PATH = "/restaurants/restaurant-001/orders/demo-order-005/delivery"
EXPECTED_DRIVER = {"id": "driver-001", "name": "Sam Patel"}


def sign_in(page, url, preset):
    page.goto(f"{url}/app/")
    form = page.locator("#signin-form")
    expect(form).to_be_visible()
    expect(page).to_have_url(f"{url}/app/")
    page.get_by_role("button", name=preset, exact=True).click()
    expect(form.get_by_label("Email")).not_to_have_value("")
    expect(form.get_by_label("Password")).not_to_have_value("")
    with page.expect_response("**/auth/login") as login:
        form.get_by_role("button", name="Sign in", exact=True).click()
    assert login.value.status == 200
    if preset == "Demo manager":
        expect(page).to_have_url(f"{url}/app/edit-restaurant.html?id=restaurant-001")
    elif preset == "Demo administrator":
        expect(page).to_have_url(f"{url}/app/create-restaurant.html")
    key = "food4thought.customer.token" if preset == "Demo customer" else "food4thought.staff.token"
    token = page.wait_for_function("(key) => sessionStorage.getItem(key)", arg=key).json_value()
    return {"Authorization": f"Bearer {token}"}


def smoke(browser, url):
    for preset in ("Demo customer", "Demo manager", "Demo administrator"):
        context = browser.new_context()
        try:
            page = context.new_page()
            assert page.request.get(f"{url}/health").json() == {"status": "ok"}
            assert page.request.get(f"{url}/docs").ok
            assert "/auth/login" in page.request.get(f"{url}/openapi.json").json()["paths"]
            assert page.request.get(f"{url}/restaurants/restaurant-001/menu").ok
            headers = sign_in(page, url, preset)

            if preset == "Demo customer":
                expect(page.locator("#profile-email")).to_have_text("customer@food4thought.invalid")
                page.locator("#profile-name").fill(CUSTOMER_NAME)
                with page.expect_response(lambda r: r.request.method == "PATCH" and r.url.endswith("/customers/me")) as saved:
                    page.locator("#profile-form").get_by_role("button", name="Save changes").click()
                assert saved.value.status == 200
                expect(page.locator("#profile-status")).to_contain_text("Profile updated")
                page.get_by_role("link", name="Browse restaurants", exact=True).click()
                expect(page).to_have_url(f"{url}/app/index.html")
                expect(page.locator("#restaurant-list button[data-restaurant-id='restaurant-001']")).to_be_visible()
                page.goto(f"{url}/app/#/restaurants/restaurant-001")
                expect(page).to_have_url(f"{url}/app/index.html#/restaurants/restaurant-001")
                expect(page.locator("#menu-list li").first).to_be_visible()
            elif preset == "Demo manager":
                expect(page).to_have_url(f"{url}/app/edit-restaurant.html?id=restaurant-001")
                expect(page.get_by_label("Name", exact=True)).to_have_value("Cedar Bowl")
                page.get_by_label("Description", exact=True).fill(MANAGER_DESCRIPTION)
                with page.expect_response(lambda r: r.request.method == "PATCH" and r.url.endswith("/restaurants/restaurant-001")) as saved:
                    page.get_by_role("button", name="Save changes").click()
                assert saved.value.status == 200
                expect(page.locator("#edit-status")).to_contain_text("Changes saved")
                drivers = page.request.get(f"{url}/restaurants/restaurant-001/drivers", headers=headers)
                assert drivers.status == 200
                roster = drivers.json()
                assert len(roster) == 3 and EXPECTED_DRIVER in roster
                delivery = page.request.post(f"{url}{DELIVERY_PATH}", headers=headers)
                assert delivery.status == 201
                assert delivery.json()["status"] == "pending"
                assigned = page.request.patch(
                    f"{url}{DELIVERY_PATH}/driver", headers=headers,
                    data={"driver_id": EXPECTED_DRIVER["id"]},
                )
                assert assigned.status == 200
                assert assigned.json()["status"] == "driver_assigned"
                assert assigned.json()["driver"] == EXPECTED_DRIVER
                assert assigned.json()["order_status"] == "ready"
            else:
                expect(page).to_have_url(f"{url}/app/create-restaurant.html")
                page.get_by_label("Name", exact=True).fill(CAFE_NAME)
                page.get_by_label("Cuisine", exact=True).fill("Cafe")
                page.get_by_label("Description", exact=True).fill("Disposable smoke test")
                with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/restaurants")) as saved:
                    page.get_by_role("button", name="Create restaurant", exact=True).click()
                assert saved.value.status == 201
                expect(page.locator("#create-status")).to_contain_text(CAFE_NAME)
            print(f"{preset}: browser action passed")
        finally:
            context.close()


def verify_persistence(browser, url):
    context = browser.new_context()
    try:
        page = context.new_page()
        sign_in(page, url, "Demo customer")
        expect(page.locator("#profile-name")).to_have_value(CUSTOMER_NAME)
        restaurant = page.request.get(f"{url}/restaurants/restaurant-001")
        assert restaurant.ok and restaurant.json()["description"] == MANAGER_DESCRIPTION
        restaurants = page.request.get(f"{url}/restaurants")
        assert restaurants.ok and any(row["name"] == CAFE_NAME for row in restaurants.json())
    finally:
        context.close()

    context = browser.new_context()
    try:
        page = context.new_page()
        headers = sign_in(page, url, "Demo manager")
        delivery = page.request.get(f"{url}{DELIVERY_PATH}", headers=headers)
        assert delivery.status == 200
        assert delivery.json()["status"] == "driver_assigned"
        assert delivery.json()["driver"] == EXPECTED_DRIVER
        assert delivery.json()["order_status"] == "ready"
        print("Persisted customer, restaurant and delivery writes survived container recreation")
    finally:
        context.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8080")
    parser.add_argument("--verify-persistence", action="store_true")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            check = verify_persistence if args.verify_persistence else smoke
            check(browser, args.url.rstrip("/"))
        finally:
            browser.close()


if __name__ == "__main__":
    main()
