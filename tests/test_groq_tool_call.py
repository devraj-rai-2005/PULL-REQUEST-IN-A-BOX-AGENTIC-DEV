import pytest

from autogen_agentchat.agents import AssistantAgent
from autogen_core.tools import FunctionTool

from backend.agents.client import get_groq_model_client


def list_files() -> str:
    return "main.py, README.md, tests/test_app.py"


@pytest.mark.asyncio
async def test_groq_tool_call() -> None:
    model_client = get_groq_model_client()

    tool = FunctionTool(
        list_files,
        description="List the files in the repository.",
    )

    agent = AssistantAgent(
        name="TestAgent",
        model_client=model_client,
        tools=[tool],
        system_message=(
            "You are testing tool calling. "
            "You MUST call the list_files tool before answering."
        ),
    )

    result = await agent.run(
        task="What files are in the repository?"
    )

    assert result.messages

    for message in result.messages:
        print(f"\n--- {type(message).__name__} ---")
        print(message)