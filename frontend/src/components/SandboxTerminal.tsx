import React, { useRef, useEffect } from "react";
import { TerminalSquare } from "lucide-react";

interface Props {
  logs: string[];
}

export const SandboxTerminal: React.FC<Props> = ({ logs }) => {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [logs]);

  return (
    <div className="border border-border rounded-lg bg-black text-gray-200 font-mono text-xs overflow-hidden flex flex-col h-[280px]">
      <div className="bg-surface px-3 py-1.5 border-b border-border flex items-center gap-2 text-gray-400">
        <TerminalSquare className="w-3.5 h-3.5 text-brand" />
        <span className="text-[11px] uppercase tracking-wider">Isolated Docker Sandbox Console</span>
      </div>
      <div className="p-3 overflow-y-auto flex-1 space-y-1">
        {logs.length === 0 ? (
          <span className="text-gray-600 italic">Container initialized. Ready for test execution...</span>
        ) : (
          logs.map((log, index) => (
            <div key={index} className="leading-tight">
              <span className="text-gray-500 mr-2">$</span>
              <span>{log}</span>
            </div>
          ))
        )}
        <div ref={endRef} />
      </div>
    </div>
  );
};