import { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/api";

const NAV_ITEMS = [
  { to: "/", label: "Risk overview" },
  { to: "/escalations", label: "Escalations" },
  { to: "/alerts", label: "Alerts" },
  { to: "/suppliers", label: "Suppliers" },
  { to: "/assistant", label: "Assistant" },
  { to: "/agent-logs", label: "Agent logs" },
];

function navLinkClass(isActive: boolean) {
  return [
    "block rounded-md px-3 py-2 text-sm font-medium transition-colors",
    isActive
      ? "bg-slate-900 text-white dark:bg-slate-100 dark:text-slate-900"
      : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800",
  ].join(" ");
}

export function Layout() {
  const queryClient = useQueryClient();
  const [seeded, setSeeded] = useState(false);

  const seedMutation = useMutation({
    mutationFn: api.seed,
    onSuccess: () => {
      setSeeded(true);
      queryClient.invalidateQueries();
      setTimeout(() => setSeeded(false), 2000);
    },
  });

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      <div className="mx-auto flex max-w-6xl">
        <aside className="sticky top-0 flex h-screen w-56 shrink-0 flex-col gap-6 border-r border-slate-200 p-4 dark:border-slate-800">
          <div>
            <h1 className="text-lg font-semibold">OpsInsight</h1>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Manager assistant
            </p>
          </div>

          <nav className="flex flex-col gap-1">
            {NAV_ITEMS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) => navLinkClass(isActive)}
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          <div className="mt-auto">
            <button
              onClick={() => seedMutation.mutate()}
              disabled={seedMutation.isPending}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-100 disabled:opacity-50 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
            >
              {seedMutation.isPending ? "Seeding…" : seeded ? "Seeded" : "Reset demo data"}
            </button>
          </div>
        </aside>

        <main className="min-w-0 flex-1 p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
