import React from "react";
import { AgentMessage } from "../types";
import { Cpu, Terminal, ShieldCheck, Bug, Bot } from "lucide-react";

interface Props {
  messages: AgentMessage[];
}

const roleConfigs: Record<string, { label: string; border: string; bg: string; icon: React.ReactNode }> = {
  SoftwareArchitect: {
    label: "Architect",
    border: "border-purple-500/40",
    bg: "bg-purple-950/20 text-purple-300",
    icon: <Cpu className="w-4 h-4 text-purple-400" />,
  },
  SoftwareEngineer: {
    label: "Developer",
    border: "border-blue-500/40",
    bg: "bg-blue-950/20 text-blue-300",
    icon: <Terminal className="w-4 h-4 text-blue-400" />,
  },
  QAEngineer: {
    label: "QA Engineer",
    border: "border-amber-500/40",
    bg: "bg-amber-950/20 text-amber-300",
    icon: <Bug className="w-4 h-4 text-amber-400" />,
  },
  CodeReviewer: {
    label: "Code Reviewer",
    border: "border-emerald-500/40",
    bg: "bg-emerald-950/20 text-emerald-300",
    icon: <ShieldCheck className="w-4 h-4 text-emerald-400" />,
  },
  TeamCoordinator: {
    label: "Orchestrator",
    border: "border-gray-500/40",
    bg: "bg-gray-900/40 text-gray-300",
    icon: <Bot className="w-4 h-4 text-gray-400" />,
  },
};

export const AgentChatView: React.FC<Props> = ({ messages }) => {
  return (
    <div className="flex flex-col gap-4 overflow-y-auto max-h-[600px] pr-2">
      {messages.length === 0 ? (
        <div className="text-gray-500 text-sm italic text-center py-12">
          Waiting for agents to initiate planning session...
        </div>
      ) : (
        messages.map((m, idx) => {
          const config = roleConfigs[m.agent] || roleConfigs.TeamCoordinator;
          return (
            <div
              key={idx}
              className={`rounded-lg border p-4 bg-surface/50 backdrop-blur ${config.border}`}
            >
              <div className="flex items-center justify-between border-b border-border pb-2 mb-2">
                <div className="flex items-center gap-2">
                  {config.icon}
                  <span className={`text-xs px-2 py-0.5 rounded font-mono font-medium ${config.bg}`}>
                    {config.label}
                  </span>
                </div>
                <span className="text-[11px] text-gray-500">{m.timestamp}</span>
              </div>
              <pre className="text-xs text-gray-300 whitespace-pre-wrap font-mono leading-relaxed overflow-x-auto">
                {m.content}
              </pre>
            </div>
          );
        })
      )}
    </div>
  );
};