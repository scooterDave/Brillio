"""Data shapes shared by the core logic and the API layer.

Fields are snake_case in Python and camelCase on the wire (JSON and query
strings) via the `to_camel` alias generator, so `min_price` is sent as `minPrice`.
"""

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic.alias_generators import to_camel

MAX_PAGE_SIZE = 100
DEFAULT_PAGE_SIZE = 10


class CamelModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class Listing(CamelModel):
    id: str
    source: str
    address: str
    city: str
    state: str
    zip: str
    price: float = Field(ge=0)
    bedrooms: int = Field(ge=0)
    bathrooms: float = Field(ge=0)
    sqft: int = Field(ge=0)
    latitude: float
    longitude: float
    listed_date: date
    status: Literal["active", "pending", "sold"]
    description: str = ""

    @property
    def key(self) -> str:
        # `id` is only unique within a feed, so the feed name is part of the key.
        return f"{self.source}:{self.id}"


class SearchParams(CamelModel):
    # extra="forbid" turns a typo like `?minprice=` into an error instead of a silently ignored filter.
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")

    min_price: Optional[float] = Field(default=None, ge=0)
    max_price: Optional[float] = Field(default=None, ge=0)
    min_bedrooms: Optional[int] = Field(default=None, ge=0)
    city: Optional[str] = Field(default=None, max_length=100)
    keyword: Optional[str] = Field(default=None, max_length=200)
    target_budget: Optional[float] = Field(default=None, gt=0)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE)

    @model_validator(mode="after")
    def check_price_range(self) -> "SearchParams":
        if self.min_price is not None and self.max_price is not None and self.min_price > self.max_price:
            raise ValueError("minPrice must be less than or equal to maxPrice")
        return self


class ScoreBreakdown(CamelModel):
    budget: Optional[float]
    recency: float


class SearchResultItem(CamelModel):
    key: str
    id: str
    source: str
    address: str
    city: str
    state: str
    price: float
    bedrooms: int
    bathrooms: float
    listed_date: date
    status: str
    score: float
    score_breakdown: ScoreBreakdown


class SearchResponse(CamelModel):
    items: list[SearchResultItem]
    page: int
    page_size: int
    total: int
    total_pages: int
    message: Optional[str] = None
