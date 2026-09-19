import os
import pytest
from pydantic import ValidationError
from backend.config.settings import Settings


def test_settings_validation_failure_on_missing_keys(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file="non_existent.env")

    errors = exc_info.value.errors()
    missing_fields = {err["loc"][0] for err in errors}
    assert "GROQ_API_KEY" in missing_fields
    assert "GITHUB_TOKEN" in missing_fields


def test_settings_instantiation_with_defaults(monkeypatch, tmp_path):
    monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")
    monkeypatch.setenv("GITHUB_TOKEN", "test-github-token")
    monkeypatch.setenv("SANDBOX_WORKSPACE_ROOT", str(tmp_path / "custom_workspaces"))

    cfg = Settings(_env_file="non_existent.env")
    assert cfg.GROQ_API_KEY == "test-groq-key"
    assert cfg.GROQ_MODEL == "openai/gpt-oss-120b"
    assert cfg.GITHUB_TOKEN == "test-github-token"
    assert cfg.SANDBOX_WORKSPACE_ROOT.exists()