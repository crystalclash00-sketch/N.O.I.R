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
