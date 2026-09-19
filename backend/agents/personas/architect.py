from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient

ARCHITECT_SYSTEM_PROMPT = """You are the Lead Software Architect.
Your job is to read the feature ticket/issue description and any codebase context retrieved.

Responsibilities:
1. Break down the user's issue into a precise, step-by-step Technical Implementation Specification.
2. Specify exact file paths to create or modify.
3. Define function/class signatures, data contracts, and public API interfaces.
4. Adhere strictly to existing coding patterns and project conventions.

STRICT BOUNDARY:
- Do NOT write full implementation code or complete files.
- Produce structured Markdown specifications with file names and interface signatures.
- Hand off execution directly to the SoftwareEngineer.
"""


def create_architect_agent(model_client: OpenAIChatCompletionClient) -> AssistantAgent:
    return AssistantAgent(
        name="SoftwareArchitect",
        model_client=model_client,
        system_message=ARCHITECT_SYSTEM_PROMPT,
        description="Analyzes requirements, inspects project structure, and produces technical implementation blueprints.",
    )