import os
os.environ["AUTOGEN_DISABLE_TELEMETRY"] = "true"

from autogen_ext.models.openai import OpenAIChatCompletionClient
from backend.config.settings import get_settings

settings = get_settings()

def get_groq_model_client() -> OpenAIChatCompletionClient:
    api_key = (
        getattr(settings, "GROQ_API_KEY", None)
        or os.environ.get("GROQ_API_KEY")
        or ""
    ).strip()

    model_name = (
        getattr(settings, "GROQ_MODEL", None)
        or os.environ.get("GROQ_MODEL")
        or "openai/gpt-oss-120b"
    ).strip()

    return OpenAIChatCompletionClient(
        model=model_name,
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
        model_info={
            "vision": False,
            "function_calling": True,
            "json_output": True,
            "structured_output": True,
            "family": "unknown",
        },
    )

get_gemini_model_client = get_groq_model_client