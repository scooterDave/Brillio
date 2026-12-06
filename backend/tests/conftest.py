from datetime import date

import pytest

from app.models import Listing

TODAY = date(2026, 12, 6)


def make_listing(**overrides) -> Listing:
    """A valid listing with sensible defaults; override only what a test cares about."""
    data = {
        "id": "1",
        "source": "MLS_A",
        "address": "1 Test St",
        "city": "Austin",
        "state": "TX",
        "zip": "78701",
        "price": 400000,
        "bedrooms": 3,
        "bathrooms": 2.0,
        "sqft": 1500,
        "latitude": 30.0,
        "longitude": -97.0,
        "listedDate": "2026-12-06",
        "status": "active",
        "description": "Nice house with a pool",
    }
    data.update(overrides)
    return Listing.model_validate(data)


@pytest.fixture
def listings() -> list[Listing]:
    return [
        make_listing(id="1", price=300000, bedrooms=2, city="Austin", description="Cozy condo with pool"),
        make_listing(id="2", price=500000, bedrooms=3, city="austin ", description="Big backyard"),
        make_listing(id="3", price=700000, bedrooms=4, city="Denver", description="Mountain views and pool"),
        make_listing(id="1", source="MLS_B", price=450000, bedrooms=3, city="Denver", description="Garage"),
    ]
