from pathlib import Path
import os
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.security.path_jail import PathJailViolation, ScopedPathJail


def test_path_jail_allows_nested_files(tmp_path: Path):
    jail = ScopedPathJail(tmp_path)
    safe_path = jail.resolve_safe("src/core/utils.py")
    assert str(safe_path).startswith(str(tmp_path.resolve()))
    assert safe_path.name == "utils.py"


def test_path_jail_blocks_directory_traversal(tmp_path: Path):
    jail = ScopedPathJail(tmp_path)
    with pytest.raises(PathJailViolation) as exc_info:
        jail.resolve_safe("../../etc/passwd")

    assert "Path traversal attempt detected" in str(exc_info.value)


def test_path_jail_blocks_symlink_escape(tmp_path: Path):
    outside_target = tmp_path.parent / "sensitive_secret.txt"
    outside_target.write_text("SUPER_SECRET_KEY")

    workspace = tmp_path / "workspace"
    workspace.mkdir()

    symlink_path = workspace / "escape_link.txt"
    try:
        symlink_path.symlink_to(outside_target)
    except OSError as e:
        # Windows requires Admin or Developer Mode to create symlinks
        if os.name == "nt" and getattr(e, "winerror", None) == 1314:
            pytest.skip("Skipping symlink test: Windows requires Developer Mode or elevated privileges for symlinks.")
        raise

    jail = ScopedPathJail(workspace)

    with pytest.raises(PathJailViolation):
        jail.resolve_safe("escape_link.txt")


def test_rate_limiter_allows_and_throttles():
    # Use a dummy non-DB route to isolate the test from external Postgres connections
    @app.get("/api/v1/test-rate-limit")
    async def mock_endpoint():
        return {"status": "ok"}

    client = TestClient(app)

    # 1. Health check should bypass rate limiter
    for _ in range(15):
        resp = client.get("/healthz")
        assert resp.status_code == 200

    # 2. Test standard route with rate limiter (capacity=10, 15 requests in burst)
    status_codes = []
    for _ in range(15):
        resp = client.get("/api/v1/test-rate-limit")
        status_codes.append(resp.status_code)

    # Status code 429 must be returned once the token bucket is depleted
    assert 429 in status_codes