"""Unit tests for N.O.I.R. CLI commands."""

from click.testing import CliRunner
from noir.core.cli import main


def test_cli_version():
    runner = CliRunner()
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "N.O.I.R." in result.output


def test_cli_status():
    runner = CliRunner()
    result = runner.invoke(main, ["status"])
    assert result.exit_code == 0
    assert "N.O.I.R. System Status" in result.output
    assert "Zero Paid API Policy" in result.output


def test_cli_doctor():
    runner = CliRunner()
    result = runner.invoke(main, ["doctor"])
    assert result.exit_code == 0
    assert "PASS" in result.output
    assert "Master-of-Experts" in result.output
    assert "HSC Formula Vault" in result.output
    assert "Autonomous Tools" in result.output
    assert "Obsidian Voice" in result.output


def test_cli_auth_and_keys():
    runner = CliRunner()
    res_keys = runner.invoke(main, ["keys", "list"])
    assert res_keys.exit_code == 0
    assert "First-Party API Keys" in res_keys.output

    res_auth = runner.invoke(main, ["auth", "list"])
    assert res_auth.exit_code == 0
    assert "First-Party API Keys" in res_auth.output


def test_cli_completions():
    runner = CliRunner()
    res_ps = runner.invoke(main, ["completions", "powershell"])
    assert res_ps.exit_code == 0
    assert "Register-ArgumentCompleter" in res_ps.output

    res_bash = runner.invoke(main, ["completions", "bash"])
    assert res_bash.exit_code == 0
    assert "_noir_completion" in res_bash.output


def test_cli_chat_single_turn(monkeypatch):
    from noir.router.cognitive_router import CognitiveRouter
    from noir.models.base import GenerationResponse

    async def fake_route(self, prompt, **kwargs):
        return GenerationResponse(text="All systems operational.", model="test-model")

    monkeypatch.setattr(CognitiveRouter, "route", fake_route)
    runner = CliRunner()
    result = runner.invoke(main, ["chat", "Status report"])
    assert result.exit_code == 0
    assert "N.O.I.R.:" in result.output
