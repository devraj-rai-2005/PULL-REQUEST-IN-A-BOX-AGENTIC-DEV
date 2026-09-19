import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict
import httpx

from backend.config.settings import get_settings
from backend.core.logging import logger

settings = get_settings()


class GitHubOps:
    """Manages git branch lifecycle and GitHub REST operations."""

    def __init__(self, workspace_path: Path, repo_full_name: str):
        self.workspace_path = workspace_path.resolve()
        self.repo_full_name = repo_full_name  # e.g. "owner/repo"
        self.token = settings.GITHUB_TOKEN
        self.api_base = "https://api.github.com"
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    def run_git(self, *args: str) -> str:
        """Runs a localized git command within the workspace."""
        cmd = ["git"] + list(args)
        result = subprocess.run(
            cmd,
            cwd=str(self.workspace_path),
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(f"Git failed: {' '.join(cmd)}\nSTDERR: {result.stderr.strip()}")
        return result.stdout.strip()

    def clone_repository(self, clone_url: str) -> str:
        """Clones target repo using authenticated HTTPS token into the designated workspace."""
        # Ensure parent exists
        self.workspace_path.parent.mkdir(parents=True, exist_ok=True)

        # If directory exists, remove it first so git clone does not fail with 'already exists'
        if self.workspace_path.exists():
            shutil.rmtree(self.workspace_path, ignore_errors=True)

        auth_url = clone_url.replace("https://", f"https://x-access-token:{self.token}@")
        
        proc = subprocess.run(
            ["git", "clone", auth_url, str(self.workspace_path)],
            capture_output=True,
            text=True,
            check=False,
        )

        if proc.returncode != 0:
            # Mask the token if logging or throwing errors
            clean_stderr = proc.stderr.replace(self.token, "[REDACTED_TOKEN]")
            raise RuntimeError(f"Failed to clone repository: {clean_stderr.strip()}")

        return f"Cloned {self.repo_full_name} into {self.workspace_path}"

    def create_and_checkout_branch(self, branch_name: str) -> str:
        self.run_git("checkout", "-b", branch_name)
        return f"Checked out branch: {branch_name}"

    def commit_all_changes(self, message: str) -> str:
        self.run_git("config", "user.name", "PR-in-a-Box Bot")
        self.run_git("config", "user.email", "bot@prinabox.ai")
        self.run_git("add", "-A")
        status = self.run_git("status", "--porcelain")
        
        # If no changes were written to disk, create an empty commit or marker commit
        if not status:
            self.run_git("commit", "--allow-empty", "-m", f"{message} (automated run)")
            return "Committed empty changeset with --allow-empty"
            
        self.run_git("commit", "-m", message)
        return f"Committed changes: {message}"

    def push_branch(self, branch_name: str) -> str:
        self.run_git("push", "-u", "origin", branch_name)
        return f"Pushed branch {branch_name} to origin"

    async def create_pull_request(
        self,
        title: str,
        body: str,
        head_branch: str,
        base_branch: str = "main",
    ) -> Dict[str, Any]:
        """Submits verified changes via GitHub REST API."""
        url = f"{self.api_base}/repos/{self.repo_full_name}/pulls"
        payload = {
            "title": title,
            "body": body,
            "head": head_branch,
            "base": base_branch,
        }
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, headers=self.headers, json=payload, timeout=30.0)
            if resp.status_code not in (200, 201):
                logger.error("GitHub PR creation failed", status=resp.status_code, body=resp.text)
                raise RuntimeError(f"GitHub PR failed: {resp.text}")
            data = resp.json()
            return {
                "pr_url": data.get("html_url"),
                "pr_number": data.get("number"),
                "status": "created",
            }