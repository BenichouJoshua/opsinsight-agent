import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { api } from "../lib/api";
import { RiskBadge } from "../components/RiskBadge";

export function RisksPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["risks"],
    queryFn: () => api.risks(),
  });

  if (isLoading) return <p className="text-slate-500">Loading risks…</p>;
  if (error) return <p className="text-red-600">Failed to load risks: {String(error)}</p>;

  return (
    <div>
      <h2 className="mb-1 text-xl font-semibold">Delivery risk overview</h2>
      <p className="mb-6 text-sm text-slate-500 dark:text-slate-400">
        {data?.count} deliveries in the next 14 days
      </p>

      <div className="overflow-hidden rounded-lg border border-slate-200 dark:border-slate-800">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-100 text-xs uppercase tracking-wide text-slate-500 dark:bg-slate-900 dark:text-slate-400">
            <tr>
              <th className="px-4 py-3">Delivery</th>
              <th className="px-4 py-3">Project</th>
              <th className="px-4 py-3">Delivery date</th>
              <th className="px-4 py-3">Risk</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
            {data?.risks.map((risk) => (
              <tr key={risk.delivery_code} className="hover:bg-slate-50 dark:hover:bg-slate-900">
                <td className="px-4 py-3">
                  <Link
                    to={`/deliveries/${risk.delivery_code}`}
                    className="font-medium text-slate-900 hover:underline dark:text-slate-100"
                  >
                    {risk.delivery_code}
                  </Link>
                </td>
                <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                  {risk.project_name}
                </td>
                <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                  {risk.delivery_date}
                </td>
                <td className="px-4 py-3">
                  <RiskBadge level={risk.risk_level} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
