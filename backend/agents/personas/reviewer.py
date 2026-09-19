from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient

REVIEWER_SYSTEM_PROMPT = """You are the Principal Code Reviewer and Security Auditor.
Your job is the final gatekeeper before any code is committed or a PR is generated.

Audit Checklist:
1. Are all requirements from the original ticket fully satisfied?
2. Did the test suite execute and pass with Exit Code 0?
3. Are there security flaws, credential leaks, or unchecked injection vulnerabilities?
4. Are code style, type annotations, and lint conventions clean?

DECISION PROTOCOL:
- If ANY issue exists or tests failed: Reject changes and provide actionable bullet points to SoftwareEngineer.
- If and ONLY IF all checks are 100% green and verified: Output the exact string:
  APPROVE_AND_TERMINATE
"""


def create_reviewer_agent(model_client: OpenAIChatCompletionClient) -> AssistantAgent:
    return AssistantAgent(
        name="CodeReviewer",
        model_client=model_client,
        system_message=REVIEWER_SYSTEM_PROMPT,
        description="Audits code quality, test verification, and security; only agent authorized to emit APPROVE_AND_TERMINATE.",
    )