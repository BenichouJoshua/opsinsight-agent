import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import ReactMarkdown from "react-markdown";
import { api } from "../lib/api";
import type { AgentToolCall } from "../lib/types";
import { ErrorNote } from "../components/ErrorNote";

function formatArguments(args: Record<string, unknown>): string {
  // Sort by key so the same tool always shows its arguments in the same order,
  // regardless of the order the LLM happened to emit them in.
  const entries = Object.entries(args).sort(([a], [b]) => a.localeCompare(b));
  if (entries.length === 0) return "(none)";
  return entries.map(([key, value]) => `${key}: ${JSON.stringify(value)}`).join("  •  ");
}

// Group flat rows into turns. v2 steps share a turn_id; v1 rows have none, so
// each one is its own single-step turn. Rows arrive newest-first, which sets the
// turn order; within a turn we sort steps ascending by step_index.
function groupIntoTurns(rows: AgentToolCall[]): AgentToolCall[][] {
  const byKey = new Map<string, AgentToolCall[]>();
  const order: string[] = [];

  for (const row of rows) {
    const key = row.turn_id ?? `single-${row.id}`;
    if (!byKey.has(key)) {
      byKey.set(key, []);
      order.push(key);
    }
    byKey.get(key)!.push(row);
  }

  return order.map((key) =>
    byKey.get(key)!.slice().sort((a, b) => (a.step_index ?? 0) - (b.step_index ?? 0)),
  );
}

function Badge({ tone, children }: { tone: "green" | "red" | "amber" | "indigo" | "slate"; children: string }) {
  const tones = {
    green: "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-200",
    red: "bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-200",
    amber: "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-200",
    indigo: "bg-indigo-100 text-indigo-800 dark:bg-indigo-950 dark:text-indigo-200",
    slate: "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300",
  };
  return (
    <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${tones[tone]}`}>
      {children}
    </span>
  );
}

function StepRow({ entry, index }: { entry: AgentToolCall; index: number }) {
  const [open, setOpen] = useState(false);
  const [showResult, setShowResult] = useState(false);
  const [showRaw, setShowRaw] = useState(false);

  return (
    <li className="rounded-md border border-slate-200 dark:border-slate-800">
      <button
        onClick={() => setOpen((prev) => !prev)}
        className="flex w-full flex-wrap items-center gap-2 px-3 py-2 text-left"
      >
        <span className="text-xs text-slate-400">step {index + 1}</span>
        <Badge tone={entry.success ? "green" : "red"}>{entry.success ? "success" : "failed"}</Badge>
        <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs font-mono text-slate-600 dark:bg-slate-800 dark:text-slate-300">
          {entry.selected_tool ?? "unknown"}
        </span>
        <span className="min-w-0 flex-1 truncate font-mono text-xs text-slate-400">
          {formatArguments(entry.tool_arguments)}
        </span>
        <span className="ml-auto text-xs text-slate-400">{open ? "−" : "+"}</span>
      </button>

      {open && (
        <div className="space-y-3 border-t border-slate-200 px-3 py-3 text-sm dark:border-slate-800">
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

          {entry.tool_result != null && (
            <div>
              <button
                onClick={() => setShowResult((prev) => !prev)}
                className="text-xs text-slate-400 hover:underline"
              >
                {showResult ? "Hide tool result" : "Show tool result"}
              </button>
              {showResult && (
                <pre className="mt-2 overflow-x-auto rounded-md bg-slate-100 p-3 text-xs dark:bg-slate-900">
                  {JSON.stringify(entry.tool_result, null, 2)}
                </pre>
              )}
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

function ExpandableText({
  label,
  text,
  markdown = false,
}: {
  label: string;
  text: string;
  markdown?: boolean;
}) {
  const [expanded, setExpanded] = useState(false);
  const LIMIT = 280;
  const isLong = text.length > LIMIT;
  const shown = !isLong || expanded ? text : `${text.slice(0, LIMIT)}…`;

  return (
    <div>
      <p className="text-xs font-semibold text-slate-400 uppercase">{label}</p>
      {markdown ? (
        <div className="prose-sm mt-1 max-w-none text-sm text-slate-700 [&_ol]:list-decimal [&_ol]:pl-5 [&_p]:mb-2 [&_ul]:list-disc [&_ul]:pl-5 dark:text-slate-200">
          <ReactMarkdown>{shown}</ReactMarkdown>
        </div>
      ) : (
        <p className="mt-1 text-sm break-words whitespace-pre-wrap text-slate-700 dark:text-slate-200">
          {shown}
        </p>
      )}
      {isLong && (
        <button
          onClick={() => setExpanded((prev) => !prev)}
          className="mt-1 text-xs text-slate-400 hover:underline"
        >
          {expanded ? "See less" : "See more"}
        </button>
      )}
    </div>
  );
}

function TurnGroup({ steps }: { steps: AgentToolCall[] }) {
  const [open, setOpen] = useState(false);
  const head = steps[0];
  const isV2 = head.agent_version === "v2";
  const toolSteps = steps.filter((step) => step.selected_tool);
  const allSuccess = steps.every((step) => step.success);
  const toolCountLabel = `${toolSteps.length} tool${toolSteps.length === 1 ? "" : "s"}`;

  return (
    <li className="rounded-lg border border-slate-200 dark:border-slate-800">
      <button
        onClick={() => setOpen((prev) => !prev)}
        className="flex w-full flex-wrap items-center gap-2 px-4 py-3 text-left"
      >
        <span className="text-xs text-slate-400">{head.created_at.replace("T", " ")}</span>
        <Badge tone={allSuccess ? "green" : "red"}>{allSuccess ? "success" : "failed"}</Badge>
        <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs text-slate-500 dark:bg-slate-800 dark:text-slate-400">
          {toolCountLabel}
        </span>
        <span className="min-w-0 flex-1 truncate text-sm text-slate-600 dark:text-slate-300">
          {head.user_message}
        </span>
        <span className="ml-auto text-xs text-slate-400">{open ? "−" : "+"}</span>
      </button>

      {open && (
        <div className="space-y-3 border-t border-slate-200 px-4 py-3 dark:border-slate-800">
          <div className="flex flex-wrap items-center gap-2">
            <Badge tone={isV2 ? "indigo" : "slate"}>{isV2 ? "multi-step" : "single-call"}</Badge>
            <Badge tone={head.llm_used ? "green" : "amber"}>
              {head.llm_used ? "AI" : "deterministic"}
            </Badge>
          </div>

          <ExpandableText label="Prompt" text={head.user_message} />

          {head.llm_error && (
            <ErrorNote
              label="LLM failure (fell back to deterministic selection)"
              message={head.llm_error}
            />
          )}

          {toolSteps.length === 0 ? (
            head.error ? (
              <p className="text-sm text-red-600 dark:text-red-400">{head.error}</p>
            ) : (
              <p className="text-sm text-slate-500 dark:text-slate-400">
                The agent answered without calling any tool.
              </p>
            )
          ) : (
            <ol className="space-y-2">
              {toolSteps.map((step, index) => (
                <StepRow key={step.id} entry={step} index={index} />
              ))}
            </ol>
          )}

          {head.answer && <ExpandableText label="Answer" text={head.answer} markdown />}
        </div>
      )}
    </li>
  );
}

export function AgentLogsPage() {
  const { data, isLoading, error, refetch, isFetching } = useQuery({
    queryKey: ["agent-tool-calls"],
    queryFn: () => api.agentToolCalls(100),
  });

  if (isLoading) return <p className="text-slate-500">Loading…</p>;
  if (error) return <p className="text-red-600">Failed to load: {String(error)}</p>;

  const turns = data ? groupIntoTurns(data) : [];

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
        One line per prompt. Expand a prompt to see the reasoning steps it triggered; expand a step
        to see the arguments and the tool result the LLM saw before deciding what to do next.
      </p>

      {turns.length === 0 ? (
        <p className="text-sm text-slate-500">No agent calls logged yet.</p>
      ) : (
        <ul className="space-y-2">
          {turns.map((steps) => (
            <TurnGroup key={steps[0].turn_id ?? `single-${steps[0].id}`} steps={steps} />
          ))}
        </ul>
      )}
    </div>
  );
}
