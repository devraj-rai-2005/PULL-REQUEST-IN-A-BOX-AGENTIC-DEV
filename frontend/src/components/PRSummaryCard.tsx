import React from "react";
import { GitPullRequest, ExternalLink, CheckCircle2, AlertTriangle } from "lucide-react";

interface Props {
  status: string;
  prUrl?: string;
  prNumber?: number;
  error?: string;
}

export const PRSummaryCard: React.FC<Props> = ({ status, prUrl, prNumber, error }) => {
  if (status === "FAILED") {
    return (
      <div className="border border-danger/40 bg-danger/10 rounded-lg p-4 text-xs text-rose-300 flex items-start gap-3">
        <AlertTriangle className="w-5 h-5 text-danger shrink-0 mt-0.5" />
        <div>
          <div className="font-semibold text-danger">Pipeline Failed During Verification</div>
          <div className="mt-1 text-rose-400/80">{error || "Tests failed to pass self-healing limit."}</div>
        </div>
      </div>
    );
  }

  if (status === "COMPLETED" && prUrl) {
    return (
      <div className="border border-accent/40 bg-accent/10 rounded-lg p-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <CheckCircle2 className="w-6 h-6 text-accent shrink-0" />
          <div>
            <div className="text-sm font-semibold text-emerald-300">
              Verified Pull Request Opened #{prNumber}
            </div>
            <div className="text-xs text-emerald-400/80">
              All sandbox tests passed with exit code 0.
            </div>
          </div>
        </div>
        <a
          href={prUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-accent text-black font-semibold text-xs hover:bg-accent/90 transition-all"
        >
          <span>View on GitHub</span>
          <ExternalLink className="w-3.5 h-3.5" />
        </a>
      </div>
    );
  }

  return null;
};