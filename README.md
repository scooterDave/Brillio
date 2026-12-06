# Listing Search Service

A small full-stack search app for property listings: a **Python (FastAPI)** API and a **React + TypeScript (Vite)** UI.
You can filter by price, bedrooms, city, and keyword, rank by closeness to a target budget and how recently a
listing went up, and page through the results.

> **Data note:** `data/sample_listings.json` is **placeholder data** I created to match the handout's schema
> because the real file wasn't included. Drop the real file in at the same path. The loader accepts a bare JSON
> array or `{"listings": [...]}`. Some test counts in `backend/tests/test_api.py` (for example `total == 12`) are
> tied to the placeholder data and would need updating.

## Running it

Prerequisites: Python 3.11+ and Node 18+.

```bash
# 1. Backend (http://localhost:8000, interactive docs at /docs)
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 2. Frontend (http://localhost:5173), in a second terminal
cd frontend
npm install
npm run dev

# 3. Tests
cd backend && pytest
```

The Vite dev server proxies `/api` to port 8000, so the browser only talks to one origin and no CORS setup is needed.

## API

`GET /api/listings/search`

| Param | Type | Rules |
|---|---|---|
| `minPrice`, `maxPrice` | number | ≥ 0; `minPrice` ≤ `maxPrice` |
| `minBedrooms` | integer | ≥ 0 |
| `city` | string | case/whitespace-insensitive exact match; must exist in the data |
| `keyword` | string | every word must appear in `description` (case-insensitive) |
| `targetBudget` | number | > 0; turns on budget scoring |
| `page` | integer | ≥ 1, default 1 |
| `pageSize` | integer | 1–100, default 10 |

Success (200):

```json
{ "items": [{ "key": "MLS_A:1001", "address": "12 Oak St", "price": 450000, "bedrooms": 3,
              "score": 97.33, "scoreBreakdown": { "budget": 1.0, "recency": 0.9111 }, "...": "..." }],
  "page": 1, "pageSize": 10, "total": 12, "totalPages": 2, "message": null }
```

Errors (400) all share one shape so the UI can render them generically:

```json
{ "error": { "code": "INVALID_FILTER", "message": "One or more search parameters are invalid.",
             "details": [{ "field": "pageSize", "issue": "Input should be greater than or equal to 1" }] } }
```

| Situation | Response |
|---|---|
| `minPrice > maxPrice`, `pageSize <= 0`, negative numbers, non-numbers | 400 `INVALID_FILTER` with per-field details |
| Misspelled/unknown parameter (e.g. `minprice`) | 400 `INVALID_FILTER` (so a typo isn't silently ignored) |
| `city` that doesn't exist in the data | 400 `UNKNOWN_CITY`, with the list of known cities |
| Valid filters that simply match nothing | 200, empty `items`, `total: 0`, and a `message` |
| `page` past the last page | 400 `PAGE_OUT_OF_RANGE` |

## Scoring approach

```
budget_score  = max(0, 1 - |price - targetBudget| / targetBudget)    # 1.0 at budget, 0 at ±100%
recency_score = max(0, 1 - days_since_listed / 180)                  # 1.0 today, 0 at 180+ days
score         = 100 * (0.7 * budget_score + 0.3 * recency_score)     # 0–100
```

- **Why these two parts:** the handout asks for budget and recency. Each part is scaled to 0–1 so the weights
  mean what they say: 70% budget fit, 30% freshness.
- **Why budget gets more weight:** a buyer with a budget cares most about whether they can afford the place.
  Recency acts as a tie-breaker among similarly priced homes.
- **Why linear:** it's easy to explain and check by hand. For example, a $400k home against a $500k budget
  listed 90 days ago scores `0.7 × 0.8 + 0.3 × 0.5 = 0.71` → **71.0**, and that exact case is a unit test.
  An exponential decay would also be reasonable, but it's harder to reason about in a demo.
- **Symmetric budget distance:** being $100k over budget counts the same as $100k under. Over budget is arguably
  worse, which is a possible refinement (see trade-offs).
- **No targetBudget:** the score is recency only (still 0–100), so results are still ranked.
- **Ties:** sorted by score, then newest, then cheapest, then `source:id`. This order is fully deterministic,
  so the same query always paginates the same way. Scores are rounded to 2 decimals *before* sorting, so two
  listings that look tied in the UI really are tied and the tie-break rules decide their order.
- All weights and the 180-day window are named constants in `backend/app/scoring.py`. The response includes
  `scoreBreakdown` so the score is transparent; hover a score in the UI to see it.

## Design

```
backend/app/
  models.py      Pydantic shapes + input validation rules (SearchParams)
  repository.py  load JSON, skip invalid/duplicate rows, normalize city
  filters.py     one small predicate per filter
  scoring.py     budget/recency scoring + tie-break sort key
  pagination.py  slice a page; out-of-range error
  search.py      pipeline: city check → filter → score → sort → paginate
  main.py        FastAPI routes + translate exceptions into the JSON error shape
frontend/src/
  api.ts         fetch wrapper; turns error bodies into ApiError
  App.tsx        state: filters, loading, error, result
  components/    SearchForm, ResultsTable, Pager
```

The core logic (`filters`, `scoring`, `pagination`, `search`) is plain Python functions with no web framework
inside. They're easy to unit test, and new requirements usually mean adding a function rather than rewriting one.
`today` is passed in rather than read inside the scorer, so tests are deterministic.

## Assumptions

- **Listing identity is `source:id`.** The handout says `id` is only unique per source. Two feeds can both send
  id `1001`, and both are kept. An exact repeat of the same `source:id` in a file is skipped with a warning.
- **Cross-feed duplicates are not merged.** The same house could appear in MLS_A and MLS_B. I don't dedupe,
  because matching on free-text addresses is error-prone and the handout doesn't ask for it.
- **City matching** ignores case and extra whitespace (`"austin "` = `"Austin"`) but doesn't resolve aliases
  (`"NYC"` ≠ `"New York"`). The state is not part of the match.
- **A city that isn't in the data is treated as invalid input (400), not "no results".** The handout lists "a
  city with no matches" as invalid input. Returning the known cities helps the user fix a typo. Valid
  filters that match nothing still return 200 with a message.
- **All statuses (`active`, `pending`, `sold`) are returned.** The handout doesn't say to hide sold listings.
  Status is shown in the UI.
- **Keyword** is a case-insensitive substring match where every word must appear (`"pool garage"` needs both).
  Substring means `"pool"` also matches `"whirlpool"`.
- **Invalid records in the feed are skipped and logged** rather than crashing startup.
- **Price filters are inclusive** (`minPrice=300000` includes $300,000).

## Trade-offs and what I'd do next

- **In-memory data:** fine for a dozen listings. For real volume I'd use a database or a search engine
  (Postgres or Elasticsearch/OpenSearch) and push filtering, sorting, and paging into the query.
- **Offset pagination:** simple, and fine for static data. With live feeds changing underneath, cursor-based
  pagination avoids skipped or repeated rows.
- **Scoring refinements:** penalize over-budget more than under-budget, weight keyword matches, and add
  price per sqft.
- **Data quality:** normalize addresses and city aliases, and dedupe cross-feed listings using normalized
  address + zip + lat/long proximity.
- **Frontend:** keep filters in the URL so searches are shareable, and add component tests. Styling is
  intentionally minimal.

## Tests

`cd backend && pytest` runs 52 tests:

- `test_filters.py`: each filter, combined filters, case/whitespace handling, and no matches.
- `test_scoring.py`: budget and recency math, boundaries, future dates, a worked example, and tie-break order.
- `test_pagination.py`: first page, last partial page, exact multiple, past-the-end, empty results.
- `test_validation.py`: every invalid-input rule, plus the loader skipping bad and duplicate rows.
- `test_api.py`: HTTP-level checks of response shape, sorting, error codes, and pagination boundaries.
