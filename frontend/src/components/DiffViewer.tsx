import React from "react";

interface DiffProps {
  filename: string;
  diffText: string;
}

export const DiffViewer: React.FC<DiffProps> = ({ filename, diffText }) => {
  const lines = diffText.split("\n");

  return (
    <div className="border border-border rounded-lg bg-[#0d1117] overflow-hidden text-xs font-mono">
      <div className="bg-[#161b22] px-4 py-2 border-b border-border text-gray-300 font-semibold flex items-center justify-between">
        <span>{filename}</span>
        <span className="text-gray-500 text-[10px]">AUTONOMOUS DIFF</span>
      </div>
      <div className="p-2 overflow-x-auto max-h-[300px]">
        {lines.map((line, idx) => {
          let rowClass = "text-gray-400";
          if (line.startsWith("+") && !line.startsWith("+++")) {
            rowClass = "bg-emerald-950/40 text-emerald-300 block px-2";
          } else if (line.startsWith("-") && !line.startsWith("---")) {
            rowClass = "bg-rose-950/40 text-rose-300 block px-2";
          }
          return (
            <div key={idx} className={rowClass}>
              {line}
            </div>
          );
        })}
      </div>
    </div>
  );
};