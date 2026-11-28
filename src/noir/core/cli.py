"""N.O.I.R. Command Line Interface (CLI) with graceful fallback."""

from __future__ import annotations

import sys
import click

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table

    HAS_RICH = True
    console = Console()
except ImportError:
    HAS_RICH = False
    console = None

from noir.core.version import SYSTEM_NAME, FULL_NAME, __version__
from noir.core.config import NoirConfig, get_config_file
from noir.core.health import get_system_health


def _print_panel(text: str, title: str = "") -> None:
    if HAS_RICH and console:
        console.print(Panel(text, title=title, border_style="cyan"))
    else:
        border = "=" * 50
        print(f"\n{border}\n  {title}\n{border}\n{text}\n{border}\n")


def _print_text(text: str) -> None:
    if HAS_RICH and console:
        console.print(text)
    else:
        # Strip simple rich markup tags for clean console output
        import re
        clean = re.sub(r"\[/?[\w\s=]+\]", "", text)
        print(clean)


@click.group(invoke_without_command=True)
@click.pass_context
@click.option("--version", "-v", is_flag=True, help="Show N.O.I.R. version")
def main(ctx: click.Context, version: bool) -> None:
    """N.O.I.R. — Neural Orchestration, Intelligence & Response."""
    if version:
        _print_text(f"[bold cyan]{SYSTEM_NAME}[/bold cyan] v{__version__} — {FULL_NAME}")
        return

    if ctx.invoked_subcommand is None:
        _print_panel(
            f"{SYSTEM_NAME} v{__version__}\n"
            f"{FULL_NAME}\n\n"
            f"Autonomous Hybrid Multi-Agent AI Ecosystem\n"
            f"Run 'noir --help' for available commands.",
            title="Obsidian Aura",
        )


@main.command()
def status() -> None:
    """Check N.O.I.R. system and hardware status."""
    health = get_system_health()
    config = NoirConfig.load()

    if HAS_RICH and console:
        table = Table(title=f"{SYSTEM_NAME} System Status", border_style="cyan")
        table.add_column("Metric", style="cyan", no_wrap=True)
        table.add_column("Status / Value", style="white")

        table.add_row("Version", f"v{__version__}")
        table.add_row("Security Mode", config.system.security_mode.upper())
        table.add_row("Default Engine", config.engine.default.upper())
        table.add_row("Default Model", config.engine.default_model)
        table.add_row("CPU Load", f"{health['cpu_percent']}%")
        table.add_row(
            "RAM Available",
            f"{health['ram']['available_gb']} GB / {health['ram']['total_gb']} GB ({health['ram']['used_percent']}% used)",
        )
        table.add_row(
            "Disk C: Free",
            f"{health['disk_c']['free_gb']} GB free of {health['disk_c']['total_gb']} GB",
        )
        table.add_row("Zero Paid API Policy", "[bold green]ENFORCED (100% Free / Local)[/bold green]")
        table.add_row("First-Party API", "[bold green]OWNED & CONTROLLED[/bold green]")
        console.print(table)
    else:
        print(f"\n--- {SYSTEM_NAME} System Status ---")
        print(f"Version: v{__version__}")
        print(f"Security Mode: {config.system.security_mode.upper()}")
        print(f"Default Engine: {config.engine.default.upper()}")
        print(f"Default Model: {config.engine.default_model}")
        print(f"CPU Load: {health['cpu_percent']}%")
        print(f"RAM Available: {health['ram']['available_gb']} GB / {health['ram']['total_gb']} GB")
        print(f"Disk C: Free: {health['disk_c']['free_gb']} GB")
        print("Zero Paid API Policy: ENFORCED (100% Free / Local)")
        print("First-Party API: OWNED & CONTROLLED\n")


@main.command()
def doctor() -> None:
    """Perform diagnostic health and dependency checks."""
    _print_text(f"[bold cyan]Running {SYSTEM_NAME} Doctor diagnostics...[/bold cyan]\n")

    checks = [
        ("Configuration File", get_config_file().exists(), str(get_config_file())),
        ("Python Runtime >= 3.11", sys.version_info >= (3, 11), f"Python {sys.version.split()[0]}"),
    ]

    import shutil
    has_git = shutil.which("git") is not None
    checks.append(("Git Version Control", has_git, "Found" if has_git else "Not found"))

    vm = get_system_health()["ram"]
    checks.append(
        ("RAM Headroom Check", vm["available_gb"] >= 1.0, f"{vm['available_gb']} GB available")
    )

    if HAS_RICH and console:
        table = Table(title="Diagnostic Results", border_style="magenta")
        table.add_column("Check", style="white")
        table.add_column("Result", style="bold")
        table.add_column("Details", style="dim")

        for name, passed, detail in checks:
            result_str = "[green]PASS[/green]" if passed else "[red]FAIL[/red]"
            table.add_row(name, result_str, detail)

        console.print(table)
    else:
        print("--- Diagnostic Results ---")
        for name, passed, detail in checks:
            result_str = "PASS" if passed else "FAIL"
            print(f"[{result_str}] {name}: {detail}")
        print()


@main.command()
@click.option("--host", default="127.0.0.1", help="API host interface")
@click.option("--port", default=8000, help="API server port")
def serve(host: str, port: int) -> None:
    """Launch the local First-Party API server."""
    _print_text(f"[bold cyan]Starting {SYSTEM_NAME} First-Party API on {host}:{port}...[/bold cyan]")
    try:
        import uvicorn
        from noir.api.app import create_app
        app = create_app()
        uvicorn.run(app, host=host, port=port)
    except ImportError as e:
        _print_text(f"[bold red]Failed to launch server (missing dependency):[/bold red] {e}")


if __name__ == "__main__":
    main()
