"""MAXAPI CLI entrypoint.

Predictable exit codes (per M1 review):
- version  -> 0 always
- health   -> 0 if ReadinessReport.ok, else 1
- migrate  -> 0 success, 1 on MigrationError, 2 on unexpected error
- root (interactive) -> 0 on clean exit, 1 on blocking readiness failure,
                        2 on unexpected error
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import difflib

import click
import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from maxapi import __version__
from maxapi.core.config import AppConfig, ensure_dirs
from maxapi.core.exceptions import MigrationError, MaxApiError
from maxapi.core.logging import configure_logging, shutdown_logging
from maxapi.core.readiness import (
    ReadinessReport,
    ReadinessStatus,
    run_readiness_checks,
)
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import CURRENT_SCHEMA_VERSION, init_database
from maxapi.ui.banner import render_banner
from maxapi.ui.menu import run_main_menu

_COMMANDS = [
    "version", "health", "migrate", "inventory", "coverage", "history",
    "guide", "quickstart",
]


def _suggest(name: str) -> list[str]:
    """Closest command names for a typo (difflib)."""
    return difflib.get_close_matches(name, _COMMANDS, n=3, cutoff=0.5)


class _FriendlyGroup(typer.core.TyperGroup):
    """Click Group that adds 'did you mean...' on unknown commands."""

    def resolve_command(self, ctx, args):
        try:
            return super().resolve_command(ctx, args)
        except click.UsageError as exc:
            if args:
                sugg = _suggest(args[0])
                if sugg:
                    hint = " Did you mean: " + ", ".join(f"'{s}'" for s in sugg) + "?"
                    exc.message = (exc.message or "") + hint
                    exc.format_message = lambda m=exc.message: m  # noqa: E731
                    exc.ctx = None
            raise


app = typer.Typer(
    name="maxapi", cls=_FriendlyGroup,
    help=(
        "[bold cyan]MAXAPI[/bold cyan] — Automated API Security Assessment Platform\n\n"
        "Discover · Assess · Verify · Report.\n\n"
        "[dim]Run [bold]maxapi[/bold] with no arguments for the interactive menu,\n"
        "or [bold]maxapi guide[/bold] for a 30-second walkthrough.[/dim]"
    ),
    add_completion=False,
    no_args_is_help=False,
    rich_markup_mode="rich",
    epilog=(
        "[bold]Examples:[/bold]\n"
        "  maxapi health               check system readiness\n"
        "  maxapi guide                friendly first-run walkthrough\n"
        "  maxapi inventory <id>       list operations for an assessment\n"
        "  maxapi coverage <id>        coverage score + gap analysis\n"
        "  maxapi history <id>         run history\n"
        "  maxapi --version            show version"
    ),
)


def _friendly_error(console: Console, title: str, exc: Exception,
                    hint: str | None = None) -> None:
    """Print a red error panel — NEVER a traceback for expected errors."""
    console.print(Panel(
        f"[red]{title}[/red]\n"
        f"[dim]{type(exc).__name__}: {exc}[/dim]"
        + (f"\n[yellow]hint:[/yellow] {hint}" if hint else ""),
        border_style="red",
        title="⚠ error",
    ))


def _bootstrap() -> tuple[AppConfig, logging.Logger, Console]:
    """Common setup for every command: config, dirs, logging, console."""
    config = AppConfig.from_env()
    ensure_dirs(config)
    logger = configure_logging(config.log_dir)
    return config, logger, Console()


def _render_readiness(console: Console, report: ReadinessReport) -> None:
    """Print each check with its status color. Shows READY / DEGRADED / FAILED."""
    colors = {
        ReadinessStatus.READY: "green",
        ReadinessStatus.DEGRADED: "yellow",
        ReadinessStatus.FAILED: "red",
    }
    for check in report.checks:
        color = colors[check.status]
        console.print(
            f"[{color}]{check.status.value:>8}[/{color}]  "
            f"{check.name:<14} [dim]({check.kind})[/dim]  {check.detail}"
        )
        if check.repair_hint:
            console.print(f"          [dim]hint: {check.repair_hint}[/dim]")


def _summary_line(console: Console, report: ReadinessReport) -> None:
    if report.ok and not report.degraded:
        console.print("\n[green]Overall: READY[/green]")
    elif report.ok and report.degraded:
        n = len(report.degraded)
        console.print(f"\n[yellow]Overall: READY with {n} degraded check(s)[/yellow]")
    else:
        n = len(report.blocking)
        console.print(f"\n[red]Overall: FAILED ({n} blocking issue(s))[/red]")


# ── root / interactive ──────────────────────────────────────

@app.callback(invoke_without_command=True)
def _root(
    ctx: typer.Context,
    version_flag: bool = typer.Option(
        False, "--version", "-V", help="Show version and exit.",
        is_eager=True,
    ),
) -> None:
    if version_flag:
        typer.echo(f"maxapi {__version__}")
        raise typer.Exit(code=0)
    if ctx.invoked_subcommand is not None:
        return

    try:
        config, _logger, console = _bootstrap()
    except Exception as exc:  # noqa: BLE001
        Console().print(f"[red]startup failed: {type(exc).__name__}: {exc}[/red]")
        raise typer.Exit(code=2)

    render_banner(console)
    report = run_readiness_checks(config, expected_schema_version=CURRENT_SCHEMA_VERSION)
    console.print()
    console.rule("[bold cyan]SYSTEM READINESS[/bold cyan]")
    _render_readiness(console, report)
    _summary_line(console, report)

    if not report.ok:
        console.print(Panel(
            "[red]Blocking issues detected — startup halted.[/red]\n"
            "Resolve the failing checks above and re-run.",
            border_style="red",
        ))
        shutdown_logging()
        raise typer.Exit(code=1)

    # Ensure DB schema is ready before interactive menu.
    engine = None
    try:
        engine = open_engine(config.db_path)
        version = init_database(engine)
        console.print(f"\n[green]Database schema ready (v{version}).[/green]")
    except MigrationError as exc:
        console.print(f"\n[red]Migration error: {exc}[/red]")
        if exc.hint:
            console.print(f"[dim]hint: {exc.hint}[/dim]")
        shutdown_logging()
        raise typer.Exit(code=1)
    except Exception as exc:  # noqa: BLE001
        console.print(f"\n[red]Database setup failed: {type(exc).__name__}: {exc}[/red]")
        shutdown_logging()
        raise typer.Exit(code=2)
    finally:
        if engine is not None:
            engine.dispose()

    # Interactive menu — returns when user exits.
    try:
        run_main_menu(console, config)
    except (KeyboardInterrupt, EOFError):
        console.print("\n[yellow]Goodbye 👋[/yellow]")
    except Exception as exc:  # noqa: BLE001 — never leak a traceback to the user
        _friendly_error(console, "Menu failed", exc,
                        hint="run 'maxapi health' to check the environment")
        raise typer.Exit(code=2)
    finally:
        shutdown_logging()


# ── subcommands ─────────────────────────────────────────────

@app.command("version")
def version() -> None:
    """Print MAXAPI version. Exit 0."""
    typer.echo(f"maxapi {__version__}")


@app.command("health")
def health() -> None:
    """Run readiness checks (non-interactive). Exit 0 if ok, 1 if blocking."""
    config, _logger, console = _bootstrap()
    report = run_readiness_checks(config, expected_schema_version=CURRENT_SCHEMA_VERSION)
    _render_readiness(console, report)
    _summary_line(console, report)
    shutdown_logging()
    raise typer.Exit(code=0 if report.ok else 1)


@app.command("migrate")
def migrate() -> None:
    """Apply database schema migrations. Exit 0 ok, 1 MigrationError, 2 other."""
    config, _logger, console = _bootstrap()
    engine = None
    try:
        engine = open_engine(config.db_path)
        version = init_database(engine)
        typer.echo(f"schema version: {version}")
    except MigrationError as exc:
        console.print(f"[red]Migration error: {exc}[/red]")
        if exc.hint:
            console.print(f"[dim]hint: {exc.hint}[/dim]")
        raise typer.Exit(code=1)
    except MaxApiError as exc:
        console.print(f"[red]{exc.code}: {exc}[/red]")
        if exc.hint:
            console.print(f"[dim]hint: {exc.hint}[/dim]")
        raise typer.Exit(code=2)
    except Exception as exc:  # noqa: BLE001
        console.print(f"[red]unexpected error: {type(exc).__name__}: {exc}[/red]")
        raise typer.Exit(code=2)
    finally:
        if engine is not None:
            engine.dispose()
        shutdown_logging()


# ── Phase 13 — read-only views over the Python API ──────────

@app.command("inventory")
def inventory_cmd(
    assessment_id: str = typer.Argument(..., help="Assessment id"),
) -> None:
    """List operations for an assessment (read-only). Exit 0 ok, 2 error."""
    config, _logger, console = _bootstrap()
    engine = None
    try:
        engine = open_engine(config.db_path)
        from sqlalchemy.orm import Session
        from maxapi.inventory.reconciliation import query_operations
        with Session(engine) as session:
            ops = query_operations(session, assessment_id)
            if not ops:
                console.print(f"[yellow]No operations for assessment {assessment_id}.[/yellow]")
            else:
                console.print(f"[bold]{len(ops)} operation(s) for {assessment_id}:[/bold]")
                for op in ops:
                    console.print(f"  [cyan]{op.method:6}[/cyan] {op.normalized_path}")
    except Exception as exc:  # noqa: BLE001
        _friendly_error(console, "Inventory failed", exc,
                      hint="check the assessment id and run 'maxapi health'")
        raise typer.Exit(code=2)
    finally:
        if engine is not None:
            engine.dispose()
        shutdown_logging()


@app.command("coverage")
def coverage_cmd(
    assessment_id: str = typer.Argument(..., help="Assessment id"),
) -> None:
    """Print coverage intelligence for an assessment (read-only).

    Builds a TestPlan with default preconditions (no role matrix / no
    ownership map) — BOLA/BFLA/authorization tests will show as UNPLANNED
    with their reason. That is the honest state for a CLI with no identity
    config.
    """
    config, _logger, console = _bootstrap()
    engine = None
    try:
        engine = open_engine(config.db_path)
        from sqlalchemy.orm import Session
        from maxapi.inventory.reconciliation import query_operations
        from maxapi.intelligence.planner import build_plan
        from maxapi.intelligence.profiles import ScanProfile
        from maxapi.test_library.registry import build_registry, build_registry_with_fallback
        from maxapi.coverage.intelligence import (
            compute_coverage_gaps,
            compute_coverage_score,
            recommend_coverage_improvements,
        )
        with Session(engine) as session:
            ops = query_operations(session, assessment_id)
            reg = build_registry_with_fallback()
            from maxapi.intelligence.planner import planner_preconditions
            pre = planner_preconditions(session, assessment_id)
            from maxapi.storage.models import Assessment as _A
            _a = session.get(_A, assessment_id)
            _profile_choice = ScanProfile[_a.profile.upper()] if (_a and _a.profile in ('L1','L2','L3','L4')) else ScanProfile.L2
            plan = build_plan(assessment_id, _profile_choice, ops, reg, **pre)
            score = compute_coverage_score(session, assessment_id, plan)
            gaps = compute_coverage_gaps(session, assessment_id, plan)
            recs = recommend_coverage_improvements(gaps)
            console.print(f"[bold]Coverage — {assessment_id}[/bold]")
            console.print(
                f"  score: {score.score:.2%} "
                f"({score.executed} executed / {score.applicable} applicable; "
                f"planned {score.planned}, unplanned {score.unplanned})"
            )
            if score.capped:
                console.print("  [yellow]score capped — some applicable tests were unplanned[/yellow]")
            console.print("  Endpoint coverage does not equal vulnerability coverage.")
            if gaps.unplanned_reasons:
                console.print("  unplanned reasons:")
                for k, v in sorted(gaps.unplanned_reasons.items()):
                    console.print(f"    - {k}: {v}")
            if recs:
                console.print("  top recommendations:")
                for r in recs[:3]:
                    console.print(f"    - [{r.severity}] {r.action} (unblocks {r.unblocks_count})")
    except Exception as exc:  # noqa: BLE001
        _friendly_error(console, "Coverage failed", exc,
                      hint="check the assessment id and run 'maxapi health'")
        raise typer.Exit(code=2)
    finally:
        if engine is not None:
            engine.dispose()
        shutdown_logging()


@app.command("history")
def history_cmd(
    assessment_id: str = typer.Argument(..., help="Assessment id"),
) -> None:
    """List assessment runs (read-only). Exit 0 ok, 2 error."""
    config, _logger, console = _bootstrap()
    engine = None
    try:
        engine = open_engine(config.db_path)
        from sqlalchemy.orm import Session
        from maxapi.storage.history import list_runs
        with Session(engine) as session:
            runs = list_runs(session, assessment_id)
            if not runs:
                console.print(f"[yellow]No runs for assessment {assessment_id}.[/yellow]")
            else:
                console.print(f"[bold]{len(runs)} run(s) for {assessment_id}:[/bold]")
                for r in runs:
                    console.print(
                        f"  [cyan]{r.id[:8]}[/cyan] {r.run_label or '-'} "
                        f"status={r.status} exec={r.execution_count} findings={r.finding_count}"
                    )
    except Exception as exc:  # noqa: BLE001
        _friendly_error(console, "History failed", exc,
                      hint="check the assessment id and run 'maxapi health'")
        raise typer.Exit(code=2)
    finally:
        if engine is not None:
            engine.dispose()
        shutdown_logging()


# ── Phase UX — guided first-run walkthrough ─────────────────

_GUIDE = """[bold cyan]Welcome to MAXAPI.[/bold cyan]  Here's how to drive it.

[bold]The 3-step workflow[/bold] (Python API is the source of truth):

  [cyan]1.[/cyan] [bold]Import a spec[/bold] → parse OpenAPI / Postman / HAR / CSV / GraphQL
      [dim]from maxapi.parsers.openapi import parse_openapi
       result = parse_openapi(Path("petstore-openapi.json"))[/dim]

  [cyan]2.[/cyan] [bold]Plan + execute[/bold] → build a TestPlan, run the Executor
      [dim]from maxapi.intelligence.planner import build_plan
       from maxapi.executor.engine import Executor, EngineConfig
       plan = build_plan(assessment_id, profile, ops, registry)
       executor.execute_plan(session, assessment_id, plan, ...)[/dim]

  [cyan]3.[/cyan] [bold]Report + review[/bold] → findings, coverage, evidence
      [dim]from maxapi.reporting.data import build_report_model
       model = build_report_model(session, assessment_id)[/dim]

[bold]CLI shortcuts[/bold] (read-only views over the above):

  maxapi health              [dim]readiness checks[/dim]
  maxapi inventory <id>      [dim]operations for an assessment[/dim]
  maxapi coverage <id>       [dim]coverage score + gap analysis[/dim]
  maxapi history <id>        [dim]run history[/dim]

[bold]Interactive:[/bold] run [bold]maxapi[/bold] with no arguments.

[dim]Honesty note: automated verification emits POTENTIAL at most —
CONFIRMED findings always require human review (confirm_finding).[/dim]"""


@app.command(
    "guide",
    help="[bold cyan]First-run walkthrough[/bold cyan] — what MAXAPI is and how to drive it.",
    epilog="Alias: [bold]maxapi quickstart[/bold]",
)
def guide() -> None:
    """Print the first-run walkthrough (30-second version)."""
    console = Console()
    console.print(Panel(_GUIDE, border_style="cyan", padding=(1, 2)))
    console.print(
        "[dim]Next: try [bold]maxapi health[/bold], or run [bold]maxapi[/bold] "
        "with no arguments for the menu.[/dim]"
    )


@app.command(
    "quickstart",
    help="[bold cyan]Alias[/bold cyan] for [bold]maxapi guide[/bold].",
)
def quickstart() -> None:
    """Alias for guide."""
    guide()


# ── M15 — guided New Assessment workflow (real DB pipeline) ──

_PARSERS = {
    "openapi": ("maxapi.parsers.openapi", "parse_openapi"),
    "postman": ("maxapi.parsers.postman_collection", "parse_postman_collection"),
    "graphql": ("maxapi.parsers.graphql", "parse_graphql"),
    "har": ("maxapi.parsers.har", "parse_har"),
    "csv": ("maxapi.parsers.csv_parser", "parse_csv_inventory"),
    "curl": ("maxapi.parsers.curl", "parse_curl_file"),
    "insomnia": ("maxapi.parsers.insomnia", "parse_insomnia"),
}


def _load_parser(fmt: str):
    import importlib
    key = fmt.lower().strip()
    if key not in _PARSERS:
        return None
    mod_name, fn_name = _PARSERS[key]
    mod = importlib.import_module(mod_name)
    return getattr(mod, fn_name)


def run_assess_workflow(
    *,
    name: str,
    fmt: str,
    file: Path,
    profile: str = "L2",
    report: bool = False,
    console: Console | None = None,
    env_file: str | None = None,
) -> str | None:
    """The New Assessment pipeline as a callable (used by the CLI + the menu).

    Returns the assessment_id on success, None on a handled input error.
    Raises only on unexpected failures (callers wrap with _friendly_error).
    """
    console = console or Console()
    parser = _load_parser(fmt)
    if parser is None or not file.exists():
        return None
    config, _logger, _c = _bootstrap()
    engine = None
    try:
        # pass env_file only for parsers that accept it (postman collection)
        try:
            import_result = parser(file, env_file=env_file) if env_file else parser(file)
        except TypeError:
            import_result = parser(file)
        if not import_result.normalized:
            return None
        engine = open_engine(config.db_path)
        init_database(engine)
        from sqlalchemy.orm import Session
        from maxapi.storage.models import Assessment
        from maxapi.inventory.reconciliation import persist_import_result, query_operations
        from maxapi.intelligence.planner import build_plan
        from maxapi.intelligence.profiles import ScanProfile
        from maxapi.test_library.registry import build_registry, build_registry_with_fallback
        with Session(engine) as session:
            from maxapi.storage.lifecycle import set_assessment_status
            a = Assessment(name=name, profile=profile, status="created", config={})
            session.add(a); session.flush()
            aid = a.id
            set_assessment_status(session, aid, "importing")
            ledger = persist_import_result(session, aid, import_result)
            set_assessment_status(session, aid, "imported")
            session.commit()
            console.print(Panel(
                f"[bold green]Assessment created[/bold green]  [cyan]{aid}[/cyan]\n"
                f"normalized={ledger.normalized} duplicate={ledger.duplicate} "
                f"excluded={ledger.excluded} unsupported={ledger.unsupported} "
                f"invalid={ledger.invalid}",
                border_style="green",
            ))
            ops = query_operations(session, aid)
            reg = build_registry_with_fallback()
            from maxapi.intelligence.planner import planner_preconditions
            pre = planner_preconditions(session, aid)
            sp = ScanProfile[profile.upper()] if profile.upper() in ScanProfile.__members__ else ScanProfile.L2
            plan = build_plan(aid, sp, ops, reg, **pre)
            console.print(
                f"[bold]Plan[/bold] — planned {len(plan.planned)}, "
                f"unplanned {len(plan.unplanned)}, not-applicable {len(plan.not_applicable)}"
            )
            if report:
                from maxapi.reporting.data import build_report_model
                from maxapi.reporting.html import write_html
                from maxapi.reporting.data import plan_for_report
                _plan = plan_for_report(session, aid)
                model = build_report_model(session, aid, plan=_plan)
                out = config.home / "reports" / f"{aid}.html"
                write_html(model, out)
                console.print(f"[green]Report written:[/green] {out}")
            return aid
    finally:
        if engine is not None:
            engine.dispose()


@app.command(
    "assess",
    help=(
        "[bold cyan]New Assessment[/bold cyan] — guided import → inventory → plan.\n\n"
        "Creates an assessment, parses the spec, persists the ledger, builds a "
        "TestPlan, and (with --report) writes an initial HTML report. [bold]Does not "
        "execute[/bold] — execution needs an explicit scope and is a separate step."
    ),
    epilog=(
        "Example:\n"
        "  maxapi assess --name Petstore --format openapi --file petstore-openapi.json\n"
        "  maxapi assess --name Petstore --format openapi --file petstore-openapi.json --report"
    ),
)
def assess_cmd(
    name: str | None = typer.Option(None, "--name", "-n", help="Assessment name"),
    fmt: str | None = typer.Option(None, "--format", "-f",
                                   help="openapi | postman | graphql | har | csv | curl | insomnia"),
    file: Path | None = typer.Option(None, "--file", help="Spec file to import"),
    env_file: str | None = typer.Option(None, "--env-file",
        help="Postman environment JSON — substitutes {{var}} in URLs"),
    profile: str = typer.Option("L2", "--profile", help="Scan profile L1..L4"),
    report: bool = typer.Option(False, "--report", help="Write an initial HTML report"),
    execute: bool = typer.Option(False, "--execute", help="Execute the plan (REQUIRES --scope-host)"),
    scope_host: list[str] = typer.Option(None, "--scope-host",
        help="Explicit allowed target host(s); execution refuses without at least one"),
    workers: int = typer.Option(4, "--workers", help="Executor concurrency"),
    fresh: bool = typer.Option(False, "--fresh",
        help="Delete prior TestExecution rows for this assessment before running (clean coverage)"),
) -> None:
    """Guided new-assessment pipeline. Exit 0 ok, 1 bad input, 2 unexpected error."""
    config, _logger, console = _bootstrap()
    # 1-3: collect + validate
    if not name:
        name = typer.prompt("Assessment name")
    if not fmt:
        fmt = typer.prompt("Format (openapi/postman/graphql/har/csv/curl/insomnia)", default="openapi")
    if not file:
        file = Path(typer.prompt("Spec file path"))
    parser = _load_parser(fmt)
    if parser is None:
        _friendly_error(console, "Unknown format", ValueError(fmt),
                        hint="use one of: " + ", ".join(sorted(_PARSERS)))
        raise typer.Exit(code=1)
    if not file.exists():
        _friendly_error(console, "File not found", FileNotFoundError(str(file)),
                        hint="check the path and try again")
        raise typer.Exit(code=1)

    engine = None
    try:
        # 3: parse (validates — a bad/empty spec surfaces as an error before any DB row)
        from maxapi.core.exceptions import MaxApiError
        try:
            import_result = parser(file)
        except Exception as exc:  # noqa: BLE001
            _friendly_error(console, f"{fmt} parse failed", exc,
                            hint="check the file is a valid " + fmt + " document")
            raise typer.Exit(code=1)
        if not import_result.normalized:
            _friendly_error(console, "Nothing to import", ValueError("0 normalized operations"),
                            hint="the parser produced no operations — check the spec")
            raise typer.Exit(code=1)

        engine = open_engine(config.db_path)
        init_database(engine)
        from sqlalchemy.orm import Session
        from maxapi.storage.models import Assessment
        from maxapi.inventory.reconciliation import persist_import_result, query_operations
        from maxapi.intelligence.planner import build_plan
        from maxapi.intelligence.profiles import ScanProfile
        from maxapi.test_library.registry import build_registry, build_registry_with_fallback

        with Session(engine) as session:
            # 4: create assessment + persist ledger
            from maxapi.storage.lifecycle import set_assessment_status
            a = Assessment(name=name, profile=profile, status="created", config={})
            session.add(a); session.flush()
            aid = a.id
            set_assessment_status(session, aid, "importing")
            ledger = persist_import_result(session, aid, import_result)
            set_assessment_status(session, aid, "imported")
            session.commit()

            # 5: import stats — FROM THE LEDGER (not hardcoded)
            console.print(Panel(
                f"[bold green]Assessment created[/bold green]\n"
                f"  id       : [cyan]{aid}[/cyan]\n"
                f"  name     : {name}\n"
                f"  profile  : {profile}\n"
                f"  file     : {file}\n"
                f"  normalized: {ledger.normalized}  duplicate: {ledger.duplicate}  "
                f"excluded: {ledger.excluded}  unsupported: {ledger.unsupported}  "
                f"invalid: {ledger.invalid}",
                border_style="green",
            ))

            # 6: inventory + plan
            ops = query_operations(session, aid)
            reg = build_registry_with_fallback()
            from maxapi.intelligence.planner import planner_preconditions
            pre = planner_preconditions(session, aid)
            sp = ScanProfile[profile.upper()] if profile.upper() in ScanProfile.__members__ else ScanProfile.L2
            plan = build_plan(aid, sp, ops, reg, **pre)
            console.print(
                f"[bold]Plan[/bold] — planned {len(plan.planned)}, "
                f"unplanned {len(plan.unplanned)}, "
                f"not-applicable {len(plan.not_applicable)}"
            )
            reasons: dict[str, int] = {}
            for e in plan.unplanned:
                reasons[e.reason] = reasons.get(e.reason, 0) + 1
            for r, n in sorted(reasons.items()):
                console.print(f"  [yellow]unplanned:[/yellow] {n} × {r}")

            # 6b: execute — ONLY when --execute AND --scope-host are both given
            if execute:
                if fresh:
                    from maxapi.storage.history import reset_executions
                    _rm = reset_executions(session, aid)
                    session.commit()
                    console.print(f"[yellow]--fresh: removed {_rm} prior execution row(s)[/yellow]")
                if not scope_host:
                    _friendly_error(
                        console, "--execute needs --scope-host",
                        ValueError("no scope host given"),
                        hint="pass --scope-host HOST (explicit authorized scope required)",
                    )
                    raise typer.Exit(code=1)
                from maxapi.executor.engine import Executor, EngineConfig
                from maxapi.executor.scope_guard import ScopeConfig
                from maxapi.storage.lifecycle import set_assessment_status
                import asyncio
                # plan was built without preconditions? rebuild with them for the run
                set_assessment_status(session, aid, "planned")
                set_assessment_status(session, aid, "executing")
                session.commit()
                sc = ScopeConfig.strict_default(set(scope_host))
                sc.allowed_methods = {"GET", "POST", "HEAD", "OPTIONS"}  # allow probes
                ecfg = EngineConfig(workers=workers, requests_per_second=10.0,
                                    scope=sc, checkpoint_dir=config.home)
                ex = Executor(ecfg)
                ops_by_id = {o.id: o for o in ops}
                from maxapi.storage.history import start_run, finalize_run
                run = start_run(session, aid, run_label=f"assess --execute {plan.profile.name}")
                session.flush()
                from maxapi.storage.models import AuthProfile as _AP
                _profs = session.query(_AP).filter_by(assessment_id=aid).all()
                _by_ref = {pr.profile_ref: pr for pr in _profs}
                result = asyncio.run(ex.execute_plan(
                    session=session, assessment_id=aid, plan=plan,
                    operations_by_id=ops_by_id, auth_profiles_by_ref=_by_ref,
                    registry=reg,
                ))
                try:
                    finalize_run(session, run.id)
                except Exception:
                    pass
                session.commit()
                set_assessment_status(session, aid, "executed")
                session.commit()
                console.print(Panel(
                    f"[bold]Execution complete[/bold]\n"
                    f"  executed : {result.total_attempted}\n"
                    f"  blocked  : {result.blocked}\n"
                    f"  errors   : {result.errors}\n"
                    f"  skipped  : {result.skipped_completed}",
                    border_style="green",
                ))

            # 7: optional initial report
            if report:
                from maxapi.reporting.data import build_report_model
                from maxapi.reporting.html import write_html
                from maxapi.reporting.data import plan_for_report
                _plan = plan_for_report(session, aid)
                model = build_report_model(session, aid, plan=_plan)
                out = config.home / "reports" / f"{aid}.html"
                write_html(model, out)
                console.print(f"[green]Report written:[/green] {out}")

            console.print(
                f"\n[dim]next: maxapi inventory {aid} · maxapi coverage {aid}[/dim]"
            )
    except typer.Exit:
        raise
    except Exception as exc:  # noqa: BLE001
        _friendly_error(console, "assess failed", exc,
                        hint="run 'maxapi health' to check the environment")
        raise typer.Exit(code=2)
    finally:
        if engine is not None:
            engine.dispose()
        shutdown_logging()


# ── M20 — findings + retesting + environment diff CLI ───────

@app.command("findings", help="List findings for an assessment (read-only).")
def findings_cmd(
    assessment_id: str = typer.Argument(..., help="Assessment id"),
    severity: str | None = typer.Option(None, "--severity", "-s", help="Filter by severity"),
    lifecycle: str | None = typer.Option(None, "--lifecycle", "-l", help="Filter by lifecycle"),
) -> None:
    """List findings (lifecycle, severity, title). Exit 0 ok, 2 error."""
    config, _logger, console = _bootstrap()
    eng = None
    try:
        eng = open_engine(config.db_path)
        from sqlalchemy.orm import Session
        from maxapi.storage.models import Finding
        with Session(eng) as sess:
            q = sess.query(Finding).filter(Finding.assessment_id == assessment_id)
            if severity:
                q = q.filter(Finding.severity == severity.upper())
            if lifecycle:
                q = q.filter(Finding.lifecycle == lifecycle.lower())
            rows = q.order_by(Finding.created_at).all()
            if not rows:
                console.print(f"[yellow]No findings for {assessment_id}.[/yellow]")
            else:
                console.print(f"[bold]{len(rows)} finding(s):[/bold]")
                for f in rows:
                    console.print(
                        f"  [cyan]{f.id[:8]}[/cyan] [{f.severity:6}] {f.lifecycle:14} "
                        f"{f.owasp_category or '-':10} {f.title[:60]}"
                    )
    except Exception as exc:  # noqa: BLE001
        _friendly_error(console, "findings failed", exc,
                        hint="check the assessment id")
        raise typer.Exit(code=2)
    finally:
        if eng is not None:
            eng.dispose()
        shutdown_logging()


@app.command("confirm", help="[bold]Human review only[/bold] — confirm a POTENTIAL finding.")
def confirm_cmd(
    finding_id: str = typer.Argument(..., help="Finding id"),
    reason: str = typer.Option(..., "--reason", "-r", help="Why it is confirmed"),
) -> None:
    """Confirm a finding (human path). Exit 0 ok, 1 validation, 2 error."""
    config, _logger, console = _bootstrap()
    eng = None
    try:
        eng = open_engine(config.db_path)
        from sqlalchemy.orm import Session
        from maxapi.verification.retest import confirm_finding, RetestError
        with Session(eng) as sess:
            try:
                f = confirm_finding(sess, finding_id, reason=reason)
            except RetestError as exc:
                _friendly_error(console, "cannot confirm", exc)
                raise typer.Exit(code=1)
            sess.commit()
            console.print(f"[green]Finding {f.id[:8]} confirmed.[/green]")
    except typer.Exit:
        raise
    except Exception as exc:  # noqa: BLE001
        _friendly_error(console, "confirm failed", exc)
        raise typer.Exit(code=2)
    finally:
        if eng is not None:
            eng.dispose()
        shutdown_logging()


@app.command("dismiss", help="[bold]Human review only[/bold] — mark a POTENTIAL finding as a false positive.")
def dismiss_cmd(
    finding_id: str = typer.Argument(..., help="Finding id"),
    reason: str = typer.Option(..., "--reason", "-r", help="Why it is a false positive"),
) -> None:
    """Dismiss a finding as false_positive (human path). Exit 0 ok, 1 validation."""
    config, _logger, console = _bootstrap()
    eng = None
    try:
        eng = open_engine(config.db_path)
        from sqlalchemy.orm import Session
        from maxapi.verification.retest import dismiss_finding, RetestError
        with Session(eng) as sess:
            try:
                f = dismiss_finding(sess, finding_id, reason=reason)
            except RetestError as exc:
                _friendly_error(console, "cannot dismiss", exc)
                raise typer.Exit(code=1)
            sess.commit()
            console.print(f"[green]Finding {f.id[:8]} dismissed (false_positive).[/green]")
    except typer.Exit:
        raise
    except Exception as exc:  # noqa: BLE001
        _friendly_error(console, "dismiss failed", exc)
        raise typer.Exit(code=2)
    finally:
        if eng is not None:
            eng.dispose()
        shutdown_logging()


@app.command("env-diff", help="Diff two API inventory files (OpenAPI / Postman / GraphQL).")
def env_diff_cmd(
    file_a: Path = typer.Argument(..., help="First spec file"),
    file_b: Path = typer.Argument(..., help="Second spec file"),
    fmt: str = typer.Option("openapi", "--format", "-f", help="Format of both files"),
) -> None:
    """Diff two specs via environments.diff_engine. Exit 0 ok, 1 bad input, 2 error."""
    console = Console()
    parser = _load_parser(fmt)
    if parser is None:
        _friendly_error(console, "Unknown format", ValueError(fmt),
                        hint="use one of: " + ", ".join(sorted(_PARSERS)))
        raise typer.Exit(code=1)
    for f in (file_a, file_b):
        if not f.exists():
            _friendly_error(console, "File not found", FileNotFoundError(str(f)))
            raise typer.Exit(code=1)
    try:
        ra = parser(file_a)
        rb = parser(file_b)
        from maxapi.environments.diff_engine import diff_operations
        rep = diff_operations(ra.normalized, rb.normalized) if callable(globals().get("diff_operations", None)) or True else None
        # diff_operations signature may be (ops_a, ops_b) — call with positional
        console.print(f"[bold]Env diff — {file_a.name} vs {file_b.name}[/bold]")
        try:
            rep = diff_operations(ra.normalized, rb.normalized)
        except TypeError:
            rep = diff_operations(ops_a=ra.normalized, ops_b=rb.normalized)
        # best-effort render — print whatever attrs the report has
        console.print(f"  {rep}")
    except Exception as exc:  # noqa: BLE001
        _friendly_error(console, "env-diff failed", exc)
        raise typer.Exit(code=2)


# ── M21 — standalone plan + report commands (directive §16) ─

@app.command("plan", help="Build and print the TestPlan for an assessment (read-only).")
def plan_cmd(
    assessment_id: str = typer.Argument(..., help="Assessment id"),
    profile: str = typer.Option("L2", "--profile", help="Scan profile L1..L4"),
) -> None:
    """Print planned / unplanned / not-applicable + reasons. Exit 0 ok, 2 error."""
    config, _logger, console = _bootstrap()
    eng = None
    try:
        eng = open_engine(config.db_path)
        from sqlalchemy.orm import Session
        from maxapi.inventory.reconciliation import query_operations
        from maxapi.intelligence.planner import build_plan, planner_preconditions
        from maxapi.intelligence.profiles import ScanProfile
        from maxapi.test_library.registry import build_registry, build_registry_with_fallback
        with Session(eng) as sess:
            ops = query_operations(sess, assessment_id)
            reg = build_registry_with_fallback()
            pre = planner_preconditions(sess, assessment_id)
            sp = ScanProfile[profile.upper()] if profile.upper() in ScanProfile.__members__ else ScanProfile.L2
            plan = build_plan(assessment_id, sp, ops, reg, **pre)
            console.print(
                f"[bold]Plan — {assessment_id}[/bold] (profile {profile})\n"
                f"  planned {len(plan.planned)}  unplanned {len(plan.unplanned)}  "
                f"not-applicable {len(plan.not_applicable)}"
            )
            reasons: dict[str, int] = {}
            for e in plan.unplanned:
                reasons[e.reason] = reasons.get(e.reason, 0) + 1
            for r, n in sorted(reasons.items()):
                console.print(f"  [yellow]unplanned:[/yellow] {n} × {r}")
            if plan.planned:
                console.print("  [green]planned tests:[/green]")
                for e in plan.planned[:20]:
                    console.print(f"    - {e.test_id} ({e.owasp_category})")
    except Exception as exc:  # noqa: BLE001
        _friendly_error(console, "plan failed", exc,
                        hint="check the assessment id and run 'maxapi health'")
        raise typer.Exit(code=2)
    finally:
        if eng is not None:
            eng.dispose()
        shutdown_logging()


@app.command("report", help="Write an HTML report for an assessment.")
def report_cmd(
    assessment_id: str = typer.Argument(..., help="Assessment id"),
    output: Path | None = typer.Option(None, "--output", "-o",
                                       help="Output path (default: <home>/reports/<id>.html)"),
    open_browser: bool = typer.Option(False, "--open",
                                      help="Open the written report in the default browser"),
) -> None:
    """Build the ReportData and write HTML. Exit 0 ok, 2 error."""
    config, _logger, console = _bootstrap()
    eng = None
    try:
        eng = open_engine(config.db_path)
        from sqlalchemy.orm import Session
        from maxapi.reporting.data import build_report_model
        from maxapi.reporting.html import write_html
        with Session(eng) as sess:
            from maxapi.reporting.data import plan_for_report
            _plan = plan_for_report(sess, assessment_id)
            model = build_report_model(sess, assessment_id, plan=_plan)
            out = output or (config.home / "reports" / f"{assessment_id}.html")
            write_html(model, out)
            console.print(f"[green]Report written:[/green] {out}")
            if open_browser:
                import webbrowser
                webbrowser.open(f"file://{out}")
                console.print("[green]opened in browser[/green]")
    except Exception as exc:  # noqa: BLE001
        _friendly_error(console, "report failed", exc,
                        hint="check the assessment id")
        raise typer.Exit(code=2)
    finally:
        if eng is not None:
            eng.dispose()
        shutdown_logging()


@app.command("reset-executions",
             help="Delete TestExecution rows for an assessment (clean re-run; findings kept).")
def reset_executions_cmd(
    assessment_id: str = typer.Argument(..., help="Assessment id"),
) -> None:
    """Reset executions for one assessment so coverage reflects one run."""
    config, _logger, console = _bootstrap()
    eng = None
    try:
        eng = open_engine(config.db_path)
        from sqlalchemy.orm import Session
        from maxapi.storage.history import reset_executions
        with Session(eng) as sess:
            n = reset_executions(sess, assessment_id)
            sess.commit()
            console.print(f"[green]removed {n} TestExecution row(s) for {assessment_id}[/green]")
            console.print("[dim]findings kept — re-run 05 Execute to repopulate[/dim]")
    except Exception as exc:  # noqa: BLE001
        _friendly_error(console, "reset-executions failed", exc)
        raise typer.Exit(code=2)
    finally:
        if eng is not None:
            eng.dispose()
        shutdown_logging()


@app.command("update")
def update_cmd() -> None:
    """Update MAXAPI from GitHub main."""
    import subprocess as _sub, sys as _sys
    from rich.console import Console as _Console
    from importlib.metadata import version as _v
    c = _Console()
    try:
        cur = _v("maxapi")
    except Exception:
        cur = "unknown"
    c.print(f"[cyan]Current:[/cyan] {cur}")
    if not typer.confirm("Update from GitHub main?", default=True):
        raise typer.Exit(code=0)
    cmd = [_sys.executable, "-m", "pip", "install", "--upgrade",
           "--force-reinstall", "git+https://github.com/IssanPy/MAXAPI.git"]
    try:
        r = _sub.run(cmd, capture_output=True, text=True, timeout=300, check=False)
    except _sub.TimeoutExpired:
        c.print("[red]Timed out after 5 minutes.[/red]"); raise typer.Exit(code=1)
    if r.returncode != 0:
        c.print("[red]Update failed.[/red]")
        c.print(f"[dim]{(r.stderr or r.stdout)[-300:]}[/dim]")
        raise typer.Exit(code=1)
    try:
        new = _v("maxapi")
        c.print(f"[green]Updated:[/green] {cur} -> {new}")
    except Exception:
        c.print("[green]Update complete.[/green]")
    c.print("[cyan]Restart maxapi to use the new version.[/cyan]")


@app.command("delete")
def delete_cmd(
    assessment_id: str = typer.Argument(..., help="Assessment id to delete"),
    yes: bool = typer.Option(False, "--yes", help="Skip confirmation"),
) -> None:
    """Delete an assessment and all related data (operations, findings, runs).

    This is irreversible. Use with care — all operations, TestExecution rows,
    findings, HistoryRecords, auth profiles, evidence dirs for this assessment
    are deleted.
    """
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from maxapi.storage.models import Assessment
    console = Console()
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path)
    try:
        with Session(eng) as sess:
            a = sess.get(Assessment, assessment_id)
            if a is None:
                console.print(f"[red]No assessment {assessment_id}[/red]")
                raise typer.Exit(code=1)
            console.print(f"[bold yellow]About to delete:[/bold yellow] {a.name}  ({assessment_id})")
            console.print("  This removes: operations, executions, findings, history, auth profiles.")
            if not yes:
                if not typer.confirm("Type y to confirm", default=False):
                    console.print("[yellow]Cancelled.[/yellow]")
                    raise typer.Exit(code=0)
            sess.delete(a)
            sess.commit()
            console.print(f"[green]Deleted assessment {assessment_id}[/green]")
    finally:
        eng.dispose()


@app.command("delete-auth")
def delete_auth_cmd(
    assessment_id: str = typer.Argument(..., help="Assessment id"),
    profile_ref: str = typer.Argument(..., help="Auth profile ref to delete"),
    yes: bool = typer.Option(False, "--yes", help="Skip confirmation"),
) -> None:
    """Delete one auth profile (by profile_ref) from an assessment."""
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from maxapi.storage.models import AuthProfile
    console = Console()
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path)
    try:
        with Session(eng) as sess:
            p = sess.query(AuthProfile).filter_by(
                assessment_id=assessment_id, profile_ref=profile_ref
            ).first()
            if p is None:
                console.print(f"[red]No auth profile {profile_ref!r} on {assessment_id}[/red]")
                raise typer.Exit(code=1)
            if not yes:
                console.print(f"[bold yellow]Delete auth profile {profile_ref!r} "
                              f"(type={p.auth_type}, role={p.business_role})?[/bold yellow]")
                if not typer.confirm("Type y to confirm", default=False):
                    console.print("[yellow]Cancelled.[/yellow]")
                    raise typer.Exit(code=0)
            sess.delete(p)
            sess.commit()
            console.print(f"[green]Deleted auth profile {profile_ref!r}[/green]")
    finally:
        eng.dispose()


@app.command("list")
def list_cmd(
    all: bool = typer.Option(False, "--all", help="Show all assessments, not just the most recent"),
) -> None:
    """List assessments in the DB (id, name, profile, status, execution counts)."""
    from rich.console import Console
    from rich.table import Table
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from maxapi.storage.models import Assessment, TestExecution

    console = Console()
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path)
    try:
        with Session(eng) as sess:
            q = sess.query(Assessment).order_by(Assessment.id.desc())
            if not all:
                q = q.limit(20)
            rows = q.all()
            if not rows:
                console.print("[yellow]No assessments yet. Run 01 or maxapi assess.[/yellow]")
                return
            t = Table(title="Assessments")
            t.add_column("id (short)")
            t.add_column("name")
            t.add_column("profile")
            t.add_column("status")
            t.add_column("execs", justify="right")
            for a in rows:
                n_execs = sess.query(TestExecution).filter_by(assessment_id=a.id).count()
                t.add_row(
                    a.id[:8],
                    (a.name or "")[:30],
                    a.profile or "?",
                    a.status or "?",
                    str(n_execs),
                )
            console.print(t)
    finally:
        eng.dispose()


@app.command("list-auth")
def list_auth_cmd(
    assessment_id: str = typer.Argument(..., help="Assessment id"),
) -> None:
    """List auth profiles on an assessment (ref, type, role, credential status)."""
    from rich.console import Console
    from rich.table import Table
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from maxapi.storage.models import AuthProfile

    console = Console()
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path)
    try:
        with Session(eng) as sess:
            rows = sess.query(AuthProfile).filter_by(assessment_id=assessment_id).all()
            if not rows:
                console.print(f"[yellow]No auth profiles on {assessment_id}[/yellow]")
                return
            t = Table(title=f"Auth profiles — {assessment_id[:8]}")
            t.add_column("ref")
            t.add_column("type")
            t.add_column("role")
            t.add_column("credential")
            for p in rows:
                cfg_d = p.config or {}
                has_cred = bool(cfg_d.get("token") or cfg_d.get("api_key") or p.secret_ref)
                t.add_row(p.profile_ref, p.auth_type, p.business_role or "-",
                          "✓ set" if has_cred else "✗ empty")
            console.print(t)
    finally:
        eng.dispose()


@app.command("edit-auth")
def edit_auth_cmd(
    assessment_id: str = typer.Argument(..., help="Assessment id"),
    profile_ref: str = typer.Argument(..., help="profile_ref to edit"),
    new_ref: str = typer.Option(None, "--new-ref", help="Rename the profile"),
    new_type: str = typer.Option(None, "--new-type", help="bearer | api_key | basic"),
    new_role: str = typer.Option(None, "--new-role", help="business role"),
    new_token: bool = typer.Option(False, "--new-token", help="Prompt for a new token (masked)"),
) -> None:
    """Edit an auth profile in place (name, type, role, credential)."""
    from rich.console import Console
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from maxapi.storage.models import AuthProfile

    console = Console()
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path)
    try:
        with Session(eng) as sess:
            p = sess.query(AuthProfile).filter_by(
                assessment_id=assessment_id, profile_ref=profile_ref
            ).first()
            if p is None:
                console.print(f"[red]No auth profile {profile_ref!r} on {assessment_id}[/red]")
                raise typer.Exit(code=1)

            changed = []
            if new_ref:
                p.profile_ref = new_ref; changed.append(f"ref → {new_ref}")
            if new_type:
                p.auth_type = new_type.lower(); changed.append(f"type → {new_type}")
            if new_role:
                p.business_role = new_role; changed.append(f"role → {new_role}")
            if new_token:
                from rich.prompt import Prompt
                tok = Prompt.ask("  new token value (hidden)", password=True).strip()
                if tok:
                    cfg_d = dict(p.config or {})
                    cfg_d["token"] = tok
                    p.config = cfg_d
                    changed.append(f"token → ({len(tok)} chars)")

            if not changed:
                console.print("[yellow]Nothing to change. Pass --new-ref/--new-type/--new-role/--new-token[/yellow]")
                return
            sess.commit()
            console.print(f"[green]Updated {profile_ref}:[/green] " + ", ".join(changed))
    finally:
        eng.dispose()

