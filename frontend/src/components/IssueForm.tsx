import React, { useState } from "react";
import { Play } from "lucide-react";

interface Props {
  onSubmit: (data: { repo_url: string; repo_name: string; issue_title: string; issue_spec: string }) => void;
  disabled: boolean;
}

export const IssueForm: React.FC<Props> = ({ onSubmit, disabled }) => {
  const [repoUrl, setRepoUrl] = useState("https://github.com/octocat/Hello-World");
  const [repoName, setRepoName] = useState("octocat/Hello-World");
  const [issueTitle, setIssueTitle] = useState("Add rate-limited /api/v1/summarize endpoint");
  const [issueSpec, setIssueSpec] = useState(
    "Implement an authenticated endpoint using FastAPI that returns a summarized string with unit tests verifying rate-limiting headers."
  );

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({ repo_url: repoUrl, repo_name: repoName, issue_title: issueTitle, issue_spec: issueSpec });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4 border border-border p-5 rounded-lg bg-surface/60">
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="text-xs text-gray-400 block mb-1">Target Repository URL</label>
          <input
            type="text"
            className="w-full bg-[#0d1117] border border-border rounded px-3 py-2 text-xs text-gray-200 focus:outline-none focus:border-brand font-mono"
            value={repoUrl}
            onChange={(e) => setRepoUrl(e.target.value)}
            disabled={disabled}
            required
          />
        </div>
        <div>
          <label className="text-xs text-gray-400 block mb-1">Repo Name (owner/name)</label>
          <input
            type="text"
            className="w-full bg-[#0d1117] border border-border rounded px-3 py-2 text-xs text-gray-200 focus:outline-none focus:border-brand font-mono"
            value={repoName}
            onChange={(e) => setRepoName(e.target.value)}
            disabled={disabled}
            required
          />
        </div>
      </div>

      <div>
        <label className="text-xs text-gray-400 block mb-1">Feature Ticket Title</label>
        <input
          type="text"
          className="w-full bg-[#0d1117] border border-border rounded px-3 py-2 text-xs text-gray-200 focus:outline-none focus:border-brand font-mono"
          value={issueTitle}
          onChange={(e) => setIssueTitle(e.target.value)}
          disabled={disabled}
          required
        />
      </div>

      <div>
        <label className="text-xs text-gray-400 block mb-1">Technical Issue Requirements</label>
        <textarea
          rows={3}
          className="w-full bg-[#0d1117] border border-border rounded px-3 py-2 text-xs text-gray-200 focus:outline-none focus:border-brand font-mono"
          value={issueSpec}
          onChange={(e) => setIssueSpec(e.target.value)}
          disabled={disabled}
          required
        />
      </div>

      <button
        type="submit"
        disabled={disabled}
        className="w-full flex items-center justify-center gap-2 bg-brand text-white py-2 rounded font-medium text-xs hover:bg-brand/90 transition-all disabled:opacity-50"
      >
        <Play className="w-3.5 h-3.5 fill-current" />
        <span>Deploy Multi-Agent Engineering Run</span>
      </button>
    </form>
  );
};