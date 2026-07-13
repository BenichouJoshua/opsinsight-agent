import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { api } from "../lib/api";
import { AccountBadge, RiskBadge } from "../components/RiskBadge";

export function EscalationsPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["escalations"],
    queryFn: () => api.escalations(),
  });

  if (isLoading) return <p className="text-slate-500">Loading…</p>;
  if (error) return <p className="text-red-600">Failed to load: {String(error)}</p>;

  const escalations = data?.data.escalations ?? [];

  return (
    <div>
      <h2 className="mb-1 text-xl font-semibold">Escalations</h2>
      <p className="mb-6 text-sm text-slate-500 dark:text-slate-400">
        Deliveries that need escalation: technical risk crossed with the customer&apos;s
        account status.
      </p>

      {escalations.length === 0 ? (
        <p className="text-sm text-slate-500">Nothing needs escalation right now.</p>
      ) : (
        <ul className="space-y-3">
          {escalations.map((item) => (
            <li
              key={item.delivery_code}
              className="rounded-lg border border-slate-200 p-4 dark:border-slate-800"
            >
              <div className="flex flex-wrap items-center gap-2">
                <Link
                  to={`/deliveries/${item.delivery_code}`}
                  className="font-medium hover:underline"
                >
                  {item.delivery_code}
                </Link>
                <RiskBadge level={item.risk_level} />
                <AccountBadge status={item.account_status} />
              </div>
              <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">
                {item.project_name} — {item.customer_name}
              </p>
            </li>
          ))}
        </ul>
      )}

      {data && <p className="mt-4 text-sm text-slate-500 dark:text-slate-400">{data.answer}</p>}
    </div>
  );
}
