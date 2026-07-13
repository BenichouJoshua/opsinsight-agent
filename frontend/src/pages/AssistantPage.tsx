import { useEffect, useRef, useState } from "react";
import { useMutation } from "@tanstack/react-query";
import ReactMarkdown from "react-markdown";
import { api } from "../lib/api";
import { useChat } from "../lib/ChatContext";
import { ErrorNote } from "../components/ErrorNote";

const SUGGESTIONS = [
  "Which deliveries are at risk?",
  "Why is D-102 at risk?",
  "Should D-102 be escalated given the account it ships to?",
  "Which strategic or at-risk accounts have a delivery at risk?",
];

export function AssistantPage() {
  const [input, setInput] = useState("");
  const { turns, addTurn } = useChat();
  const bottomRef = useRef<HTMLDivElement>(null);

  const chatMutation = useMutation({
    mutationFn: (message: string) => api.agentChat(message),
    onSuccess: (response, message) => {
      addTurn({ message, response });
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
      <p className="mb-4 text-sm text-slate-500 dark:text-slate-400">
        LLM tool-calling agent — every answer shows which tool was used and whether the AI
        actually ran.
      </p>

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
          <div key={index} className="space-y-2">
            <div className="ml-auto max-w-[80%] rounded-lg bg-slate-900 px-3 py-2 text-sm text-white dark:bg-slate-100 dark:text-slate-900">
              {turn.message}
            </div>
            <div className="max-w-[85%] rounded-lg border border-slate-200 px-3 py-2 text-sm dark:border-slate-800">
              <div className="mb-2 flex flex-wrap items-center gap-2">
                <span
                  className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
                    turn.response.llm_used
                      ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-200"
                      : "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-200"
                  }`}
                >
                  {turn.response.llm_used ? "AI" : "deterministic fallback"}
                </span>
                {turn.response.selected_tool && (
                  <span className="text-xs text-slate-400">
                    tool: {turn.response.selected_tool}
                  </span>
                )}
              </div>
              <div className="prose-sm max-w-none [&_ol]:list-decimal [&_ol]:pl-5 [&_p]:mb-2 [&_ul]:list-disc [&_ul]:pl-5">
                <ReactMarkdown>{turn.response.answer}</ReactMarkdown>
              </div>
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
            </div>
          </div>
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
