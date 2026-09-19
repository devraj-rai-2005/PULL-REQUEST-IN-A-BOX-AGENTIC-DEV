import { useEffect, useState, useRef, useCallback } from "react";
import { AgentMessage, RunState, RunStatus, WebSocketEventPacket } from "../types";

export function useRunStream(runId: string | null) {
  const [messages, setMessages] = useState<AgentMessage[]>([]);
  const [terminalLogs, setTerminalLogs] = useState<string[]>([]);
  const [runState, setRunState] = useState<RunState>({
    id: null,
    status: "IDLE",
    repo_name: "",
    issue_title: "",
  });

  const wsRef = useRef<WebSocket | null>(null);

  const connect = useCallback(() => {
    if (!runId) return;

    const wsUrl = `ws://127.0.0.1:8000/api/v1/ws/runs/${runId}`;
    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onopen = () => {
      console.info(`Connected to live stream for run: ${runId}`);
    };

    ws.onmessage = (event) => {
      try {
        const packet: WebSocketEventPacket = JSON.parse(event.data);
        if (packet.event_type === "agent_message") {
          setMessages((prev) => [
            ...prev,
            {
              agent: packet.data.agent,
              content: packet.data.content,
              timestamp: new Date().toLocaleTimeString(),
            },
          ]);
        } else if (packet.event_type === "status_change") {
          setRunState((prev) => ({
            ...prev,
            status: packet.data.status as RunStatus,
            pr_url: packet.data.pr_url || prev.pr_url,
            pr_number: packet.data.pr_number || prev.pr_number,
            error_summary: packet.data.error || prev.error_summary,
          }));
        } else if (packet.event_type === "terminal_log") {
          setTerminalLogs((prev) => [...prev, packet.data.line]);
        }
      } catch (err) {
        console.error("Failed to parse event packet", err);
      }
    };

    ws.onerror = (err) => {
      console.error("WebSocket transport error", err);
    };

    ws.onclose = () => {
      console.warn("WebSocket transport disconnected");
    };
  }, [runId]);

  useEffect(() => {
    connect();
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [connect]);

  return { messages, terminalLogs, runState, setRunState };
}