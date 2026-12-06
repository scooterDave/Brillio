"""Search pipeline: validate city -> filter -> score -> sort -> paginate."""

from datetime import date

from .filters import apply_filters
from .models import Listing, ScoreBreakdown, SearchParams, SearchResponse, SearchResultItem
from .pagination import paginate, total_pages
from .repository import normalize_city
from .scoring import score_listing, sort_key


class UnknownCityError(ValueError):
    def __init__(self, city: str, known_cities: list[str]):
        super().__init__(f"No listings in city '{city}'")
        self.city = city
        self.known_cities = known_cities


def known_cities(listings: list[Listing]) -> list[str]:
    """One display name per normalized city, e.g. 'Austin' and 'austin ' collapse to one entry."""
    by_key: dict[str, str] = {}
    for listing in listings:
        by_key.setdefault(normalize_city(listing.city), listing.city.strip())
    return sorted(by_key.values(), key=str.casefold)


def search(listings: list[Listing], params: SearchParams, today: date) -> SearchResponse:
    if params.city and params.city.strip():
        cities = known_cities(listings)
        if normalize_city(params.city) not in {normalize_city(c) for c in cities}:
            raise UnknownCityError(params.city, cities)

    matched = apply_filters(listings, params)

    scored = []
    for listing in matched:
        score, budget, recency = score_listing(listing, params.target_budget, today)
        scored.append((score, budget, recency, listing))
    scored.sort(key=lambda row: sort_key(row[0], row[3]))

    page_rows = paginate(scored, params.page, params.page_size)
    items = [
        SearchResultItem(
            key=listing.key,
            id=listing.id,
            source=listing.source,
            address=listing.address,
            city=listing.city,
            state=listing.state,
            price=listing.price,
            bedrooms=listing.bedrooms,
            bathrooms=listing.bathrooms,
            listed_date=listing.listed_date,
            status=listing.status,
            score=score,
            score_breakdown=ScoreBreakdown(budget=budget, recency=recency),
        )
        for score, budget, recency, listing in page_rows
    ]

    return SearchResponse(
        items=items,
        page=params.page,
        page_size=params.page_size,
        total=len(scored),
        total_pages=total_pages(len(scored), params.page_size),
        message=None if scored else "No listings match these filters.",
    )
