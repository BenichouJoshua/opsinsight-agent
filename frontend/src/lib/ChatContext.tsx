import { createContext, useContext, useState, type ReactNode } from "react";
import type { AgentChatResponse, AgentChatV2Response } from "./types";

export type ChatTurn =
  | { mode: "v1"; message: string; response: AgentChatResponse }
  | { mode: "v2"; message: string; response: AgentChatV2Response };

interface ChatContextValue {
  turns: ChatTurn[];
  addTurn: (turn: ChatTurn) => void;
}

const ChatContext = createContext<ChatContextValue | null>(null);

export function ChatProvider({ children }: { children: ReactNode }) {
  const [turns, setTurns] = useState<ChatTurn[]>([]);

  function addTurn(turn: ChatTurn) {
    setTurns((prev) => [...prev, turn]);
  }

  return <ChatContext.Provider value={{ turns, addTurn }}>{children}</ChatContext.Provider>;
}

export function useChat() {
  const context = useContext(ChatContext);
  if (!context) throw new Error("useChat must be used within a ChatProvider");
  return context;
}
