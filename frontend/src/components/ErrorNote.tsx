import { useState } from "react";

const PREVIEW_LENGTH = 90;

export function ErrorNote({ label, message }: { label: string; message: string }) {
  const [expanded, setExpanded] = useState(false);
  const isLong = message.length > PREVIEW_LENGTH;
  const preview = isLong ? `${message.slice(0, PREVIEW_LENGTH)}…` : message;

  return (
    <div className="mt-2 rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-xs dark:border-amber-900 dark:bg-amber-950">
      <p className="font-medium text-amber-800 dark:text-amber-200">{label}</p>
      <p className="mt-1 font-mono text-amber-700 dark:text-amber-300">
        {expanded ? message : preview}
      </p>
      {isLong && (
        <button
          onClick={() => setExpanded((prev) => !prev)}
          className="mt-1 text-amber-600 hover:underline dark:text-amber-400"
        >
          {expanded ? "Show less" : "Show full error"}
        </button>
      )}
    </div>
  );
}
