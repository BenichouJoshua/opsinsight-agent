const STYLES: Record<string, string> = {
  HIGH: "bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-200",
  MEDIUM: "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-200",
  LOW: "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-200",
  UNKNOWN: "bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300",
};

export function RiskBadge({ level }: { level: string }) {
  const style = STYLES[level] ?? STYLES.UNKNOWN;

  return (
    <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${style}`}>
      {level}
    </span>
  );
}

const ACCOUNT_STYLES: Record<string, string> = {
  STRATEGIC: "bg-purple-100 text-purple-800 dark:bg-purple-950 dark:text-purple-200",
  AT_RISK: "bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-200",
  STANDARD: "bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300",
};

export function AccountBadge({ status }: { status: string }) {
  const style = ACCOUNT_STYLES[status] ?? ACCOUNT_STYLES.STANDARD;

  return (
    <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${style}`}>
      {status}
    </span>
  );
}
