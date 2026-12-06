"""Filter predicates. Each returns True when the listing should be kept."""

from .models import Listing, SearchParams
from .repository import normalize_city


def matches_price(listing: Listing, params: SearchParams) -> bool:
    if params.min_price is not None and listing.price < params.min_price:
        return False
    if params.max_price is not None and listing.price > params.max_price:
        return False
    return True


def matches_bedrooms(listing: Listing, params: SearchParams) -> bool:
    return params.min_bedrooms is None or listing.bedrooms >= params.min_bedrooms


def matches_city(listing: Listing, params: SearchParams) -> bool:
    if not params.city or not params.city.strip():
        return True
    return normalize_city(listing.city) == normalize_city(params.city)


def matches_keyword(listing: Listing, params: SearchParams) -> bool:
    """Every word of the keyword must appear in the description (case-insensitive)."""
    if not params.keyword or not params.keyword.strip():
        return True
    description = listing.description.casefold()
    return all(word in description for word in params.keyword.casefold().split())


ALL_FILTERS = (matches_price, matches_bedrooms, matches_city, matches_keyword)


def apply_filters(listings: list[Listing], params: SearchParams) -> list[Listing]:
    return [listing for listing in listings if all(f(listing, params) for f in ALL_FILTERS)]
