export type RiskLevel = "LOW" | "MEDIUM" | "HIGH" | "UNKNOWN";

export interface RiskReason {
  level: "LOW" | "MEDIUM" | "HIGH";
  reason: string;
  part_number?: string;
  source: string;
  supplier_name?: string;
}

export interface DeliveryRisk {
  delivery_code: string;
  found: boolean;
  project_name?: string;
  project_owner?: string;
  project_priority?: string;
  delivery_date?: string;
  days_until_delivery?: number;
  risk_level: RiskLevel;
  risks?: RiskReason[];
  reasons?: string[];
  recommended_actions: string[];
  sources: string[];
}

export interface RisksListResponse {
  count: number;
  risks: DeliveryRisk[];
}

export interface Customer {
  customer_code: string;
  customer_name: string;
  account_status: "STRATEGIC" | "AT_RISK" | "STANDARD";
  account_owner: string;
  contract_value: number;
}

export interface DeliveryBriefing {
  answer: string;
  data: DeliveryRisk;
  customer: Customer | null;
  escalate: boolean;
  sources: string[];
}

export interface Escalation {
  delivery_code: string;
  project_name: string;
  risk_level: RiskLevel;
  customer_name: string;
  account_status: string;
}

export interface EscalationsResponse {
  answer: string;
  data: { escalations: Escalation[] };
  sources: string[];
}

export interface Alert {
  alert_code: string;
  risk_level: string;
  title: string;
  message: string;
  status: "OPEN" | "ACKNOWLEDGED";
  created_at: string;
  acknowledged_at: string | null;
  delivery_code: string | null;
  part_number: string | null;
}

export interface AlertsListResponse {
  count: number;
  alerts: Alert[];
}

export interface AckAlertResponse {
  success: boolean;
  message: string;
  acknowledged_at?: string;
}

export interface SupplierUpdate {
  supplier_code: string;
  supplier_name: string;
  reliability_score: number;
  update_date: string;
  message: string;
  severity: "LOW" | "MEDIUM" | "HIGH";
}

export interface SupplierUpdatesResponse {
  count: number;
  updates: SupplierUpdate[];
}

export interface AgentChatResponse {
  answer: string;
  selected_tool: string | null;
  tool_arguments: Record<string, unknown> | null;
  tool_result: unknown;
  sources: string[];
  raw_tool_selection: Record<string, unknown> | null;
  tool_call_log_id: number | null;
  llm_used: boolean;
  llm_error: string | null;
  answer_error: string | null;
}

export interface AgentToolStep {
  tool: string;
  arguments: Record<string, unknown>;
}

export interface AgentChatV2Response {
  answer: string;
  tool_chain: AgentToolStep[];
  llm_used: boolean;
  llm_error: string | null;
}

export interface ChatResponse {
  intent: string;
  answer: string;
  data: unknown;
  sources: string[];
}

export interface AgentToolCall {
  id: number;
  user_message: string;
  selected_tool: string | null;
  tool_arguments: Record<string, unknown>;
  success: boolean;
  sources: string[];
  raw_tool_selection: Record<string, unknown>;
  error: string | null;
  llm_used: boolean;
  llm_error: string | null;
  created_at: string;
  tool_result: unknown;
  turn_id: string | null;
  step_index: number | null;
  agent_version: string;
  answer: string | null;
}
