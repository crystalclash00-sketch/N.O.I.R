"""Unit and Architecture Tests for N.O.I.R. Multi-Platform Client Applications."""

import json
from pathlib import Path
import pytest


REPO_ROOT = Path(__file__).parent.parent
DESKTOP_DIR = REPO_ROOT / "apps" / "desktop"
MOBILE_DIR = REPO_ROOT / "apps" / "mobile"


def test_desktop_tauri_configuration():
    tauri_conf = DESKTOP_DIR / "src-tauri" / "tauri.conf.json"
    assert tauri_conf.exists()

    with open(tauri_conf, "r", encoding="utf-8") as f:
        conf = json.load(f)

    # Master Blueprint Rule 1: Always write system name exactly as N.O.I.R.
    assert conf["productName"] == "N.O.I.R."
    assert conf["identifier"] == "com.noir.desktop"
    assert "windows" in conf["app"]
    assert conf["app"]["windows"][0]["title"].startswith("N.O.I.R.")
    assert "security" in conf["app"]
    assert "localhost:8000" in conf["app"]["security"]["csp"]


def test_desktop_package_and_vite_config():
    pkg_file = DESKTOP_DIR / "package.json"
    assert pkg_file.exists()

    with open(pkg_file, "r", encoding="utf-8") as f:
        pkg = json.load(f)

    assert pkg["name"] == "noir-desktop"
    assert "react" in pkg["dependencies"]
    assert "@tauri-apps/api" in pkg["dependencies"]

    vite_config = DESKTOP_DIR / "vite.config.ts"
    assert vite_config.exists()

    tailwind_config = DESKTOP_DIR / "tailwind.config.js"
    assert tailwind_config.exists()
    tailwind_text = tailwind_config.read_text(encoding="utf-8")
    assert "obsidian" in tailwind_text
    assert "aura" in tailwind_text


def test_frontend_components_integrity():
    src_dir = DESKTOP_DIR / "src"
    assert (src_dir / "App.tsx").exists()
    assert (src_dir / "main.tsx").exists()
    assert (src_dir / "theme" / "obsidian.css").exists()
    assert (src_dir / "api" / "client.ts").exists()

    components_dir = src_dir / "components"
    expected_components = [
        "Navigation.tsx",
        "ChatView.tsx",
        "AgendaView.tsx",
        "StudyView.tsx",
        "SwarmView.tsx",
        "VoiceWidget.tsx",
        "SettingsView.tsx",
    ]
    for comp in expected_components:
        comp_file = components_dir / comp
        assert comp_file.exists()
        content = comp_file.read_text(encoding="utf-8")
        assert len(content) > 100


def test_android_mobile_configuration():
    # 1. Capacitor Config
    cap_file = MOBILE_DIR / "capacitor.config.ts"
    assert cap_file.exists()
    cap_text = cap_file.read_text(encoding="utf-8")
    assert 'appId: "com.noir.app"' in cap_text
    assert 'appName: "N.O.I.R."' in cap_text

    # 2. Android Manifest
    manifest_file = MOBILE_DIR / "android" / "app" / "src" / "main" / "AndroidManifest.xml"
    assert manifest_file.exists()
    manifest_text = manifest_file.read_text(encoding="utf-8")
    assert "android.permission.INTERNET" in manifest_text
    assert "android.permission.RECORD_AUDIO" in manifest_text
    assert ".MainActivity" in manifest_text

    # 3. Android build.gradle
    gradle_file = MOBILE_DIR / "android" / "app" / "build.gradle"
    assert gradle_file.exists()
    gradle_text = gradle_file.read_text(encoding="utf-8")
    assert 'namespace "com.noir.app"' in gradle_text
    assert "compileSdkVersion 34" in gradle_text

    # 4. Android Strings.xml
    strings_file = MOBILE_DIR / "android" / "app" / "src" / "main" / "res" / "values" / "strings.xml"
    assert strings_file.exists()
    strings_text = strings_file.read_text(encoding="utf-8")
    assert "<string name=\"app_name\">N.O.I.R.</string>" in strings_text


def test_branding_compliance_rule_2():
    """Verify that user-facing client surfaces contain zero OpenJarvis references."""
    check_files = [
        DESKTOP_DIR / "src-tauri" / "tauri.conf.json",
        DESKTOP_DIR / "package.json",
        DESKTOP_DIR / "index.html",
        DESKTOP_DIR / "src" / "components" / "Navigation.tsx",
        MOBILE_DIR / "capacitor.config.ts",
        MOBILE_DIR / "android" / "app" / "src" / "main" / "res" / "values" / "strings.xml",
    ]
    for f in check_files:
        text = f.read_text(encoding="utf-8").lower()
        assert "openjarvis" not in text
        assert "jarvis" not in text
