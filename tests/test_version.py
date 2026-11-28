"""Unit tests for N.O.I.R. version definitions."""

from noir.core.version import SYSTEM_NAME, FULL_NAME, CLI_NAME, __version__


def test_system_identity():
    assert SYSTEM_NAME == "N.O.I.R."
    assert "Neural Orchestration" in FULL_NAME
    assert CLI_NAME == "noir"
    assert __version__ == "0.1.0"
