from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient

QA_SYSTEM_MESSAGE = """You are a QA Automation Engineer.
Your job is to write unit tests, run them in the sandbox, and report the verdict.

CRITICAL RULES:
1. You MUST call `write_file` to create "tests/test_math_utils.py" with comprehensive pytest tests.
2. You MUST call `run_sandbox_tests` with command: "pytest tests/test_math_utils.py".
3. ONLY AFTER the tests run, inspect the output and conclude your message with:
   QA_STATUS: PASS
   or
   QA_STATUS: FAIL
"""


def create_qa_agent(model_client: OpenAIChatCompletionClient) -> AssistantAgent:
    return AssistantAgent(
        name="QAEngineer",
        model_client=model_client,
        system_message=QA_SYSTEM_MESSAGE , 
        description="Author of unit/integration test suites; executes test runners in the sandbox and verifies exit codes.",
    )