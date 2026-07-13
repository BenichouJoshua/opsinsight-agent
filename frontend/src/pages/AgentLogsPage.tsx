import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "../lib/api";
import type { AgentToolCall } from "../lib/types";
import { ErrorNote } from "../components/ErrorNote";

function formatArguments(args: Record<string, unknown>): string {
  const entries = Object.entries(args);
  if (entries.length === 0) return "(none)";
  return entries.map(([key, value]) => `${key}: ${JSON.stringify(value)}`).join("  •  ");
}

function LogRow({ entry }: { entry: AgentToolCall }) {
  const [expanded, setExpanded] = useState(false);
  const [showRaw, setShowRaw] = useState(false);

  return (
    <li className="rounded-lg border border-slate-200 dark:border-slate-800">
      <button
        onClick={() => setExpanded((prev) => !prev)}
        className="flex w-full flex-wrap items-center gap-2 px-4 py-3 text-left"
      >
        <span className="text-xs text-slate-400">
          {entry.created_at.replace("T", " ")}
        </span>
        <span
          className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
            entry.success
              ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-200"
              : "bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-200"
          }`}
        >
          {entry.success ? "success" : "failed"}
        </span>
        <span
          className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
            entry.llm_used
              ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-200"
              : "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-200"
          }`}
        >
          {entry.llm_used ? "AI" : "fallback"}
        </span>
        <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs font-mono text-slate-600 dark:bg-slate-800 dark:text-slate-300">
          {entry.selected_tool ?? "unknown"}
        </span>
        <span className="min-w-0 flex-1 truncate text-sm text-slate-600 dark:text-slate-300">
          {entry.user_message}
        </span>
        <span className="ml-auto text-xs text-slate-400">{expanded ? "−" : "+"}</span>
      </button>

      {expanded && (
        <div className="space-y-3 border-t border-slate-200 px-4 py-3 text-sm dark:border-slate-800">
          <div>
            <p className="text-xs font-semibold text-slate-400 uppercase">User message</p>
            <p className="mt-1">{entry.user_message}</p>
          </div>

          <div>
            <p className="text-xs font-semibold text-slate-400 uppercase">Arguments</p>
            <p className="mt-1 font-mono text-xs text-slate-600 dark:text-slate-300">
              {formatArguments(entry.tool_arguments)}
            </p>
          </div>

          {entry.error && (
            <div>
              <p className="text-xs font-semibold text-red-500 uppercase">Error</p>
              <p className="mt-1 text-red-600 dark:text-red-400">{entry.error}</p>
            </div>
          )}

          {entry.llm_error && (
            <ErrorNote
              label="LLM failure (fell back to deterministic selection)"
              message={entry.llm_error}
            />
          )}

          {entry.sources.length > 0 && (
            <div>
              <p className="text-xs font-semibold text-slate-400 uppercase">Sources</p>
              <div className="mt-1 flex flex-wrap gap-1">
                {entry.sources.map((source) => (
                  <span
                    key={source}
                    className="rounded-full bg-slate-100 px-2 py-0.5 text-xs text-slate-600 dark:bg-slate-800 dark:text-slate-300"
                  >
                    {source}
                  </span>
                ))}
              </div>
            </div>
          )}

          <div>
            <button
              onClick={() => setShowRaw((prev) => !prev)}
              className="text-xs text-slate-400 hover:underline"
            >
              {showRaw ? "Hide raw tool selection" : "Show raw tool selection"}
            </button>
            {showRaw && (
              <pre className="mt-2 overflow-x-auto rounded-md bg-slate-100 p-3 text-xs dark:bg-slate-900">
                {JSON.stringify(entry.raw_tool_selection, null, 2)}
              </pre>
            )}
          </div>
        </div>
      )}
    </li>
  );
}

export function AgentLogsPage() {
  const { data, isLoading, error, refetch, isFetching } = useQuery({
    queryKey: ["agent-tool-calls"],
    queryFn: () => api.agentToolCalls(20),
  });

  if (isLoading) return <p className="text-slate-500">Loading…</p>;
  if (error) return <p className="text-red-600">Failed to load: {String(error)}</p>;

  return (
    <div>
      <div className="mb-1 flex items-center justify-between">
        <h2 className="text-xl font-semibold">Agent logs</h2>
        <button
          onClick={() => refetch()}
          disabled={isFetching}
          className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium hover:bg-slate-100 disabled:opacity-50 dark:border-slate-700 dark:hover:bg-slate-800"
        >
          {isFetching ? "Refreshing…" : "Refresh"}
        </button>
      </div>
      <p className="mb-6 text-sm text-slate-500 dark:text-slate-400">
        Every tool call the agent made: which tool, which arguments, whether the AI actually
        decided it or the deterministic fallback did, and whether it succeeded.
      </p>

      {data && data.length === 0 ? (
        <p className="text-sm text-slate-500">No agent calls logged yet.</p>
      ) : (
        <ul className="space-y-2">
          {data?.map((entry) => (
            <LogRow key={entry.id} entry={entry} />
          ))}
        </ul>
      )}
    </div>
  );
}
