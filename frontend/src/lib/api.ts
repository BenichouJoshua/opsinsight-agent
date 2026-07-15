import type {
  AckAlertResponse,
  AgentChatResponse,
  AgentChatV2Response,
  AgentToolCall,
  AlertsListResponse,
  ChatResponse,
  DeliveryBriefing,
  DeliveryRisk,
  EscalationsResponse,
  RisksListResponse,
  SupplierUpdatesResponse,
} from "./types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export const DEMO_TODAY = "2026-07-03";

class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new ApiError(response.status, body.detail ?? response.statusText);
  }

  return response.json() as Promise<T>;
}

export const api = {
  seed: () => request<{ success: boolean; message: string }>("/seed", { method: "POST" }),

  risks: (today: string = DEMO_TODAY, days = 14) =>
    request<RisksListResponse>(`/risks?today=${today}&days=${days}`),

  deliveryRisk: (deliveryCode: string, today: string = DEMO_TODAY) =>
    request<DeliveryRisk>(`/risks/${deliveryCode}?today=${today}`),

  deliveryBriefing: (deliveryCode: string, today: string = DEMO_TODAY) =>
    request<DeliveryBriefing>(`/risks/${deliveryCode}/briefing?today=${today}`),

  escalations: (today: string = DEMO_TODAY, days = 14) =>
    request<EscalationsResponse>(`/escalations?today=${today}&days=${days}`),

  alerts: () => request<AlertsListResponse>("/alerts"),

  acknowledgeAlert: (alertCode: string) =>
    request<AckAlertResponse>(`/alerts/${alertCode}/ack`, { method: "POST" }),

  supplierUpdates: (supplierCode?: string) =>
    request<SupplierUpdatesResponse>(
      supplierCode ? `/supplier-updates/${supplierCode}` : "/supplier-updates",
    ),

  chat: (message: string, today: string = DEMO_TODAY) =>
    request<ChatResponse>("/chat", {
      method: "POST",
      body: JSON.stringify({ message, today }),
    }),

  agentChat: (message: string, today: string = DEMO_TODAY) =>
    request<AgentChatResponse>("/agent-chat", {
      method: "POST",
      body: JSON.stringify({ message, today }),
    }),

  agentChatV2: (message: string, today: string = DEMO_TODAY) =>
    request<AgentChatV2Response>("/agent-chat/v2", {
      method: "POST",
      body: JSON.stringify({ message, today }),
    }),

  agentToolCalls: (limit = 20) =>
    request<AgentToolCall[]>(`/agent/tool-calls?limit=${limit}`),
};

export { ApiError };
