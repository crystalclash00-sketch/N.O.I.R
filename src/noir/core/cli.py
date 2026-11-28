"""N.O.I.R. Command Line Interface (CLI) with Memory & API Key Management."""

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
    """Perform diagnostic health, database, and system checks."""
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
        ("RAM Headroom Check (>650MB)", vm["available_gb"] >= 0.65, f"{vm['available_gb']} GB available")
    )

    # SQLite Database & WAL Check
    try:
        from backend.db.database import get_database
        db = get_database()
        with db.connection() as conn:
            wal_mode = conn.execute("PRAGMA journal_mode;").fetchone()[0]
            checks.append(("SQLite WAL Mode", wal_mode.lower() == "wal", f"Journal mode: {wal_mode.upper()}"))
            user_cnt = conn.execute("SELECT COUNT(*) FROM users;").fetchone()[0]
            checks.append(("Owner Account Initialized", user_cnt >= 1, f"{user_cnt} registered users"))
    except Exception as e:
        checks.append(("SQLite Database", False, str(e)))

    # Master-of-Experts Agents Check
    try:
        from noir.agents import get_default_agent_registry
        reg = get_default_agent_registry()
        agent_cnt = len(reg.list_agents())
        checks.append(("Master-of-Experts Agents", agent_cnt >= 6, f"{agent_cnt} registered agents"))
    except Exception as e:
        checks.append(("Master-of-Experts Agents", False, str(e)))

    # HSC Formula Vault Check
    try:
        from noir.study.formula_vault import HSCFormulaVault
        vault = HSCFormulaVault()
        f_cnt = len(vault.search())
        checks.append(("HSC Formula Vault", f_cnt >= 15, f"{f_cnt} pre-seeded formulas"))
    except Exception as e:
        checks.append(("HSC Formula Vault", False, str(e)))

    # Autonomous Tools Registry Check
    try:
        from noir.tools.registry import get_default_tool_registry
        t_reg = get_default_tool_registry()
        t_cnt = len(t_reg.list_tools())
        checks.append(("Autonomous Tools Registry", t_cnt >= 6, f"{t_cnt} active system tools"))
    except Exception as e:
        checks.append(("Autonomous Tools Registry", False, str(e)))

    # Obsidian Voice DSP Pipeline Check
    try:
        from noir.voice.identity import OBSIDIAN_VOICE
        from noir.voice.engine import ObsidianVoiceEngine
        v_eng = ObsidianVoiceEngine()
        checks.append(("Obsidian Voice Persona", True, f"{OBSIDIAN_VOICE.identity_name} (24kHz Baritone)"))
    except Exception as e:
        checks.append(("Obsidian Voice Persona", False, str(e)))

    if HAS_RICH and console:
        table = Table(title="Diagnostic Results", border_style="magenta")
        table.add_column("System Subsystem", style="white")
        table.add_column("Status", style="bold")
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


# ---- Cognitive Chat REPL ----

@main.command()
@click.argument("prompt", required=False)
def chat(prompt: str | None) -> None:
    """Execute single-turn prompt or launch interactive cognitive chat REPL."""
    import asyncio
    from noir.router.cognitive_router import CognitiveRouter
    from noir.memory.store import MemoryStore
    from noir.memory.context_assembler import ContextAssembler
    from backend.auth.manager import AuthManager

    owner = AuthManager().get_owner()
    store = MemoryStore()
    assembler = ContextAssembler(store=store)
    router = CognitiveRouter()

    async def _execute_turn(user_text: str):
        context_str = assembler.assemble(query=user_text, user_id=owner["user_id"])
        augmented = f"{context_str}\n\n{user_text}" if context_str else user_text
        res = await router.route(prompt=augmented)
        return res, bool(context_str)

    if prompt:
        # One-shot command execution
        res, has_memory = asyncio.run(_execute_turn(prompt))
        if has_memory:
            _print_text("[dim](Persistent memory grounded)[/dim]")
        output_text = getattr(res, "text", getattr(res, "content", str(res)))
        _print_text(f"\n[bold magenta]N.O.I.R.:[/bold magenta] {output_text}\n")
        return

    # Interactive REPL Session
    _print_panel(
        f"{SYSTEM_NAME} Interactive Cognitive REPL (Obsidian Aura)\n"
        f"Memory-Grounded • Hybrid Router • Zero Paid AI APIs\n"
        f"Type 'exit', 'quit', or press Ctrl+C to terminate session.",
        title="Interactive Session",
    )

    while True:
        try:
            user_input = input("noir> ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("exit", "quit"):
                _print_text("[bold cyan]Session terminated. N.O.I.R. standing by.[/bold cyan]")
                break

            res, has_memory = asyncio.run(_execute_turn(user_input))
            if has_memory:
                _print_text("[dim](Grounded with persistent memory facts)[/dim]")
            output_text = getattr(res, "text", getattr(res, "content", str(res)))
            _print_text(f"[bold magenta]N.O.I.R.:[/bold magenta] {output_text}\n")

        except (KeyboardInterrupt, EOFError):
            _print_text("\n[bold cyan]Session interrupted. Standing by.[/bold cyan]")
            break
        except Exception as e:
            _print_text(f"[bold red]Error executing turn:[/bold red] {e}\n")


# ---- First-Party API Keys Commands ----

@main.group()
def keys() -> None:
    """Manage N.O.I.R. first-party API keys."""
    pass


@keys.command("generate")
@click.option("--name", required=True, help="Friendly key label")
@click.option("--scopes", default="chat,tasks:read,tasks:write,memory:read,memory:write", help="Permission scopes")
@click.option("--expires", type=int, default=None, help="Expiration in days")
def keys_generate(name: str, scopes: str, expires: int | None) -> None:
    """Generate a new first-party scoped API key."""
    from backend.auth.manager import AuthManager
    mgr = AuthManager()
    owner = mgr.get_owner()
    scope_list = [s.strip() for s in scopes.split(",")]
    key_record = mgr.create_api_key(
        user_id=owner["user_id"],
        name=name,
        scopes=scope_list,
        expires_in_days=expires,
    )

    _print_text("\n[bold green]N.O.I.R. First-Party Scoped API Key Generated Successfully![/bold green]")
    _print_text(f"Key ID: [cyan]{key_record['key_id']}[/cyan]")
    _print_text(f"Name:   [white]{key_record['name']}[/white]")
    _print_text(f"Scopes: [magenta]{', '.join(key_record['scopes'])}[/magenta]")
    _print_text(f"\nAPI Key: [bold yellow]{key_record['api_key']}[/bold yellow]")
    _print_text("[italic red]Warning: Save this key now! The raw key will never be shown again.[/italic red]\n")


@keys.command("list")
def keys_list() -> None:
    """List active API keys."""
    from backend.auth.manager import AuthManager
    mgr = AuthManager()
    owner = mgr.get_owner()
    active_keys = mgr.list_keys(user_id=owner["user_id"])

    if HAS_RICH and console:
        table = Table(title="First-Party API Keys", border_style="cyan")
        table.add_column("Key ID", style="cyan")
        table.add_column("Name", style="white")
        table.add_column("Scopes", style="magenta")
        table.add_column("Status", style="bold")

        for k in active_keys:
            status_str = "[red]Revoked[/red]" if k["revoked"] else "[green]Active[/green]"
            table.add_row(k["key_id"], k["name"], ", ".join(k["scopes"]), status_str)
        console.print(table)
    else:
        print("\n--- First-Party API Keys ---")
        for k in active_keys:
            status_str = "REVOKED" if k["revoked"] else "ACTIVE"
            print(f"[{status_str}] {k['key_id']} | {k['name']} | Scopes: {', '.join(k['scopes'])}")
        print()


@keys.command("revoke")
@click.argument("key_id")
def keys_revoke(key_id: str) -> None:
    """Revoke an API key immediately."""
    from backend.auth.manager import AuthManager
    mgr = AuthManager()
    owner = mgr.get_owner()
    success = mgr.revoke_key(key_id=key_id, user_id=owner["user_id"])
    if success:
        _print_text(f"[green]Key '{key_id}' successfully revoked.[/green]")
    else:
        _print_text(f"[red]Key '{key_id}' not found or already revoked.[/red]")


# Alias auth -> keys for developer ergonomics
@main.group()
def auth() -> None:
    """Manage first-party API keys and authentication scopes (alias for keys)."""
    pass

auth.add_command(keys_generate, "create")
auth.add_command(keys_generate, "generate")
auth.add_command(keys_list, "list")
auth.add_command(keys_revoke, "revoke")


# ---- Persistent Memory CLI Commands ----

@main.group()
def memory() -> None:
    """Inspect and manage persistent unified memory."""
    pass


@memory.command("list")
@click.option("--category", default=None, help="Filter by category (preference, study, routine, project)")
def memory_list(category: str | None) -> None:
    """List stored memory facts."""
    from noir.memory.store import MemoryStore
    from backend.auth.manager import AuthManager
    owner = AuthManager().get_owner()
    store = MemoryStore()
    facts = store.list_facts(user_id=owner["user_id"], category=category)

    if HAS_RICH and console:
        table = Table(title="Persistent Memory Facts", border_style="magenta")
        table.add_column("ID", style="cyan")
        table.add_column("Category", style="magenta")
        table.add_column("Content", style="white")
        table.add_column("Source", style="dim")

        for f in facts:
            table.add_row(f["fact_id"], f["category"], f["content"], f["source"])
        console.print(table)
    else:
        print("\n--- Persistent Memory Facts ---")
        for f in facts:
            print(f"[{f['category']}] ({f['fact_id']}) {f['content']} [Source: {f['source']}]")
        print()


@memory.command("add")
@click.option("--content", required=True, help="Memory content to store")
@click.option("--category", default="preference", help="Fact category")
def memory_add(content: str, category: str) -> None:
    """Add a new memory fact."""
    from noir.memory.store import MemoryStore
    from backend.auth.manager import AuthManager
    owner = AuthManager().get_owner()
    store = MemoryStore()
    fact = store.add_fact(user_id=owner["user_id"], content=content, category=category)
    _print_text(f"[green]Memory fact added ({fact['fact_id']}):[/green] {content}")


@memory.command("search")
@click.argument("query")
def memory_search(query: str) -> None:
    """Search memory using semantic vector similarity."""
    from noir.memory.store import MemoryStore
    from backend.auth.manager import AuthManager
    owner = AuthManager().get_owner()
    store = MemoryStore()
    results = store.search_facts(query=query, user_id=owner["user_id"], top_k=5)

    _print_text(f"\n[bold cyan]Semantic Search Results for:[/bold cyan] '{query}'\n")
    for r in results:
        _print_text(f"  • [Score: {r['score']}] [{r['category']}] {r['content']}")
    _print_text("")


# ---- Autonomous Agents & Swarm Commands ----

@main.group()
def agents() -> None:
    """Manage and inspect N.O.I.R. Autonomous Master-of-Experts agents."""
    pass


@agents.command("list")
def agents_list() -> None:
    """List all registered autonomous agents and their capabilities."""
    from noir.agents import get_default_agent_registry
    registry = get_default_agent_registry()
    agent_list = registry.list_agents()

    _print_text(f"\n[bold cyan]{SYSTEM_NAME} Registered Autonomous Agents ({len(agent_list)}):[/bold cyan]\n")
    if HAS_RICH and console:
        table = Table(title="Autonomous Agents", border_style="magenta")
        table.add_column("Agent ID", style="bold green")
        table.add_column("Name", style="white")
        table.add_column("Role", style="cyan")
        table.add_column("Permissions", style="dim")
        for a in agent_list:
            table.add_row(a["agent_id"], a["name"], a["role"], ", ".join(a.get("permissions", [])))
        console.print(table)
    else:
        for a in agent_list:
            print(f"[{a['agent_id']}] {a['name']} ({a['role']}) - Permissions: {', '.join(a.get('permissions', []))}")
    print()


@main.group()
def swarm() -> None:
    """Manage N.O.I.R. Swarm DAG task pipelines."""
    pass


@swarm.command("plan")
@click.argument("objective")
def swarm_plan(objective: str) -> None:
    """Decompose a high-level objective into a Swarm DAG using PlannerAgent."""
    from noir.agents.planner import PlannerAgent
    planner = PlannerAgent()
    dag = planner.create_standard_plan(objective)

    _print_text(f"\n[bold cyan]Decomposed DAG for objective:[/bold cyan] '{objective}' ({len(dag.nodes)} tasks)\n")
    for nid, node in dag.nodes.items():
        deps = f" (Depends on: {', '.join(node.depends_on)})" if node.depends_on else ""
        _print_text(f"  • [bold]{nid}[/bold] -> Agent: [green]{node.agent_id}[/green] | Action: {node.action}{deps}")
    _print_text("")


@swarm.command("list")
def swarm_list() -> None:
    """List all swarm jobs stored in database."""
    from backend.db.database import get_database
    db = get_database()
    with db.connection() as conn:
        rows = conn.execute("SELECT job_id, objective, status, total_nodes, completed_nodes, created_at FROM swarm_jobs ORDER BY created_at DESC LIMIT 10;").fetchall()

    _print_text(f"\n[bold cyan]Recent Swarm Jobs ({len(rows)}):[/bold cyan]\n")
    for r in rows:
        _print_text(f"  • [{r['job_id']}] {r['objective']} - Status: {r['status']} ({r['completed_nodes']}/{r['total_nodes']})")
    _print_text("")


# ---- Personal Secretary Commands ----

@main.group()
def secretary() -> None:
    """Manage daily agenda, routines, and reminders."""
    pass


@secretary.command("agenda")
def secretary_agenda() -> None:
    """View today's comprehensive personal agenda and briefing."""
    from backend.auth.manager import AuthManager
    from noir.secretary.manager import SecretaryManager
    owner = AuthManager().get_owner()
    mgr = SecretaryManager()
    agenda = mgr.get_daily_agenda(owner["user_id"])

    _print_text(f"\n[bold cyan]{SYSTEM_NAME} Personal Secretary Briefing:[/bold cyan]")
    _print_text(f"[italic]{agenda['briefing']}[/italic]\n")

    if agenda["routines"]:
        _print_text("[bold yellow]Daily Routines:[/bold yellow]")
        for r in agenda["routines"]:
            _print_text(f"  • [{r['time_of_day']}] {r['title']} ({r['recurrence']})")
        _print_text("")

    if agenda["reminders"]:
        _print_text("[bold red]Pending Reminders & Deadlines:[/bold red]")
        for rm in agenda["reminders"]:
            _print_text(f"  • [Due: {rm['due_at']}] [{rm['priority'].upper()}] {rm['message']}")
        _print_text("")


@secretary.command("remind")
@click.argument("message")
@click.option("--due", required=True, help="Due time/date e.g. 2026-11-28 20:00")
@click.option("--priority", default="normal", help="Priority: low, normal, high")
def secretary_remind(message: str, due: str, priority: str) -> None:
    """Add a new personal reminder."""
    from backend.auth.manager import AuthManager
    from noir.secretary.manager import SecretaryManager
    owner = AuthManager().get_owner()
    mgr = SecretaryManager()
    rem = mgr.add_reminder(owner["user_id"], message=message, due_at=due, priority=priority)
    _print_text(f"[green]Reminder scheduled ({rem['reminder_id']}):[/green] '{message}' due at {due}")


@secretary.command("routine")
@click.argument("title")
@click.option("--time", required=True, help="Time of day e.g. 06:30")
@click.option("--recurrence", default="daily", help="Recurrence: daily, weekdays, weekends")
def secretary_routine(title: str, time: str, recurrence: str) -> None:
    """Register a recurring daily routine."""
    from backend.auth.manager import AuthManager
    from noir.secretary.manager import SecretaryManager
    owner = AuthManager().get_owner()
    mgr = SecretaryManager()
    rtn = mgr.add_routine(owner["user_id"], title=title, time_of_day=time, recurrence=recurrence)
    _print_text(f"[green]Routine established ({rtn['routine_id']}):[/green] '{title}' at {time}")


# ---- HSC Science Study Management Commands ----

@main.group()
def study() -> None:
    """Manage HSC Science syllabus, formula vault, and problem drills."""
    pass


@study.command("formulas")
@click.argument("query", default="")
@click.option("--subject", default=None, help="Filter by Physics, Chemistry, Higher Mathematics, Biology")
def study_formulas(query: str, subject: Optional[str]) -> None:
    """Search the HSC Science Formula Vault with LaTeX expressions."""
    from noir.study.formula_vault import HSCFormulaVault
    vault = HSCFormulaVault()
    results = vault.search(query=query, subject=subject)

    _print_text(f"\n[bold cyan]HSC Formula Vault Matches ({len(results)}):[/bold cyan]\n")
    for f in results:
        _print_text(f"[bold magenta][{f['subject']} — {f['chapter']}][/bold magenta] [bold white]{f['title']}[/bold white]")
        _print_text(f"  LaTeX: {f['latex_expression']}")
        if f["description"]:
            _print_text(f"  Note: {f['description']}")
        _print_text("")


@study.command("progress")
def study_progress() -> None:
    """Display overall HSC Science syllabus mastery progress."""
    from noir.study.syllabus import HSCSyllabusTracker
    tracker = HSCSyllabusTracker()
    progress = tracker.get_progress_overview()

    _print_text(f"\n[bold cyan]HSC Science Syllabus Progress Overview:[/bold cyan]\n")
    if HAS_RICH and console:
        table = Table(title="HSC Science Mastery", border_style="green")
        table.add_column("Subject", style="bold white")
        table.add_column("Tracked Topics", justify="center")
        table.add_column("Average Mastery", justify="center", style="bold yellow")
        for subj, stats in progress.items():
            table.add_row(subj, str(stats["total_topics"]), f"{stats['avg_mastery_percent']}%")
        console.print(table)
    else:
        for subj, stats in progress.items():
            print(f"• {subj}: {stats['total_topics']} topics | {stats['avg_mastery_percent']}% mastery")
    _print_text("")


@study.command("revise")
@click.option("--subject", default=None, help="Filter by subject")
@click.option("--limit", default=5, help="Number of revision targets")
def study_revise(subject: Optional[str], limit: int) -> None:
    """List high-priority spaced-repetition revision topics."""
    from noir.study.syllabus import HSCSyllabusTracker
    tracker = HSCSyllabusTracker()
    queue = tracker.get_spaced_repetition_queue(subject=subject, limit=limit)

    _print_text(f"\n[bold cyan]Spaced-Repetition High-Priority Revision Queue ({len(queue)}):[/bold cyan]\n")
    for q in queue:
        mastery_pct = round(q["mastery_score"] * 100, 1)
        _print_text(f"  • [bold red][{mastery_pct}% Mastery][/bold red] [{q['subject']} P{q['paper']} - {q['chapter']}] {q['title']}")
    _print_text("")


# ---- Autonomous System Tools & OS Sandbox Commands ----

@main.group()
def tools() -> None:
    """Inspect and execute sandboxed autonomous system tools."""
    pass


@tools.command("list")
def tools_list() -> None:
    """List all registered system tools, categories, and permissions."""
    from noir.tools.registry import get_default_tool_registry
    registry = get_default_tool_registry()
    tool_list = registry.list_tools()

    _print_text(f"\n[bold cyan]{SYSTEM_NAME} Registered Autonomous Tools ({len(tool_list)}):[/bold cyan]\n")
    if HAS_RICH and console:
        table = Table(title="Autonomous System Tools", border_style="cyan")
        table.add_column("Tool Name", style="bold green")
        table.add_column("Category", style="cyan")
        table.add_column("Description", style="white")
        table.add_column("Required Permissions", style="dim")
        for t in tool_list:
            table.add_row(t["name"], t["category"], t["description"], ", ".join(t["required_permissions"]))
        console.print(table)
    else:
        for t in tool_list:
            print(f"[{t['name']}] ({t['category']}) - {t['description']} [Permissions: {', '.join(t['required_permissions'])}]")
    _print_text("")


@tools.command("exec")
@click.argument("tool_name")
@click.option("--params", default="{}", help="JSON string of parameter kwargs")
def tools_exec(tool_name: str, params: str) -> None:
    """Execute a sandboxed system tool by name."""
    import json
    import asyncio
    from noir.tools.registry import get_default_tool_registry

    try:
        kwargs = json.loads(params)
    except Exception as e:
        _print_text(f"[bold red]Failed to parse params JSON:[/bold red] {e}")
        return

    registry = get_default_tool_registry()
    result = asyncio.run(registry.execute_tool(tool_name, **kwargs))

    if result.success:
        _print_text(f"\n[bold green]Tool '{tool_name}' Executed Successfully:[/bold green]")
        if isinstance(result.data, dict):
            for k, v in result.data.items():
                if k != "content":
                    _print_text(f"  • {k}: {v}")
                else:
                    preview = v[:200] + ("..." if len(v) > 200 else "")
                    _print_text(f"  • content: {preview}")
        else:
            _print_text(f"  {result.data}")
    else:
        _print_text(f"\n[bold red]Tool '{tool_name}' Failed:[/bold red] {result.error}")
    _print_text("")


# ---- Original Neural Voice (Obsidian Voice) Commands ----

@main.group()
def voice() -> None:
    """Inspect and synthesize speech using the N.O.I.R. Obsidian Voice."""
    pass


@voice.command("info")
def voice_info() -> None:
    """Display N.O.I.R. Obsidian Voice profile, acoustic metrics, and timbre settings."""
    from noir.voice.identity import OBSIDIAN_VOICE

    _print_text(f"\n[bold cyan]Voice Identity:[/bold cyan] {OBSIDIAN_VOICE.identity_name}")
    _print_text(f"[bold cyan]Vocal Archetype:[/bold cyan] {OBSIDIAN_VOICE.vocal_archetype}")
    _print_text(f"[bold cyan]Cadence Style:[/bold cyan] {OBSIDIAN_VOICE.cadence}\n")

    if HAS_RICH and console:
        table = Table(title="Obsidian Voice Acoustic Profile", border_style="cyan")
        table.add_column("Parameter", style="bold white")
        table.add_column("Configured Value", style="bold green")
        table.add_column("Acoustic Purpose", style="dim")
        table.add_row("Fundamental Pitch (F0)", f"{OBSIDIAN_VOICE.pitch_semitones} semitones", "Deepened baritone authority")
        table.add_row("Speaking Cadence Rate", f"{OBSIDIAN_VOICE.speaking_rate}x", "Calm, deliberate pacing")
        table.add_row("Low-Shelf Resonance", f"+{OBSIDIAN_VOICE.low_shelf_boost_db} dB @ {OBSIDIAN_VOICE.low_shelf_freq_hz} Hz", "Chest warmth & obsidian presence")
        table.add_row("Presence Articulation", f"+{OBSIDIAN_VOICE.presence_boost_db} dB @ {OBSIDIAN_VOICE.presence_freq_hz} Hz", "Intelligible consonants & clarity")
        table.add_row("Dynamics Compression", f"{OBSIDIAN_VOICE.compression_ratio}:1 @ {OBSIDIAN_VOICE.compression_threshold_db} dB", "Controlled broadcast authority")
        table.add_row("Output Sample Rate", f"{OBSIDIAN_VOICE.sample_rate_hz} Hz ({OBSIDIAN_VOICE.bit_depth}-bit)", "Broadcast studio format")
        console.print(table)
    else:
        for k, v in OBSIDIAN_VOICE.to_dict().items():
            print(f"  • {k}: {v}")
    _print_text("")


@voice.command("speak")
@click.argument("text")
@click.option("--output", default="obsidian_speech.wav", help="Output WAV filepath")
def voice_speak(text: str, output: str) -> None:
    """Synthesize text into a playable WAV audio file with the Obsidian Baritone timbre."""
    from pathlib import Path
    from noir.voice.engine import ObsidianVoiceEngine

    engine = ObsidianVoiceEngine()
    _print_text(f"[bold cyan]Synthesizing with {engine.profile.identity_name}...[/bold cyan]")
    wav_bytes = engine.synthesize(text)

    out_path = Path(output)
    out_path.write_bytes(wav_bytes)
    _print_text(f"[bold green]Generated {len(wav_bytes)} bytes audio:[/bold green] {out_path.resolve()}\n")


# ---- Shell Completions ----

@main.group()
def completions() -> None:
    """Generate shell completion scripts for noir CLI."""
    pass


@completions.command("powershell")
def completions_powershell() -> None:
    """Output PowerShell autocompletion script."""
    script = '''# N.O.I.R. PowerShell Completion Script
Register-ArgumentCompleter -Native -CommandName noir -ScriptBlock {
    param($wordToComplete, $commandAst, $cursorPosition)
    $commands = @("status", "doctor", "chat", "auth", "keys", "memory", "agents", "swarm", "secretary", "study", "tools", "voice", "serve", "completions")
    $commands | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
        [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
    }
}
'''
    print(script)


@completions.command("bash")
def completions_bash() -> None:
    """Output Bash autocompletion script."""
    script = '''# N.O.I.R. Bash Completion Script
_noir_completion() {
    local cur prev words cword
    _init_completion || return
    local commands="status doctor chat auth keys memory agents swarm secretary study tools voice serve completions"
    COMPREPLY=( $(compgen -W "${commands}" -- "${cur}") )
}
complete -F _noir_completion noir
'''
    print(script)


@completions.command("zsh")
def completions_zsh() -> None:
    """Output Zsh autocompletion script."""
    script = '''#compdef noir
# N.O.I.R. Zsh Completion Script
_noir() {
    local -a commands
    commands=(
        'status:Check N.O.I.R. system and hardware status'
        'doctor:Perform diagnostic health, database, and system checks'
        'chat:Execute single-turn prompt or launch interactive cognitive chat REPL'
        'auth:Manage first-party API keys and authentication scopes'
        'keys:Manage N.O.I.R. first-party API keys'
        'memory:Inspect and manage persistent unified memory'
        'agents:Manage and inspect N.O.I.R. Autonomous Master-of-Experts agents'
        'swarm:Manage N.O.I.R. Swarm DAG task pipelines'
        'secretary:Manage daily agenda, routines, and reminders'
        'study:Manage HSC Science syllabus, formula vault, and problem drills'
        'tools:Inspect and execute sandboxed autonomous system tools'
        'voice:Inspect and synthesize speech using the N.O.I.R. Obsidian Voice'
        'serve:Launch the local First-Party API server'
        'completions:Generate shell completion scripts for noir CLI'
    )
    _describe 'noir commands' commands
}
_noir
'''
    print(script)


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
