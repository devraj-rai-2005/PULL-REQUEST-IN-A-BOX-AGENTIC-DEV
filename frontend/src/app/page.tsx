"use client";

import React, { useState } from "react";
import { IssueForm } from "../components/IssueForm";
import { AgentChatView } from "../components/AgentChatView";
import { SandboxTerminal } from "../components/SandboxTerminal";
import { PRSummaryCard } from "../components/PRSummaryCard";
import { useRunStream } from "../hooks/useRunStream";
import { Layers } from "lucide-react";

export default function Home() {
  const [activeRunId, setActiveRunId] = useState<string | null>(null);
  const { messages, terminalLogs, runState, setRunState } = useRunStream(activeRunId);

  const handleRunSubmit = async (data: {
    repo_url: string;
    repo_name: string;
    issue_title: string;
    issue_spec: string;
  }) => {
    try {
      const resp = await fetch("http://127.0.0.1:8000/api/v1/runs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });

      if (!resp.ok) throw new Error("Failed to enqueue feature run");
      const created = await resp.json();

      setActiveRunId(created.id);
      setRunState({
        id: created.id,
        status: created.status,
        repo_name: created.repo_name,
        issue_title: created.issue_title,
      });
    } catch (err) {
      console.error("Submission failed", err);
    }
  };

  const isExecuting = activeRunId !== null && runState.status !== "COMPLETED" && runState.status !== "FAILED";

  return (
    <main className="min-h-screen p-8 max-w-7xl mx-auto flex flex-col gap-6">
      <header className="flex items-center justify-between border-b border-border pb-4">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-brand/10 border border-brand/40 rounded-lg">
            <Layers className="w-6 h-6 text-brand" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-gray-100">PR-in-a-Box</h1>
            <p className="text-xs text-gray-400">
              Autonomous Full-Stack Multi-Agent Feature Builder (Microsoft AutoGen v0.4)
            </p>
          </div>
        </div>
        {runState.status !== "IDLE" && (
          <div className="flex items-center gap-2">
            <span className="text-xs text-gray-400">Current Phase:</span>
            <span className="px-2.5 py-1 rounded-full text-xs font-mono bg-blue-950/60 text-blue-300 border border-blue-800">
              {runState.status}
            </span>
          </div>
        )}
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 flex flex-col gap-6">
          <IssueForm onSubmit={handleRunSubmit} disabled={isExecuting} />
          <PRSummaryCard
            status={runState.status}
            prUrl={runState.pr_url}
            prNumber={runState.pr_number}
            error={runState.error_summary}
          />
          <SandboxTerminal logs={terminalLogs} />
        </div>

        <div className="lg:col-span-7 flex flex-col gap-4">
          <div className="border border-border rounded-lg bg-surface/30 p-4 flex flex-col h-[740px]">
            <h2 className="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-3">
              Multi-Agent State & Reasoning Feed
            </h2>
            <AgentChatView messages={messages} />
          </div>
        </div>
      </div>
    </main>
  );
}