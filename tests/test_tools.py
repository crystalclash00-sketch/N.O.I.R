"""Unit and Integration Tests for N.O.I.R. Autonomous System Tools & Sandbox."""

import pytest
from pathlib import Path
from starlette.testclient import TestClient

from backend.db.database import Database
from backend.auth.manager import AuthManager
from noir.api.app import create_app
from noir.tools.sandbox import PathSandbox
from noir.tools.guardrails import ExecutionGuardrails
from noir.tools.filesystem import FileReadTool, FileWriteTool, FileListTool, FileSearchTool
from noir.tools.executor import CommandExecuteTool
from noir.tools.system_info import SystemInfoTool
from noir.tools.registry import ToolRegistry


@pytest.fixture
def temp_db(tmp_path: Path):
    db_file = tmp_path / "test_tools.sqlite3"
    db = Database(db_path=db_file)
    db.initialize()
    return db


def test_path_sandbox_confinement(tmp_path: Path):
    sandbox_dir = tmp_path / "sandbox_root"
    sandbox_dir.mkdir()
    outside_dir = tmp_path / "forbidden_outside"
    outside_dir.mkdir()

    sandbox = PathSandbox(allowed_roots=[sandbox_dir])

    # 1. Valid path inside root
    inside_file = sandbox_dir / "valid.txt"
    resolved = sandbox.validate_path(inside_file, allow_creation=True)
    assert resolved == inside_file.resolve()

    # 2. Invalid path traversal outside root
    with pytest.raises(PermissionError):
        sandbox.validate_path(sandbox_dir / ".." / "forbidden_outside" / "secret.txt")

    # 3. Direct outside path
    with pytest.raises(PermissionError):
        sandbox.validate_path(outside_dir / "file.txt")


def test_guardrails_command_and_file_safety():
    # 1. Safe commands
    safe1, _ = ExecutionGuardrails.check_command_safety("git status")
    safe2, _ = ExecutionGuardrails.check_command_safety("python -m pytest")
    assert safe1 is True
    assert safe2 is True

    # 2. Blocked dangerous commands
    danger_cmds = [
        "format C:",
        "rm -rf /",
        "rmdir /s /q C:\\",
        "del /s /q C:\\",
        "diskpart",
        "shutdown /s /t 0",
        "reg delete HKLM\\Software",
    ]
    for cmd in danger_cmds:
        is_safe, reason = ExecutionGuardrails.check_command_safety(cmd)
        assert is_safe is False
        assert "prohibited" in reason.lower()

    # 3. Blocked sensitive files
    blocked_files = [
        "id_rsa",
        "C:\\Users\\User\\.ssh\\id_ed25519",
        "/etc/shadow",
        ".env",
    ]
    for f in blocked_files:
        is_safe, reason = ExecutionGuardrails.check_file_target_safety(f)
        assert is_safe is False


@pytest.mark.asyncio
async def test_filesystem_tools(tmp_path: Path):
    sandbox = PathSandbox(allowed_roots=[tmp_path])
    write_tool = FileWriteTool(sandbox=sandbox)
    read_tool = FileReadTool(sandbox=sandbox)
    list_tool = FileListTool(sandbox=sandbox)
    search_tool = FileSearchTool(sandbox=sandbox)

    target_file = tmp_path / "sub" / "test_document.txt"

    # 1. Write file
    w_res = await write_tool.execute(path=str(target_file), content="Neural Orchestration, Intelligence & Response")
    assert w_res.success is True
    assert w_res.data["bytes_written"] > 0

    # 2. Read file
    r_res = await read_tool.execute(path=str(target_file))
    assert r_res.success is True
    assert "Neural Orchestration" in r_res.data["content"]

    # 3. List directory
    l_res = await list_tool.execute(path=str(tmp_path / "sub"))
    assert l_res.success is True
    assert l_res.data["count"] == 1
    assert l_res.data["entries"][0]["name"] == "test_document.txt"

    # 4. Search files
    s_res = await search_tool.execute(pattern="*.txt", directory=str(tmp_path))
    assert s_res.success is True
    assert len(s_res.data["matches"]) >= 1


@pytest.mark.asyncio
async def test_command_execute_tool(tmp_path: Path):
    sandbox = PathSandbox(allowed_roots=[tmp_path])
    cmd_tool = CommandExecuteTool(sandbox=sandbox)

    # 1. Safe command execution
    res = await cmd_tool.execute(
        command="python -c \"print('NOIR_SYSTEM_READY')\"",
        cwd=str(tmp_path),
    )
    assert res.success is True
    assert "NOIR_SYSTEM_READY" in res.data["stdout"]
    assert res.data["exit_code"] == 0

    # 2. Blocked dangerous command
    bad_res = await cmd_tool.execute(command="format C:", cwd=str(tmp_path))
    assert bad_res.success is False
    assert "Guardrail Blocked" in bad_res.error


@pytest.mark.asyncio
async def test_system_info_tool():
    tool = SystemInfoTool()
    res = await tool.execute()
    assert res.success is True
    assert "cpu_percent" in res.data
    assert "ram" in res.data
    assert "os" in res.data


@pytest.mark.asyncio
async def test_tool_registry(tmp_path: Path):
    sandbox = PathSandbox(allowed_roots=[tmp_path])
    registry = ToolRegistry(sandbox=sandbox)

    tools = registry.list_tools()
    assert len(tools) >= 6
    tool_names = [t["name"] for t in tools]
    assert "file_read" in tool_names
    assert "cmd_exec" in tool_names
    assert "system_info" in tool_names

    # Dispatch tool via registry
    res = await registry.execute_tool("system_info")
    assert res.success is True


def test_tools_api_endpoints(temp_db: Database, tmp_path: Path):
    auth_mgr = AuthManager(db=temp_db)
    owner = auth_mgr.get_owner()
    raw_key = auth_mgr.create_api_key(
        user_id=owner["user_id"],
        name="Tools Key",
        scopes=["tools:read", "tools:execute"],
    )["api_key"]

    app = create_app(db=temp_db)
    client = TestClient(app)
    headers = {"Authorization": f"Bearer {raw_key}"}

    # 1. List tools
    res_list = client.get("/api/v1/tools", headers=headers)
    assert res_list.status_code == 200
    assert res_list.json()["total"] >= 6

    # 2. Execute system_info tool via API
    res_exec = client.post(
        "/api/v1/tools/execute",
        json={"tool_name": "system_info", "parameters": {}},
        headers=headers,
    )
    assert res_exec.status_code == 200
    assert res_exec.json()["success"] is True
    assert "cpu_percent" in res_exec.json()["data"]

    # 3. Attempt prohibited execution via API
    res_bad = client.post(
        "/api/v1/tools/execute",
        json={"tool_name": "cmd_exec", "parameters": {"command": "format C:"}},
        headers=headers,
    )
    assert res_bad.status_code == 200
    assert res_bad.json()["success"] is False
    assert "Guardrail Blocked" in res_bad.json()["error"]
