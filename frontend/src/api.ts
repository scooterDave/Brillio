import type { ApiErrorBody, SearchFilters, SearchResponse } from "./types";

export class ApiError extends Error {
  constructor(public body: ApiErrorBody["error"]) {
    super(body.message);
  }
}

export async function searchListings(filters: SearchFilters, page: number): Promise<SearchResponse> {
  const params = new URLSearchParams({ page: String(page) });
  // Empty inputs are left out so the backend treats them as "no filter".
  for (const [name, value] of Object.entries(filters)) {
    if (value.trim() !== "") params.set(name, value.trim());
  }

  let res: Response;
  try {
    res = await fetch(`/api/listings/search?${params}`);
  } catch {
    throw new ApiError({ code: "NETWORK", message: "Could not reach the server. Is the backend running?", details: [] });
  }

  const body = await res.json().catch(() => null);
  if (!res.ok) {
    throw new ApiError(body?.error ?? { code: `HTTP_${res.status}`, message: `Request failed (${res.status})`, details: [] });
  }
  return body as SearchResponse;
}
