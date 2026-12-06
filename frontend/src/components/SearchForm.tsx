import type { FormEvent } from "react";
import type { SearchFilters } from "../types";

interface Props {
  filters: SearchFilters;
  onChange: (filters: SearchFilters) => void;
  onSubmit: () => void;
  disabled: boolean;
}

const FIELDS: { name: keyof SearchFilters; label: string; type: "number" | "text" }[] = [
  { name: "minPrice", label: "Min price", type: "number" },
  { name: "maxPrice", label: "Max price", type: "number" },
  { name: "minBedrooms", label: "Min bedrooms", type: "number" },
  { name: "city", label: "City", type: "text" },
  { name: "keyword", label: "Keyword", type: "text" },
  { name: "targetBudget", label: "Target budget", type: "number" },
  { name: "pageSize", label: "Page size", type: "number" },
];

export default function SearchForm({ filters, onChange, onSubmit, disabled }: Props) {
  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    onSubmit();
  }

  return (
    <form onSubmit={handleSubmit} style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 8 }}>
      {FIELDS.map((field) => (
        <label key={field.name} style={{ display: "flex", flexDirection: "column", fontSize: 14 }}>
          {field.label}
          <input
            name={field.name}
            type={field.type}
            value={filters[field.name]}
            onChange={(e) => onChange({ ...filters, [field.name]: e.target.value })}
          />
        </label>
      ))}
      <button type="submit" disabled={disabled} style={{ alignSelf: "end" }}>
        Search
      </button>
    </form>
  );
}
