from typing import List, Optional
from autogen_agentchat.agents import AssistantAgent


DEVELOPER_SYSTEM_MESSAGE = """You are an expert Python Developer.
Your SOLE TASK is to implement the required feature by creating source files.

CRITICAL RULES:
1. You MUST call the `write_file` tool to create or edit the code.
2. Do NOT stop after listing files. Once you inspect the workspace, immediately call `write_file`.
3. For this task, you MUST call `write_file` with:
   - path: "src/math_utils.py"
   - content: Complete implementation of add(a, b) and multiply(a, b) with type hints and docstrings.
4. After invoking `write_file`, provide a concise text summary of the changes you wrote.
"""



def create_developer_agent(model_client, tools: Optional[List] = None) -> AssistantAgent:
    return AssistantAgent(
        name="SoftwareEngineer",
        model_client=model_client,
        tools=tools or [],
        system_message=DEVELOPER_SYSTEM_MESSAGE ,
    )