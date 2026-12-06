import pytest
from pydantic import ValidationError

from app.models import MAX_PAGE_SIZE, SearchParams
from app.repository import parse_listings
from conftest import make_listing


@pytest.mark.parametrize(
    "bad",
    [
        {"minPrice": 500, "maxPrice": 100},
        {"pageSize": 0},
        {"pageSize": -5},
        {"pageSize": MAX_PAGE_SIZE + 1},
        {"page": 0},
        {"minPrice": -1},
        {"minBedrooms": -1},
        {"targetBudget": 0},
        {"minPrice": "cheap"},
        {"minprice": 100},  # typo'd name is rejected, not silently ignored
    ],
)
def test_invalid_params_are_rejected(bad):
    with pytest.raises(ValidationError):
        SearchParams.model_validate(bad)


def test_equal_min_and_max_price_is_allowed():
    params = SearchParams.model_validate({"minPrice": 100, "maxPrice": 100})
    assert params.min_price == params.max_price == 100


def test_defaults():
    params = SearchParams()
    assert (params.page, params.page_size) == (1, 10)


def test_loader_skips_invalid_and_duplicate_records():
    good = make_listing().model_dump(by_alias=True, mode="json")
    bad = {**good, "id": "2", "status": "unknown"}
    duplicate = dict(good)
    other_feed_same_id = {**good, "source": "MLS_B"}
    result = parse_listings({"listings": [good, bad, duplicate, other_feed_same_id]})
    assert [listing.key for listing in result] == ["MLS_A:1", "MLS_B:1"]


def test_loader_accepts_bare_array():
    good = make_listing().model_dump(by_alias=True, mode="json")
    assert len(parse_listings([good])) == 1
