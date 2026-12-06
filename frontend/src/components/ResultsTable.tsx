import type { SearchResultItem } from "../types";

const usd = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });

export default function ResultsTable({ items }: { items: SearchResultItem[] }) {
  return (
    <table style={{ width: "100%", borderCollapse: "collapse" }} cellPadding={6}>
      <thead>
        <tr style={{ textAlign: "left", borderBottom: "2px solid #ccc" }}>
          <th>Address</th>
          <th>City</th>
          <th>Price</th>
          <th>Beds</th>
          <th>Listed</th>
          <th>Status</th>
          <th>Score</th>
        </tr>
      </thead>
      <tbody>
        {items.map((item) => (
          <tr key={item.key} style={{ borderBottom: "1px solid #eee" }}>
            <td>{item.address}</td>
            <td>
              {item.city}, {item.state}
            </td>
            <td>{usd.format(item.price)}</td>
            <td>{item.bedrooms}</td>
            <td>{item.listedDate}</td>
            <td>{item.status}</td>
            <td
              title={`budget: ${item.scoreBreakdown.budget ?? "n/a"}, recency: ${item.scoreBreakdown.recency}`}
            >
              {item.score.toFixed(2)}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
