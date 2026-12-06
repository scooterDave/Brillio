"""HTTP layer. Kept thin: parse the request, call `search`, translate errors to JSON."""

from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated

from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic.alias_generators import to_camel

from .models import SearchParams, SearchResponse
from .pagination import PageOutOfRangeError
from .repository import load_listings
from .search import UnknownCityError, search


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.listings = load_listings()
    yield


app = FastAPI(title="Listing Search Service", lifespan=lifespan)


def error_response(status: int, code: str, message: str, details: list | None = None) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={"error": {"code": code, "message": message, "details": details or []}},
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    details = []
    for err in exc.errors():
        # loc looks like ("query", "min_price"); a cross-field rule has no field name.
        field = to_camel(str(err["loc"][-1])) if len(err["loc"]) > 1 else None
        message = err["msg"].removeprefix("Value error, ")
        details.append({"field": field, "issue": message})
    return error_response(400, "INVALID_FILTER", "One or more search parameters are invalid.", details)


@app.exception_handler(UnknownCityError)
async def handle_unknown_city(request: Request, exc: UnknownCityError) -> JSONResponse:
    return error_response(
        400,
        "UNKNOWN_CITY",
        f"No listings exist in city '{exc.city}'.",
        [{"field": "city", "issue": "unknown city", "knownCities": exc.known_cities}],
    )


@app.exception_handler(PageOutOfRangeError)
async def handle_page_out_of_range(request: Request, exc: PageOutOfRangeError) -> JSONResponse:
    return error_response(400, "PAGE_OUT_OF_RANGE", str(exc), [{"field": "page", "issue": str(exc)}])


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/listings/search", response_model=SearchResponse, response_model_by_alias=True)
def search_listings(request: Request, params: Annotated[SearchParams, Query()]) -> SearchResponse:
    return search(request.app.state.listings, params, today=date.today())
