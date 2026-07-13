import { useQuery } from "@tanstack/react-query";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../lib/api";
import { AccountBadge, RiskBadge } from "../components/RiskBadge";

export function DeliveryDetailPage() {
  const { deliveryCode } = useParams<{ deliveryCode: string }>();
  const navigate = useNavigate();

  const { data, isLoading, error } = useQuery({
    queryKey: ["delivery-briefing", deliveryCode],
    queryFn: () => api.deliveryBriefing(deliveryCode!),
    enabled: Boolean(deliveryCode),
  });

  if (isLoading) return <p className="text-slate-500">Loading…</p>;
  if (error) return <p className="text-red-600">Failed to load: {String(error)}</p>;
  if (!data) return null;

  const { data: risk, customer, escalate } = data;

  return (
    <div className="max-w-3xl">
      <button
        onClick={() => navigate(-1)}
        className="text-sm text-slate-500 hover:underline dark:text-slate-400"
      >
        &larr; Back
      </button>

      <div className="mt-3 flex items-center gap-3">
        <h2 className="text-xl font-semibold">{deliveryCode}</h2>
        <RiskBadge level={risk.risk_level} />
        {escalate && (
          <span className="inline-flex rounded-full bg-red-600 px-2.5 py-0.5 text-xs font-semibold text-white">
            Escalate
          </span>
        )}
      </div>
      <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
        {risk.project_name} — delivery date {risk.delivery_date}
      </p>

      {customer && (
        <div className="mt-4 rounded-lg border border-slate-200 p-4 dark:border-slate-800">
          <h3 className="text-sm font-semibold text-slate-500 dark:text-slate-400">
            Customer account
          </h3>
          <div className="mt-2 flex items-center gap-2">
            <span className="font-medium">{customer.customer_name}</span>
            <AccountBadge status={customer.account_status} />
          </div>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Owner: {customer.account_owner}
          </p>
        </div>
      )}

      {risk.risks && risk.risks.length > 0 && (
        <div className="mt-4">
          <h3 className="mb-2 text-sm font-semibold text-slate-500 dark:text-slate-400">
            Risk reasons
          </h3>
          <ul className="space-y-2">
            {risk.risks.map((item, index) => (
              <li
                key={index}
                className="rounded-md border border-slate-200 p-3 text-sm dark:border-slate-800"
              >
                <div className="mb-1 flex items-center gap-2">
                  <RiskBadge level={item.level} />
                  <span className="text-xs text-slate-400">{item.source}</span>
                </div>
                {item.reason}
              </li>
            ))}
          </ul>
        </div>
      )}

      {risk.recommended_actions.length > 0 && (
        <div className="mt-4">
          <h3 className="mb-2 text-sm font-semibold text-slate-500 dark:text-slate-400">
            Recommended actions
          </h3>
          <ul className="list-inside list-disc space-y-1 text-sm">
            {risk.recommended_actions.map((action, index) => (
              <li key={index}>{action}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="mt-6 rounded-md bg-slate-100 p-3 text-sm whitespace-pre-line dark:bg-slate-900">
        {data.answer}
      </div>

      <p className="mt-3 text-xs text-slate-400">Sources: {data.sources.join(", ")}</p>
    </div>
  );
}
