from app.filters import apply_filters
from app.models import SearchParams


def ids(listings):
    return sorted(listing.key for listing in listings)


def test_no_filters_returns_everything(listings):
    assert len(apply_filters(listings, SearchParams())) == 4


def test_price_range_is_inclusive(listings):
    result = apply_filters(listings, SearchParams(min_price=300000, max_price=500000))
    assert ids(result) == ["MLS_A:1", "MLS_A:2", "MLS_B:1"]


def test_min_bedrooms(listings):
    result = apply_filters(listings, SearchParams(min_bedrooms=4))
    assert ids(result) == ["MLS_A:3"]


def test_city_match_ignores_case_and_whitespace(listings):
    result = apply_filters(listings, SearchParams(city="  AUSTIN "))
    assert ids(result) == ["MLS_A:1", "MLS_A:2"]


def test_keyword_is_case_insensitive(listings):
    result = apply_filters(listings, SearchParams(keyword="POOL"))
    assert ids(result) == ["MLS_A:1", "MLS_A:3"]


def test_keyword_requires_every_word(listings):
    result = apply_filters(listings, SearchParams(keyword="pool mountain"))
    assert ids(result) == ["MLS_A:3"]


def test_blank_keyword_and_city_are_ignored(listings):
    assert len(apply_filters(listings, SearchParams(keyword="   ", city=""))) == 4


def test_filters_combine_with_and(listings):
    result = apply_filters(listings, SearchParams(city="denver", min_bedrooms=3, keyword="pool"))
    assert ids(result) == ["MLS_A:3"]


def test_no_matches_returns_empty_list(listings):
    assert apply_filters(listings, SearchParams(min_price=10_000_000)) == []
