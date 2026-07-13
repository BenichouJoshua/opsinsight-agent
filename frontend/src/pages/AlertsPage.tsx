import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/api";

export function AlertsPage() {
  const queryClient = useQueryClient();

  const { data, isLoading, error } = useQuery({
    queryKey: ["alerts"],
    queryFn: api.alerts,
  });

  const ackMutation = useMutation({
    mutationFn: (alertCode: string) => api.acknowledgeAlert(alertCode),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["alerts"] }),
  });

  if (isLoading) return <p className="text-slate-500">Loading…</p>;
  if (error) return <p className="text-red-600">Failed to load: {String(error)}</p>;

  return (
    <div>
      <h2 className="mb-1 text-xl font-semibold">Alerts</h2>
      <p className="mb-6 text-sm text-slate-500 dark:text-slate-400">
        {data?.count} open alerts
      </p>

      <ul className="space-y-3">
        {data?.alerts.map((alert) => (
          <li
            key={alert.alert_code}
            className="rounded-lg border border-slate-200 p-4 dark:border-slate-800"
          >
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-medium">{alert.alert_code}</span>
                  <span className="rounded-full bg-red-100 px-2 py-0.5 text-xs font-medium text-red-800 dark:bg-red-950 dark:text-red-200">
                    {alert.risk_level}
                  </span>
                </div>
                <p className="mt-1 text-sm font-medium">{alert.title}</p>
                <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
                  {alert.message}
                </p>
              </div>
              <button
                onClick={() => ackMutation.mutate(alert.alert_code)}
                disabled={ackMutation.isPending}
                className="shrink-0 rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium hover:bg-slate-100 disabled:opacity-50 dark:border-slate-700 dark:hover:bg-slate-800"
              >
                Acknowledge
              </button>
            </div>
          </li>
        ))}
      </ul>

      {data?.alerts.length === 0 && (
        <p className="text-sm text-slate-500">No open alerts.</p>
      )}
    </div>
  );
}
