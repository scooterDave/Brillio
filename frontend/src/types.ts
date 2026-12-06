export interface SearchFilters {
  minPrice: string;
  maxPrice: string;
  minBedrooms: string;
  city: string;
  keyword: string;
  targetBudget: string;
  pageSize: string;
}

export interface SearchResultItem {
  key: string;
  id: string;
  source: string;
  address: string;
  city: string;
  state: string;
  price: number;
  bedrooms: number;
  bathrooms: number;
  listedDate: string;
  status: string;
  score: number;
  scoreBreakdown: { budget: number | null; recency: number };
}

export interface SearchResponse {
  items: SearchResultItem[];
  page: number;
  pageSize: number;
  total: number;
  totalPages: number;
  message?: string | null;
}

export interface ApiErrorBody {
  error: {
    code: string;
    message: string;
    details: { field: string | null; issue: string; knownCities?: string[] }[];
  };
}
