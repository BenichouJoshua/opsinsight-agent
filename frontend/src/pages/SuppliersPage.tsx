import { useQuery } from "@tanstack/react-query";
import { api } from "../lib/api";

const SEVERITY_STYLES: Record<string, string> = {
  HIGH: "bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-200",
  MEDIUM: "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-200",
  LOW: "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-200",
};

export function SuppliersPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["supplier-updates"],
    queryFn: () => api.supplierUpdates(),
  });

  if (isLoading) return <p className="text-slate-500">Loading…</p>;
  if (error) return <p className="text-red-600">Failed to load: {String(error)}</p>;

  return (
    <div>
      <h2 className="mb-1 text-xl font-semibold">Supplier updates</h2>
      <p className="mb-6 text-sm text-slate-500 dark:text-slate-400">
        {data?.count} recent updates
      </p>

      <ul className="space-y-3">
        {data?.updates.map((update, index) => (
          <li
            key={index}
            className="rounded-lg border border-slate-200 p-4 dark:border-slate-800"
          >
            <div className="flex items-center gap-2">
              <span className="font-medium">
                {update.supplier_name} ({update.supplier_code})
              </span>
              <span
                className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                  SEVERITY_STYLES[update.severity] ?? SEVERITY_STYLES.LOW
                }`}
              >
                {update.severity}
              </span>
              <span className="text-xs text-slate-400">
                reliability {update.reliability_score}
              </span>
            </div>
            <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">
              {update.message}
            </p>
            <p className="mt-1 text-xs text-slate-400">{update.update_date}</p>
          </li>
        ))}
      </ul>
    </div>
  );
}
