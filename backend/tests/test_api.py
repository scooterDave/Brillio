"""End-to-end tests through HTTP against the bundled data file."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:  # `with` runs startup, which loads the data
        yield c


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_search_returns_camel_case_page(client):
    body = client.get("/api/listings/search", params={"pageSize": 5}).json()
    assert body["page"] == 1
    assert body["pageSize"] == 5
    assert body["total"] == 12
    assert body["totalPages"] == 3
    assert len(body["items"]) == 5
    first = body["items"][0]
    for field in ("address", "price", "bedrooms", "score", "scoreBreakdown", "listedDate"):
        assert field in first


def test_results_are_sorted_by_score(client):
    items = client.get("/api/listings/search", params={"targetBudget": 450000, "pageSize": 100}).json()["items"]
    scores = [item["score"] for item in items]
    assert scores == sorted(scores, reverse=True)


def test_same_id_from_two_feeds_are_both_returned(client):
    items = client.get("/api/listings/search", params={"city": "austin", "pageSize": 100}).json()["items"]
    assert {"MLS_A:1001", "MLS_B:1001"} <= {item["key"] for item in items}


def test_min_greater_than_max_is_400(client):
    res = client.get("/api/listings/search", params={"minPrice": 500000, "maxPrice": 100000})
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "INVALID_FILTER"
    assert "minPrice must be less than or equal to maxPrice" in res.json()["error"]["details"][0]["issue"]


@pytest.mark.parametrize("size", [0, -1])
def test_non_positive_page_size_is_400(client, size):
    res = client.get("/api/listings/search", params={"pageSize": size})
    assert res.status_code == 400
    assert res.json()["error"]["details"][0]["field"] == "pageSize"


def test_non_numeric_value_is_400(client):
    res = client.get("/api/listings/search", params={"minPrice": "abc"})
    assert res.status_code == 400
    assert res.json()["error"]["details"][0]["field"] == "minPrice"


def test_unknown_param_is_400(client):
    res = client.get("/api/listings/search", params={"minprice": 1})
    assert res.status_code == 400


def test_unknown_city_is_400_with_suggestions(client):
    res = client.get("/api/listings/search", params={"city": "Atlantis"})
    assert res.status_code == 400
    error = res.json()["error"]
    assert error["code"] == "UNKNOWN_CITY"
    assert "Austin" in error["details"][0]["knownCities"]


def test_known_city_with_no_matches_is_200_with_message(client):
    res = client.get("/api/listings/search", params={"city": "Austin", "minPrice": 5_000_000})
    assert res.status_code == 200
    body = res.json()
    assert body["items"] == [] and body["total"] == 0
    assert body["message"]


def test_page_past_end_is_400(client):
    res = client.get("/api/listings/search", params={"pageSize": 5, "page": 4})
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "PAGE_OUT_OF_RANGE"


def test_last_page_is_partial(client):
    body = client.get("/api/listings/search", params={"pageSize": 5, "page": 3}).json()
    assert len(body["items"]) == 2
