export type RunStatus =
  | "QUEUED"
  | "CLONING"
  | "INDEXING"
  | "PLANNING"
  | "DEVELOPING"
  | "TESTING"
  | "REVIEWING"
  | "SELF_HEALING"
  | "COMPLETED"
  | "FAILED";

export interface AgentMessage {
  agent: "SoftwareArchitect" | "SoftwareEngineer" | "QAEngineer" | "CodeReviewer" | "TeamCoordinator";
  content: string;
  timestamp: string;
}

export interface RunState {
  id: string | null;
  status: RunStatus | "IDLE";
  repo_name: string;
  issue_title: string;
  pr_url?: string;
  pr_number?: number;
  error_summary?: string;
}

export interface WebSocketEventPacket {
  run_id: string;
  event_type: "agent_message" | "status_change" | "terminal_log";
  data: any;
}