import { useState } from "react";
import { ApiError, searchListings } from "./api";
import type { SearchFilters, SearchResponse } from "./types";
import SearchForm from "./components/SearchForm";
import ResultsTable from "./components/ResultsTable";
import Pager from "./components/Pager";

const EMPTY_FILTERS: SearchFilters = {
  minPrice: "",
  maxPrice: "",
  minBedrooms: "",
  city: "",
  keyword: "",
  targetBudget: "",
  pageSize: "5",
};

export default function App() {
  const [filters, setFilters] = useState<SearchFilters>(EMPTY_FILTERS);
  const [result, setResult] = useState<SearchResponse | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const [loading, setLoading] = useState(false);
  // Paging reuses the filters of the last search, not edits the user hasn't submitted yet.
  const [appliedFilters, setAppliedFilters] = useState<SearchFilters>(EMPTY_FILTERS);

  async function runSearch(searchFilters: SearchFilters, page: number) {
    setAppliedFilters(searchFilters);
    setLoading(true);
    setError(null);
    try {
      setResult(await searchListings(searchFilters, page));
    } catch (err) {
      setResult(null);
      setError(err instanceof ApiError ? err : new ApiError({ code: "UNKNOWN", message: String(err), details: [] }));
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{ fontFamily: "sans-serif", maxWidth: 960, margin: "0 auto", padding: 16 }}>
      <h1>Listing Search</h1>
      <SearchForm filters={filters} onChange={setFilters} onSubmit={() => runSearch(filters, 1)} disabled={loading} />

      {loading && <p role="status">Loading…</p>}

      {error && (
        <div role="alert" style={{ color: "#b00020", border: "1px solid #b00020", padding: 8, marginTop: 12 }}>
          <strong>{error.body.message}</strong>
          <ul>
            {error.body.details.map((d, i) => (
              <li key={i}>
                {d.field ? `${d.field}: ` : ""}
                {d.issue}
                {d.knownCities && ` (known cities: ${d.knownCities.join(", ")})`}
              </li>
            ))}
          </ul>
        </div>
      )}

      {result && !loading && (
        <>
          {result.items.length === 0 ? (
            <p>{result.message ?? "No listings found."}</p>
          ) : (
            <>
              <p>
                {result.total} listing(s) found, ranked by relevance.
              </p>
              <ResultsTable items={result.items} />
              <Pager page={result.page} totalPages={result.totalPages} onPageChange={(page) => runSearch(appliedFilters, page)} />
            </>
          )}
        </>
      )}
    </main>
  );
}
