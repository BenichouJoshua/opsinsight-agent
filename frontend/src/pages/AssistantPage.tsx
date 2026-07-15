import { useEffect, useRef, useState } from "react";
import { useMutation } from "@tanstack/react-query";
import ReactMarkdown from "react-markdown";
import { api } from "../lib/api";
import { useChat, type ChatTurn } from "../lib/ChatContext";
import { ErrorNote } from "../components/ErrorNote";

const SUGGESTIONS = [
  "Which deliveries are at risk?",
  "Why is D-102 at risk?",
  "Should D-102 be escalated given the account it ships to?",
  "Which strategic or at-risk accounts have a delivery at risk?",
];

type Mode = "v1" | "v2";

function AiBadge({ llmUsed }: { llmUsed: boolean }) {
  return (
    <span
      className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
        llmUsed
          ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-200"
          : "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-200"
      }`}
    >
      {llmUsed ? "AI" : "deterministic fallback"}
    </span>
  );
}

function TurnAnswer({ answer }: { answer: string }) {
  return (
    <div className="prose-sm max-w-none [&_ol]:list-decimal [&_ol]:pl-5 [&_p]:mb-2 [&_ul]:list-disc [&_ul]:pl-5">
      <ReactMarkdown>{answer}</ReactMarkdown>
    </div>
  );
}

function TurnBubble({ turn }: { turn: ChatTurn }) {
  return (
    <div className="space-y-2">
      <div className="ml-auto max-w-[80%] rounded-lg bg-slate-900 px-3 py-2 text-sm text-white dark:bg-slate-100 dark:text-slate-900">
        {turn.message}
      </div>
      <div className="max-w-[85%] rounded-lg border border-slate-200 px-3 py-2 text-sm dark:border-slate-800">
        {turn.mode === "v2" ? (
          <>
            <div className="mb-2 flex flex-wrap items-center gap-2">
              <AiBadge llmUsed={turn.response.llm_used} />
              <span className="text-xs text-slate-400">multi-step</span>
            </div>
            {turn.response.tool_chain.length > 0 && (
              <div className="mb-2">
                <p className="mb-1 text-xs font-medium text-slate-400">
                  tool chain ({turn.response.tool_chain.length})
                </p>
                <ol className="space-y-1">
                  {turn.response.tool_chain.map((step, i) => (
                    <li key={i} className="flex items-baseline gap-2 text-xs">
                      <span className="text-slate-400">{i + 1}.</span>
                      <code className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[11px] text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                        {step.tool}
                      </code>
                      {Object.keys(step.arguments).length > 0 && (
                        <span className="text-slate-400">
                          {JSON.stringify(step.arguments)}
                        </span>
                      )}
                    </li>
                  ))}
                </ol>
              </div>
            )}
            <TurnAnswer answer={turn.response.answer} />
            {turn.response.llm_error && (
              <ErrorNote
                label="The agent could not run (AI call failed)"
                message={turn.response.llm_error}
              />
            )}
          </>
        ) : (
          <>
            <div className="mb-2 flex flex-wrap items-center gap-2">
              <AiBadge llmUsed={turn.response.llm_used} />
              {turn.response.selected_tool && (
                <span className="text-xs text-slate-400">
                  tool: {turn.response.selected_tool}
                </span>
              )}
            </div>
            <TurnAnswer answer={turn.response.answer} />
            {(!turn.response.llm_used || turn.response.answer_error) &&
              turn.response.sources.length > 0 && (
                <p className="mt-2 text-xs text-slate-400">
                  Sources: {turn.response.sources.join(", ")}
                </p>
              )}
            {turn.response.llm_error && (
              <ErrorNote
                label="Tool selection fell back to deterministic matching (AI call failed)"
                message={turn.response.llm_error}
              />
            )}
            {turn.response.answer_error && (
              <ErrorNote
                label="Answer formatting fell back to the raw result (AI call failed)"
                message={turn.response.answer_error}
              />
            )}
          </>
        )}
      </div>
    </div>
  );
}

export function AssistantPage() {
  const [input, setInput] = useState("");
  const [mode, setMode] = useState<Mode>("v2");
  const { turns, addTurn } = useChat();
  const bottomRef = useRef<HTMLDivElement>(null);

  const chatMutation = useMutation({
    mutationFn: async (message: string): Promise<ChatTurn> => {
      if (mode === "v2") {
        const response = await api.agentChatV2(message);
        return { mode: "v2", message, response };
      }
      const response = await api.agentChat(message);
      return { mode: "v1", message, response };
    },
    onSuccess: (turn) => {
      addTurn(turn);
      setInput("");
    },
  });

  function send(message: string) {
    if (!message.trim() || chatMutation.isPending) return;
    chatMutation.mutate(message);
  }

  // Jump to the latest message whenever the conversation changes, and when
  // returning to this page, so the user never has to scroll manually.
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ block: "end" });
  }, [turns.length, chatMutation.isPending]);

  return (
    <div className="mx-auto flex h-[calc(100vh-3rem)] max-w-3xl flex-col">
      <h2 className="mb-1 text-xl font-semibold">Assistant</h2>
      <p className="mb-3 text-sm text-slate-500 dark:text-slate-400">
        LLM tool-calling agent — every answer shows which tool(s) were used and whether the
        AI actually ran.
      </p>

      <div className="mb-4 inline-flex w-fit rounded-md border border-slate-300 p-0.5 text-xs dark:border-slate-700">
        {(["v2", "v1"] as Mode[]).map((option) => (
          <button
            key={option}
            onClick={() => setMode(option)}
            className={`rounded px-3 py-1 font-medium ${
              mode === option
                ? "bg-slate-900 text-white dark:bg-slate-100 dark:text-slate-900"
                : "text-slate-500 dark:text-slate-400"
            }`}
          >
            {option === "v2" ? "Multi-step (LangGraph)" : "Single-call"}
          </button>
        ))}
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto pr-1">
        {turns.length === 0 && (
          <div className="flex flex-wrap gap-2">
            {SUGGESTIONS.map((suggestion) => (
              <button
                key={suggestion}
                onClick={() => send(suggestion)}
                className="rounded-full border border-slate-300 px-3 py-1.5 text-sm text-slate-600 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
              >
                {suggestion}
              </button>
            ))}
          </div>
        )}

        {turns.map((turn, index) => (
          <TurnBubble key={index} turn={turn} />
        ))}

        {chatMutation.isPending && <p className="text-sm text-slate-400">Thinking…</p>}
        {chatMutation.isError && (
          <p className="text-sm text-red-600">{String(chatMutation.error)}</p>
        )}
        <div ref={bottomRef} />
      </div>

      <form
        onSubmit={(event) => {
          event.preventDefault();
          send(input);
        }}
        className="mt-4 flex gap-2"
      >
        <input
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder="Ask about a delivery, a supplier, or an escalation…"
          className="flex-1 rounded-md border border-slate-300 px-3 py-2 text-sm outline-none focus:border-slate-500 dark:border-slate-700 dark:bg-slate-900"
        />
        <button
          type="submit"
          disabled={chatMutation.isPending}
          className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-50 dark:bg-slate-100 dark:text-slate-900"
        >
          Send
        </button>
      </form>
    </div>
  );
}
