"""Verify Food4Thought's restaurant name search (#158) through HTTP and direct service calls.
Name search matches part of a restaurant name ignoring case, combines with the existing
cuisine filter, rejects blank values before storage is read, and never writes data.
"""

import json

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.repositories.restaurant import RestaurantRepository
from app.services.restaurant import RestaurantService


def _restaurant(identifier, name, cuisine):
    return {"id": identifier, "name": name, "cuisine": cuisine, "description": "Test kitchen"}


RESTAURANTS = [
    _restaurant("a", "Cedar Bowl", "Japanese"),
    _restaurant("b", "Harbour Slice", "Italian"),
    _restaurant("c", "Bowl & Basket", "Italian"),
    _restaurant("d", "Großer Grill", "German"),
    _restaurant("e", "Sushi Harbour", "Japanese"),
]


@pytest.fixture
def search_data(isolated_restaurants_path):
    isolated_restaurants_path.write_text(json.dumps(RESTAURANTS), encoding="utf-8")
    return isolated_restaurants_path


def _ids(response):
    assert response.status_code == 200
    return [restaurant["id"] for restaurant in response.json()]


# Matching


@pytest.mark.parametrize("query", ["bowl", "BOWL", "  Bowl  ", "owl"])
def test_name_search_matches_part_of_the_name_ignoring_case_and_whitespace(search_data, query):
    assert _ids(TestClient(app).get("/restaurants", params={"name": query})) == ["a", "c"]


def test_name_search_keeps_stored_order_and_full_records(search_data):
    response = TestClient(app).get("/restaurants", params={"name": "harbour"})

    assert response.json() == [RESTAURANTS[1], RESTAURANTS[4]]


def test_name_search_uses_casefold_and_matches_punctuation_literally(search_data):
    assert _ids(TestClient(app).get("/restaurants", params={"name": "GROSSER"})) == ["d"]
    assert _ids(TestClient(app).get("/restaurants", params={"name": "& bas"})) == ["c"]


def test_name_search_with_no_match_returns_an_empty_list(search_data):
    assert _ids(TestClient(app).get("/restaurants", params={"name": "Taco"})) == []


def test_name_search_does_not_match_cuisine_or_description(search_data):
    assert _ids(TestClient(app).get("/restaurants", params={"name": "Japanese"})) == []
    assert _ids(TestClient(app).get("/restaurants", params={"name": "kitchen"})) == []


# Combined with the cuisine filter


def test_name_and_cuisine_must_both_match(search_data):
    client = TestClient(app)

    assert _ids(client.get("/restaurants", params={"name": "bowl", "cuisine": "italian"})) == ["c"]
    assert _ids(client.get("/restaurants", params={"name": "harbour", "cuisine": "japanese"})) == ["e"]
    assert _ids(client.get("/restaurants", params={"name": "bowl", "cuisine": "German"})) == []


def test_default_and_cuisine_only_listing_are_unchanged(search_data):
    client = TestClient(app)

    assert client.get("/restaurants").json() == RESTAURANTS
    assert _ids(client.get("/restaurants", params={"cuisine": "Italian"})) == ["b", "c"]


def test_name_search_does_not_write_storage(search_data):
    before = search_data.read_bytes()

    TestClient(app).get("/restaurants", params={"name": "bowl", "cuisine": "Japanese"})

    assert search_data.read_bytes() == before


# Validation and failures


@pytest.mark.parametrize("query", ["", "   ", "\t"])
def test_blank_name_returns_422_before_storage_is_read(isolated_restaurants_path, query):
    isolated_restaurants_path.write_text("{broken", encoding="utf-8")

    response = TestClient(app).get("/restaurants", params={"name": query})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "name"]


def test_name_search_reports_storage_failure(isolated_restaurants_path):
    isolated_restaurants_path.unlink()

    response = TestClient(app).get("/restaurants", params={"name": "Bowl"})

    assert (response.status_code, response.json()) == (500, {"detail": "Restaurant data is unavailable"})


# Documentation and service


def test_openapi_documents_name_and_cuisine_together():
    operation = TestClient(app).get("/openapi.json").json()["paths"]["/restaurants"]["get"]
    parameters = {p["name"]: p for p in operation["parameters"]}

    assert parameters["name"]["in"] == "query"
    assert parameters["name"]["required"] is False
    assert "part of" in parameters["name"]["description"]
    assert "name" in operation["description"] and "cuisine" in operation["description"]
    assert set(operation["responses"]) == {"200", "422", "500"}


def test_service_combines_name_and_cuisine(search_data):
    service = RestaurantService(RestaurantRepository(search_data))

    assert [r.id for r in service.list_restaurants(name=" HARBOUR ")] == ["b", "e"]
    assert [r.id for r in service.list_restaurants(cuisine="Italian", name="bowl")] == ["c"]
    assert [r.id for r in service.list_restaurants("Italian")] == ["b", "c"]
