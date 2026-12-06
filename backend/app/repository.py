"""Loads listings from the JSON feed file and normalizes the messy bits."""

import json
import logging
import os
from pathlib import Path

from pydantic import ValidationError

from .models import Listing

logger = logging.getLogger(__name__)

DEFAULT_DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "sample_listings.json"


def normalize_city(city: str) -> str:
    """'  new   York ' and 'New York' compare equal: trim, collapse spaces, ignore case."""
    return " ".join(city.split()).casefold()


def parse_listings(raw: object) -> list[Listing]:
    """Accepts either a bare JSON array or an object with a "listings" array.

    Records that fail validation are skipped and logged rather than crashing the
    whole service, since one bad row in a feed shouldn't take search down.
    """
    records = raw.get("listings", []) if isinstance(raw, dict) else raw
    if not isinstance(records, list):
        raise ValueError("Listings file must be a JSON array or an object with a 'listings' array")

    listings: list[Listing] = []
    seen_keys: set[str] = set()
    for index, record in enumerate(records):
        try:
            listing = Listing.model_validate(record)
        except ValidationError as exc:
            logger.warning("Skipping invalid listing at index %d: %s", index, exc.errors())
            continue
        if listing.key in seen_keys:
            logger.warning("Skipping duplicate listing key %s at index %d", listing.key, index)
            continue
        seen_keys.add(listing.key)
        listings.append(listing)
    return listings


def load_listings(path: Path | None = None) -> list[Listing]:
    path = path or Path(os.environ.get("LISTINGS_PATH", DEFAULT_DATA_PATH))
    with open(path, encoding="utf-8") as f:
        return parse_listings(json.load(f))
