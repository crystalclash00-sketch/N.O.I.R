"""Production Hardening, Zero-Paid Compliance & Portability Tests for N.O.I.R."""

from pathlib import Path
import pytest

from noir.core.compliance import ZeroPaidAuditor
from noir.models.memory_guard import MemoryGuard
from noir.core.config import NoirConfig


REPO_ROOT = Path(__file__).parent.parent


def test_zero_paid_codebase_audit():
    """Verify entire codebase is 100% compliant with the Zero Paid AI APIs mandate."""
    auditor = ZeroPaidAuditor(repo_root=REPO_ROOT)
    result = auditor.audit()

    assert result["scanned_files"] > 30
    assert result["compliant"] is True, f"Violations found: {result['violations']}"
    assert result["violations_count"] == 0
    assert result["first_party_api_verified"] is True
    assert result["local_inference_verified"] is True


def test_memory_guard_stress_rejection(monkeypatch):
    """Verify MemoryGuard strictly enforces 650MB safety reserve under tight RAM."""
    guard = MemoryGuard(reserve_mb=650.0)

    # Simulate tight host memory (~1.2 GB / 1200 MB available)
    monkeypatch.setattr(guard, "get_available_memory_mb", lambda: 1200.0)

    # Loading 1150 MB model requires 1150 + 650 = 1800 MB (> 1200 MB available) -> MUST reject (False)
    can_load = guard.can_load_model("qwen2.5:1.5b", required_ram_mb=1150.0)
    assert can_load is False

    # Tiny 0.5b model (350 MB) requires 350 + 650 = 1000 MB (<= 1200 MB available) -> MUST accept (True)
    can_load_tiny = guard.can_load_model("qwen2.5:0.5b", required_ram_mb=350.0)
    assert can_load_tiny is True


def test_portable_launchers_exist():
    """Verify standalone portable 1-click bootstrapper scripts."""
    bat_file = REPO_ROOT / "run_noir.bat"
    sh_file = REPO_ROOT / "run_noir.sh"

    assert bat_file.exists()
    assert sh_file.exists()

    bat_content = bat_file.read_text(encoding="utf-8")
    assert "N.O.I.R." in bat_content
    assert "noir.core.cli doctor" in bat_content
    assert "serve" in bat_content

    sh_content = sh_file.read_text(encoding="utf-8")
    assert "N.O.I.R." in sh_content
    assert "noir.core.cli doctor" in sh_content


def test_production_toml_hardening():
    """Verify production.toml adheres to strict security and zero-paid constraints."""
    prod_file = REPO_ROOT / "production.toml"
    assert prod_file.exists()

    cfg = NoirConfig.load(path=prod_file)
    assert cfg.system.security_mode == "strict"
    assert cfg.api.enable_auth is True
