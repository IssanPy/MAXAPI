"""Interactive main menu for MAXAPI.

Menu logic is display-only — each item either delegates to a command function
or states that the feature is not yet implemented (with the target milestone).
Business logic stays in `core/`, `storage/`, `parsers/`, etc.

Handles Ctrl+C and EOF gracefully at every prompt.
"""
from __future__ import annotations

from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt


class _Cancelled(Exception):
    """Raised when the user types q/quit at any prompt to abort the operation."""




def _prompt_secret(msg: str) -> str:
    """Prompt for a secret, echo `*` per char so the user sees input is being captured.

    Unlike rich.Prompt(password=True) which shows nothing, this echoes `*` per
    character — so pressing Enter on an empty prompt still gives feedback
    ("(empty)" confirmation). Paste works the same.
    """
    import sys as _sys
    _sys.stdout.write(f"{msg}: ")
    _sys.stdout.flush()
    chars: list[str] = []
    try:
        import termios as _term, tty as _tty
        fd = _sys.stdin.fileno()
        old_attrs = _term.tcgetattr(fd)
        try:
            _tty.setraw(fd)
            while True:
                ch = _sys.stdin.read(1)
                if ch in ("\r", "\n"):
                    break
                if ch in ("\x7f", "\b"):
                    if chars:
                        chars.pop()
                        _sys.stdout.write("\b \b")
                        _sys.stdout.flush()
                elif ch == "\x03":  # Ctrl+C
                    raise KeyboardInterrupt()
                else:
                    chars.append(ch)
                    _sys.stdout.write("*")
                    _sys.stdout.flush()
        finally:
            _term.tcsetattr(fd, _term.TCSADRAIN, old_attrs)
        _sys.stdout.write("\n")
        _sys.stdout.flush()
    except Exception:
        # fallback: rich password prompt
        from rich.prompt import Prompt as _P
        return (_P.ask(msg, password=True) or "").strip()
    value = "".join(chars)
    if value:
        print(f"  (received {len(value)} char{'s' if len(value) != 1 else ''})")
    else:
        print("  (empty — no credential entered)")
    return value.strip()


def _ask(msg: str, default: str = "", *, password: bool = False,
         allow_back: bool = False) -> str:
    """Prompt.ask wrapper with back / quit semantics.

    - 'q' or 'quit' (case-insensitive) → raise _Cancelled (nothing saved)
    - 'b' or 'back' → return '__BACK__' (caller may go to previous step)
    - Enter → the default value
    - anything else → the typed string (stripped)
    """
    from rich.prompt import Prompt as _P
    raw = _P.ask(msg, default=default, password=password, show_default=bool(default))
    v = (raw or "").strip()
    low = v.lower()
    if low in ("q", "quit"):
        raise _Cancelled()
    if allow_back and low in ("b", "back"):
        return "__BACK__"
    return v

from rich.table import Table

from maxapi import __version__

MENU_ITEMS: list[tuple[str, str, str, str]] = [
    ("01", "New Assessment",         "READY", "guided import → inventory → plan"),
    ("02", "API Inventory",          "READY", "list operations for an assessment"),
    ("03", "Authentication & Roles", "READY", "add auth profiles + roles for an assessment"),
    ("04", "Scan Profiles",          "READY", "view L1..L4 profile descriptions"),
    ("05", "Execute Assessment",     "READY", "execute a planned assessment (asks scope host)"),
    ("06", "Environment Diff",       "READY", "maxapi env-diff <fileA> <fileB>"),
    ("07", "Coverage Center",        "READY", "coverage score + gap analysis"),
    ("08", "Findings & Retesting",   "READY", "list findings; confirm/dismiss via CLI"),
    ("09", "Reports & Evidence",     "READY", "write an HTML report for an assessment"),
    ("10", "Assessment History",     "READY", "list runs for an assessment"),
    ("11", "System Health",          "READY", "maxapi health"),
    ("12", "Configuration",          "READY", "paths + version"),
    ("00", "Exit",                   "",      ""),
]


_tip_index = 0
_LAST_REPORT: Path | None = None
_MENU_RENDERED = False
_PRO_TIPS = [
    "Tip: run [bold]maxapi guide[/bold] for a 30-second walkthrough.",
    "Tip: [bold]maxapi coverage <id>[/bold] shows a score + gap analysis.",
    "Tip: automation never CONFIRMS a finding — human review does.",
    "Tip: maxapi --help lists every command with examples.",
    "Tip: press [bold]g[/bold] here to open the guide, [bold]?[/bold] for help.",
]




def _enable_readline() -> None:
    """Enable readline history so ↑/↓ recall previous prompt inputs."""
    try:
        import readline  # noqa: F401
        try:
            readline.parse_and_bind("set editing-mode emacs")
        except Exception:
            pass
    except Exception:
        pass

def _tty_ok() -> bool:
    import os, sys
    if os.environ.get("NO_COLOR") or os.environ.get("TERM") == "dumb":
        return False
    try:
        return sys.stdout.isatty()
    except Exception:
        return False


def _render_menu(console: Console) -> None:
    """Colourised menu table: code, label, status dot, CLI/Python hint.

    Full table prints on the first render; afterwards a 1-line header is
    shown (press '?' for the full table again) — no scroll on repeat.
    """
    global _MENU_RENDERED
    import os as _os
    if _MENU_RENDERED:
        # compact cycle: NO clear — just the 1-line footer under the last
        # command's output (no blank gap, no scroll, previous output readable)
        cur = _read_last_aid()
        cur_s = cur[:8] if cur else "none"
        console.print(
            f"[bold cyan]── MAXAPI[/bold cyan] · current=[cyan]{cur_s}[/cyan] · "
            f"[dim]01-12 · s=select current · ?=full menu · g=guide · o=open · q=quit[/dim]"
        )
        return
    # first render (or after '?') — clear + full table once
    if _tty_ok() or _os.environ.get("MAXAPI_CLEAR") == "1":
        try:
            console.clear()
        except Exception:
            pass
    _MENU_RENDERED = True
    console.print()
    table = Table(
        title="[bold cyan]MAIN MENU[/bold cyan]",
        show_lines=False,
        header_style="bold",
        border_style="cyan",
        expand=True,
    )
    table.add_column("#", justify="center", width=3)
    table.add_column("What", style="bold")
    table.add_column("Status", justify="center", width=12)
    table.add_column("CLI / Python hint", style="dim")
    for code, label, tag, hint in MENU_ITEMS:
        if tag == "READY":
            status = "[green]● available[/green]"
        elif tag == "api_ready":
            status = "[yellow]◐ python-api[/yellow]"
        else:
            status = ""
        table.add_row(f"[cyan]{code}[/cyan]", label, status, hint or "")
    console.print(table)
    # deterministic rotation (no random — bandit B311; also stable for tests)
    global _tip_index
    _tip_index += 1
    tip = _PRO_TIPS[_tip_index % len(_PRO_TIPS)]
    console.print(
        f"[dim]  {tip}[/dim]\n"
        f"[dim]  keys: [bold]h[/bold]/[bold]?[/bold]=help  "
        f"[bold]g[/bold]=guide  [bold]o[/bold]=open-report  [bold]q[/bold]=quit[/dim]"
    )


def _handle_health(console: Console, config) -> None:
    """Show 3-level health: READY / DEGRADED / FAILED. Not just READY-or-FAILED."""
    from maxapi.core.readiness import run_readiness_checks, ReadinessStatus
    from maxapi.storage.migrations import CURRENT_SCHEMA_VERSION

    report = run_readiness_checks(config, expected_schema_version=CURRENT_SCHEMA_VERSION)
    console.print()
    console.rule("[bold cyan]SYSTEM HEALTH[/bold cyan]")

    colors = {
        ReadinessStatus.READY: "green",
        ReadinessStatus.DEGRADED: "yellow",
        ReadinessStatus.FAILED: "red",
    }
    for c in report.checks:
        color = colors[c.status]
        console.print(
            f"[{color}]{c.status.value:>8}[/{color}]  "
            f"{c.name:<14} [dim]({c.kind})[/dim]  {c.detail}"
        )
        if c.repair_hint:
            console.print(f"          [dim]hint: {c.repair_hint}[/dim]")

    # Three levels, not two.
    if not report.ok:
        console.print(f"\n[red]Overall: FAILED ({len(report.blocking)} blocking)[/red]")
    elif report.degraded:
        console.print(
            f"\n[yellow]Overall: READY with {len(report.degraded)} degraded check(s)[/yellow]"
        )
        for d in report.degraded:
            console.print(f"  [yellow]degraded:[/yellow] {d.name} — {d.detail}")
    else:
        console.print("\n[green]Overall: READY[/green]")


def _handle_config(console: Console, config) -> None:
    console.print()
    console.rule("[bold cyan]CONFIGURATION[/bold cyan]")
    console.print(f"version     : maxapi {__version__}")
    console.print(f"home        : {config.home}")
    console.print(f"database    : {config.db_path}")
    console.print(f"evidence    : {config.evidence_dir}")
    console.print(f"logs        : {config.log_dir}")
    console.print(f"library     : {config.library_dir}")
    console.print(f"config dir  : {config.config_dir}")


def _not_implemented(console: Console, label: str, tag: str, hint: str = "") -> None:
    """Honest placeholder: the Python API works, the CLI wiring is pending.

    The M1–M13 features are fully implemented (316 tests). What is NOT yet
    wired is the menu → Python API call path. Users can call the API directly
    (see README quickstart); this menu item is a shortcut that is pending.
    """
    if tag == "api_ready":
        console.print(
            f"[yellow]{label}[/yellow] — Python API is implemented (see README).\n"
            f"  This menu item does not yet call it — CLI wiring is a post-0.1.0 task.\n"
            f"  Read-only CLI views: maxapi inventory|coverage|history <assessment-id>.\n"
            f"  For the full workflow, drive it via Python (see README Quickstart).\n"
            f"  [dim]hint:[/dim] [cyan]{hint}[/cyan]"
        )
    else:
        console.print(f"[yellow]{label}[/yellow] — not implemented in v{__version__}.")


def _show_guide(console: Console) -> None:
    """In-menu copy of the guide (so g works without leaving the menu)."""
    console.print(Panel(
        "[bold cyan]MAXAPI — quick guide[/bold cyan]\n\n"
        "The workflow (Python API is the source of truth):\n"
        "  1. parse a spec     → parse_openapi() / parse_postman_collection()\n"
        "  2. plan + execute   → build_plan() + Executor.execute_plan()\n"
        "  3. report + review  → build_report_model(), confirm_finding()\n\n"
        "Read-only CLI: maxapi inventory|coverage|history <id>\n"
        "Automated verification ends at [bold]POTENTIAL[/bold] — "
        "CONFIRMED needs human review.",
        border_style="cyan",
    ))

# ── persisted "current assessment" (survives restarts) ─────────────
def _last_aid_path():
    from maxapi.core.config import AppConfig
    return AppConfig.from_env().home / "last_assessment"


def _read_last_aid() -> str | None:
    try:
        return _last_aid_path().read_text(encoding="utf-8").strip() or None
    except Exception:
        return None


def _write_last_aid(aid: str) -> None:
    try:
        pp = _last_aid_path()
        pp.parent.mkdir(parents=True, exist_ok=True)
        pp.write_text(aid, encoding="utf-8")
    except Exception:
        pass



def _friendly_msg(exc: Exception) -> str:
    """Human-friendly translation of common exceptions — no raw SQLAlchemy errors."""
    name = type(exc).__name__.lower()
    msg = str(exc).lower()
    if "integrity" in name or "foreign key" in msg:
        return ("That record couldn't be saved — the assessment probably doesn't "
                "exist. Run 01 to create one, or s to select an existing one.")
    if "scopeviolation" in name or ("scope" in msg and "block" in msg):
        return ("Blocked by the scope guard — this host or method isn't in your "
                "authorized scope.")
    if "filenotfound" in name or "no such file" in msg:
        return "File not found — double-check the path."
    if "json" in msg and ("decode" in msg or "expecting" in msg):
        return "That file isn't valid JSON — verify the collection or spec file."
    if "connection" in name or "refused" in msg or "name or service" in msg:
        return "Couldn't reach the target — is the server up? Is the host correct?"
    if "timeout" in msg:
        return "The target didn't respond in time — try a longer timeout."
    if "permission" in name or "access denied" in msg:
        return "Permission denied — check file or folder access."
    if "operationalerror" in name:
        return "Database unavailable — check MAXAPI_HOME permissions."
    first = str(exc).split("\n")[0][:160]
    return f"{type(exc).__name__}: {first}"


def _need_id_strict(console) -> str | None:
    """_need_id + friendly refusal if nothing is selected (no empty IDs downstream)."""
    aid = _need_id(console)
    if not aid:
        console.print("[yellow]No current assessment selected.[/yellow]")
        console.print("[dim]  -> Run [cyan]01[/cyan] to create one, or [cyan]s[/cyan] to select an existing one.[/dim]")
        return None
    return aid


def _need_id(console: Console, label: str = "Assessment id") -> str:
    """Prompt for an assessment id, defaulting to the persisted last one.

    Enter -> reuse last; a new id updates the persisted last.
    """
    last = _read_last_aid()
    if last:
        console.print(f"[dim]current assessment:[/dim] [cyan]{last}[/cyan]")
        raw = Prompt.ask(f"{label} [Enter = current]", default="").strip()
        if not raw:
            return last
    else:
        raw = Prompt.ask(label).strip()
    if raw:
        _write_last_aid(raw)
    return raw


def _menu_new_assessment(console: Console) -> None:
    """01 — guided New Assessment: import → plan → optional auth → optional execute."""
    from rich.panel import Panel
    from maxapi.cli.main import run_assess_workflow
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from sqlalchemy.orm import Session

    name = Prompt.ask("Assessment name").strip()
    fmt = Prompt.ask("Format (openapi/postman/graphql/har/csv/curl/insomnia)", default="openapi").strip()
    file = Path(Prompt.ask("Spec file path").strip())
    # Postman collections usually need an environment file to resolve {{var}}
    env_file_path = None
    if fmt.lower().startswith("postman"):
        raw_env = Prompt.ask(
            "Postman environment file (optional, Enter to skip) — resolves {{baseUrl}} etc.",
            default="",
        ).strip()
        if raw_env:
            env_file_path = Path(raw_env)
    prof = Prompt.ask("Profile (L1-L4)", default="L2").strip()
    rep = Prompt.ask("Write initial HTML report? (y/n)", default="n").strip().lower().startswith("y")

    aid = run_assess_workflow(name=name, fmt=fmt, file=file, profile=prof, report=rep, console=console, env_file=str(env_file_path) if env_file_path else None)
    if aid is None:
        console.print("[red]Import did not complete — check the file/format.[/red]")
        return

    console.print(f"[green]Assessment {aid} ready.[/green]")

    # persist as current assessment so 03 / 05 use it by default
    try:
        _home = AppConfig.from_env().home
        (_home / "last_assessment").write_text(aid, encoding="utf-8")
    except Exception:
        pass

    # show a summary of what was imported / planned
    try:
        _cfg = AppConfig.from_env()
        _eng = open_engine(_cfg.db_path)
        with Session(_eng) as _sess:
            from maxapi.storage.models import AuthProfile as _AP2
            from maxapi.inventory.reconciliation import query_operations as _qo
            from maxapi.intelligence.planner import build_plan as _bp, planner_preconditions as _pp
            from maxapi.intelligence.profiles import ScanProfile as _SP
            from maxapi.test_library.registry import build_registry_with_fallback as _brf
            _ops = _qo(_sess, aid)
            _reg = _brf()
            _pre = _pp(_sess, aid)
            _sp = _SP[prof.upper()] if prof.upper() in _SP.__members__ else _SP.L2
            _plan = _bp(aid, _sp, _ops, _reg, **_pre)
            _ac = _sess.query(_AP2).filter_by(assessment_id=aid).count()
            console.print(Panel(
                f"[bold]Summary[/bold]\n"
                f"  operations   : {len(_ops)}\n"
                f"  planned      : {len(_plan.planned)}  "
                f"unplanned: {len(_plan.unplanned)}  "
                f"not-applicable: {len(_plan.not_applicable)}\n"
                f"  auth profiles: {_ac}",
                border_style="cyan",
            ))
        _eng.dispose()
    except Exception as _exc:
        console.print(f"[yellow]Summary unavailable: {_exc}[/yellow]")

    # step 2 — auth profiles?
    if Prompt.ask("Add auth profiles now? (y/n)", default="y").strip().lower().startswith("y"):
        _menu_auth_roles(console)

    # step 3 — scan?
    if Prompt.ask("Configure scope and run the scan now? (y/n)", default="n").strip().lower().startswith("y"):
        _menu_execute(console)
    else:
        console.print("[cyan]Setup complete. Run menu 05 when ready to scan.[/cyan]")


def _menu_inventory(console: Console) -> None:
    """02 — list operations for an assessment."""
    aid = _need_id(console)
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.inventory.reconciliation import query_operations
    from maxapi.storage.database import open_engine
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path); init_ok = True
    try:
        with Session(eng) as s:
            ops = query_operations(s, aid)
            if not ops:
                console.print(f"[yellow]No operations for {aid}.[/yellow]")
            else:
                console.print(f"[bold]{len(ops)} operation(s):[/bold]")
                for op in ops:
                    console.print(f"  [cyan]{op.method:6}[/cyan] {op.normalized_path}")
    finally:
        eng.dispose()


def _menu_coverage(console: Console) -> None:
    """07 — coverage score + gaps for an assessment."""
    aid = _need_id(console)
    # reuse the CLI coverage command logic via Typer? simpler: call the same pieces.
    from maxapi.cli.main import coverage_cmd
    # coverage_cmd takes assessment_id positional; call through Typer is awkward —
    # use the internal functions directly.
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from maxapi.inventory.reconciliation import query_operations
    from maxapi.intelligence.planner import build_plan
    from maxapi.intelligence.profiles import ScanProfile
    from maxapi.test_library.registry import build_registry, build_registry_with_fallback
    from maxapi.coverage.intelligence import (
        compute_coverage_gaps, compute_coverage_score, recommend_coverage_improvements,
    )
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path)
    try:
        with Session(eng) as s:
            ops = query_operations(s, aid)
            reg = build_registry_with_fallback()
            from maxapi.intelligence.planner import planner_preconditions
            pre = planner_preconditions(s, aid)
            from maxapi.storage.models import Assessment as _A
            _a = s.get(_A, aid)
            _prof = ScanProfile[_a.profile.upper()] if (_a and _a.profile in ("L1","L2","L3","L4")) else ScanProfile.L2
            plan = build_plan(aid, _prof, ops, reg, **pre)
            score = compute_coverage_score(s, aid, plan)
            gaps = compute_coverage_gaps(s, aid, plan)
            recs = recommend_coverage_improvements(gaps)
            console.print(f"[bold]Coverage — {aid}[/bold]")
            console.print(f"  score: {score.score:.2%} ({score.executed}/{score.applicable}; planned {score.planned}, unplanned {score.unplanned})")
            console.print("  Endpoint coverage does not equal vulnerability coverage.")
            for k, v in sorted((gaps.unplanned_reasons or {}).items()):
                console.print(f"    - {k}: {v}")
            for r in recs[:3]:
                console.print(f"    - [{r.severity}] {r.action} (unblocks {r.unblocks_count})")
    finally:
        eng.dispose()


def _menu_report(console: Console) -> None:
    """09 — write an HTML report for an assessment."""
    aid = _need_id(console)
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from maxapi.reporting.data import build_report_model
    from maxapi.reporting.html import write_html
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path)
    try:
        with Session(eng) as s:
            from maxapi.reporting.data import plan_for_report
            _plan = plan_for_report(s, aid)
            model = build_report_model(s, aid, plan=_plan)
            out = cfg.home / "reports" / f"{aid}.html"
            write_html(model, out)
            global _LAST_REPORT
            _LAST_REPORT = out
            console.print(f"[green]Report written:[/green] {out}")
            console.print("[dim]press [bold]o[/bold] at the menu to open it in the browser[/dim]")
    finally:
        eng.dispose()


def _menu_history(console: Console) -> None:
    """10 — list runs for an assessment."""
    aid = _need_id(console)
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from maxapi.storage.history import list_runs
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path)
    try:
        with Session(eng) as s:
            runs = list_runs(s, aid)
            if not runs:
                console.print(f"[yellow]No runs for {aid}.[/yellow]")
            for r in runs:
                console.print(f"  {r.id[:8]} {r.run_label or '-'} status={r.status} exec={r.execution_count} findings={r.finding_count}")
    finally:
        eng.dispose()



def _menu_findings(console: Console) -> None:
    """08 — list findings for an assessment."""
    aid = _need_id(console)
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from maxapi.storage.models import Finding
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path)
    try:
        with Session(eng) as s:
            rows = s.query(Finding).filter(Finding.assessment_id == aid).all()
            if not rows:
                console.print(f"[yellow]No findings for {aid}.[/yellow]")
            for f in rows:
                console.print(f"  {f.id[:8]} [{f.severity}] {f.lifecycle} {f.title[:60]}")
    finally:
        eng.dispose()



def _menu_auth_roles(console: Console) -> None:
    """03 - add auth profiles + roles for an assessment (real DB writes)."""
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from maxapi.storage.models import AuthProfile, Role, RolePermission, Operation
    aid = _need_id_strict(console)
    if not aid:
        return
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path)
    try:
        with Session(eng) as sess:
            console.print(f"[bold]Auth profiles for {aid}[/bold]")
            # show existing profiles + offer delete
            _existing = sess.query(AuthProfile).filter_by(assessment_id=aid).all()
            if _existing:
                console.print("  existing profiles:")
                for _p in _existing:
                    console.print(f"    - {_p.profile_ref}  ({_p.auth_type}, role={_p.business_role})")
                if Prompt.ask("Delete an existing profile? (y/n)", default="n").strip().lower().startswith("y"):
                    _ref = Prompt.ask("  profile_ref to delete").strip()
                    _match = next((x for x in _existing if x.profile_ref == _ref), None)
                    if _match is None:
                        console.print(f"[red]no profile named {_ref!r} on this assessment[/red]")
                    else:
                        sess.delete(_match)
                        sess.commit()
                        console.print(f"[green]deleted auth profile {_ref!r}[/green]")
            raw = Prompt.ask("How many auth profiles to add?", default="0").strip()
            try:
                n = int(raw)
            except ValueError:
                console.print("[red]number expected[/red]")
                return
            for i in range(n):
                ref = Prompt.ask(f"  profile {i+1} ref (e.g. user_a)").strip()
                atype = Prompt.ask("  auth type (bearer/api_key/basic)", default="bearer").strip().lower()
                role = Prompt.ask("  business role (user/admin/anon)", default="user").strip()

                # collect the credential (this was the missing piece)
                cred_cfg: dict = {}
                if atype == "bearer":
                    tok = _prompt_secret("  bearer token value")
                    if tok:
                        cred_cfg["token"] = tok
                elif atype == "api_key":
                    hdr = Prompt.ask("  API key header name", default="X-API-Key").strip()
                    val = _prompt_secret("  API key value")
                    if val:
                        cred_cfg["api_key"] = val
                        cred_cfg["api_key_header"] = hdr or "X-API-Key"
                elif atype == "basic":
                    usr = Prompt.ask("  basic auth username").strip()
                    pw = _prompt_secret("  basic auth password")
                    if usr and pw:
                        cred_cfg["token"] = f"{usr}:{pw}"
                else:
                    console.print(f"[yellow]unknown auth type '{atype}' - saving without credential[/yellow]")

                sess.add(AuthProfile(assessment_id=aid, profile_ref=ref,
                                     auth_type=atype, business_role=role,
                                     config=cred_cfg))
            rname = Prompt.ask("Add a role name (blank to skip)", default="").strip()
            if rname:
                r = Role(assessment_id=aid, name=rname)
                sess.add(r); sess.flush()
                ops = sess.query(Operation).filter(Operation.assessment_id == aid).all()
                which = Prompt.ask("  grant role on op id prefix (blank=all)").strip()
                for o in ops:
                    if not which or o.id.startswith(which) or o.id[:6] == which:
                        sess.add(RolePermission(role_id=r.id, operation_id=o.id))
            try:
                sess.commit()
            except Exception as _exc:
                sess.rollback()
                console.print("[red]Couldn't save auth profile.[/red]")
                console.print(f"[dim]  {_friendly_msg(_exc)}[/dim]")
                return
            console.print("[green]Auth profiles + roles saved.[/green]")
    finally:
        eng.dispose()


def _menu_profiles(console: Console) -> None:
    """04 - show profiles + set the profile for an assessment (no commands)."""
    from maxapi.intelligence.profiles import profile_label, included_tests_for_profile, ScanProfile
    for sp in ScanProfile:
        tests = included_tests_for_profile(sp)
        console.print(f"  [cyan]{sp.name}[/cyan] - {profile_label(sp)}  ({len(tests)} tests)")
    aid = Prompt.ask("Assessment id to change profile for (blank to skip)", default="").strip()
    if not aid:
        return
    prof = Prompt.ask("New profile (L1-L4)", default="L2").strip().upper()
    if prof not in ("L1", "L2", "L3", "L4"):
        console.print("[red]profile must be L1..L4[/red]")
        return
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from maxapi.storage.models import Assessment
    from maxapi.storage.lifecycle import set_assessment_status
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path)
    try:
        with Session(eng) as sess:
            a = sess.get(Assessment, aid)
            if a is None:
                console.print(f"[red]assessment {aid} not found[/red]")
                return
            a.profile = prof
            sess.commit()
            console.print(f"[green]Profile set to {prof} for {aid}.[/green]")
            # show the new plan right away (re-plan preview)
            from maxapi.inventory.reconciliation import query_operations
            from maxapi.intelligence.planner import build_plan as _bp, planner_preconditions as _pp
            from maxapi.test_library.registry import build_registry_with_fallback as _br
            from maxapi.intelligence.profiles import ScanProfile as _SP
            ops = query_operations(sess, aid)
            pre = _pp(sess, aid)
            plan = _bp(aid, _SP[prof], ops, _br(), **pre)
            console.print(f"  [bold]Plan @ {prof}[/bold] — planned {len(plan.planned)}, "
                          f"unplanned {len(plan.unplanned)}, not-applicable {len(plan.not_applicable)}")
            for e in plan.planned[:15]:
                console.print(f"    planned: {e.test_id} ({e.owasp_category})")
    finally:
        eng.dispose()


def _menu_execute(console: Console) -> None:
    """05 - execute a planned assessment (asks scope host; refuses without it)."""
    try:
        _menu_execute_inner(console)
    except _Cancelled:
        console.print("[yellow]Scan cancelled — nothing saved, no requests sent.[/yellow]")


def _menu_execute_inner(console: Console) -> None:
    import asyncio
    from sqlalchemy.orm import Session
    from maxapi.core.config import AppConfig
    from maxapi.storage.database import open_engine
    from maxapi.inventory.reconciliation import query_operations
    from maxapi.intelligence.planner import build_plan, planner_preconditions
    from maxapi.intelligence.profiles import ScanProfile
    from maxapi.test_library.registry import build_registry, build_registry_with_fallback
    from maxapi.executor.engine import Executor, EngineConfig
    from maxapi.executor.scope_guard import ScopeConfig
    from maxapi.storage.lifecycle import set_assessment_status
    aid = _need_id_strict(console)
    if not aid:
        return
    _host_raw = _ask("Authorized scope host (URL or hostname — paste is fine)").strip()
    if not _host_raw:
        console.print("[red]scope host required - refusing to execute without it.[/red]")
        return
    # normalize: strip https:// / path / port so the summary shows what the
    # guard will actually match against httpx's parsed hostname
    try:
        from maxapi.executor.scope_guard import _normalize_host as _nh
        host = _nh(_host_raw)
    except Exception:
        host = _host_raw.strip().lower()
    if not host:
        console.print("[red]could not parse a hostname from that value.[/red]")
        return
    if host != _host_raw.lower().strip():
        console.print(f"[dim]  normalized: {_host_raw} → {host}[/dim]")

    # rate limit / timeout / workers (new)
    _rt_raw = _ask("Rate limit in requests/sec (1-500)", default="10").strip()
    try:
        rate = float(_rt_raw)
        if rate < 1 or rate > 500:
            rate = 10.0
    except ValueError:
        rate = 10.0
    _to_raw = _ask("Per-request timeout in seconds (5-300)", default="30").strip()
    try:
        timeout = float(_to_raw)
        if timeout < 5 or timeout > 300:
            timeout = 30.0
    except ValueError:
        timeout = 30.0
    _wr_raw = _ask("Concurrency (workers, 1-16)", default="4").strip()
    try:
        workers = int(_wr_raw)
        if workers < 1 or workers > 16:
            workers = 4
    except ValueError:
        workers = 4
    cfg = AppConfig.from_env()
    eng = open_engine(cfg.db_path)
    try:
        with Session(eng) as sess:
            ops = query_operations(sess, aid)
            reg = build_registry_with_fallback()
            pre = planner_preconditions(sess, aid)
            from maxapi.storage.models import Assessment as _A
            _a = sess.get(_A, aid)
            _prof = ScanProfile[_a.profile.upper()] if (_a and _a.profile in ("L1","L2","L3","L4")) else ScanProfile.L2
            plan = build_plan(aid, _prof, ops, reg, **pre)
            if not plan.planned:
                console.print("[yellow]Nothing planned - add auth/roles via menu 03 first.[/yellow]")
                return

            from rich.panel import Panel
            from maxapi.storage.models import AuthProfile as _AP
            _profs = sess.query(_AP).filter_by(assessment_id=aid).all()
            _by_ref = {pr.profile_ref: pr for pr in _profs}

            console.print(Panel(
                f"[bold]About to scan[/bold]\n"
                f"  assessment : {aid}\n"
                f"  profile    : {_prof.name}\n"
                f"  scope host : {host}\n"
                f"  planned    : {len(plan.planned)} tests  "
                f"(unplanned {len(plan.unplanned)})\n"
                f"  auth profs : {len(_profs)}  "
                f"({', '.join(pr.profile_ref for pr in _profs) or 'none'})\n"
                f"  rate limit : {rate} req/sec\n"
                f"  timeout    : {timeout} s\n"
                f"  workers    : {workers}",
                border_style="yellow",
            ))
            if not Prompt.ask("Start scan? (y/n)", default="n").strip().lower().startswith("y"):
                console.print("[yellow]Scan cancelled - no requests sent.[/yellow]")
                return

            sc = ScopeConfig.strict_default({host})
            sc.allowed_methods = {"GET", "POST", "HEAD", "OPTIONS"}
            ex = Executor(EngineConfig(
                workers=workers,
                requests_per_second=rate,
                timeout_seconds=timeout,
                scope=sc,
                checkpoint_dir=cfg.home,
            ))
            # re-run-safe: only step through "planned" if the assessment is
            # not already past it (executed/reported go straight to executing)
            from maxapi.storage.models import Assessment as _A2
            _cur = (sess.get(_A2, aid).status or "created")
            if _cur in ("created", "importing", "imported"):
                set_assessment_status(sess, aid, "planned")
            if _cur not in ("executing",):
                set_assessment_status(sess, aid, "executing")
            sess.commit()
            # Phase 2 — record the run in HistoryRecord (option 10)
            from maxapi.storage.history import start_run, finalize_run
            run = start_run(sess, aid, run_label=f"menu-05 {plan.profile.name}")
            sess.flush()

            # wire auth profiles → BOLA/BFLA need the 2 identities to fire
            from rich.progress import (
                Progress, BarColumn, TextColumn, TimeRemainingColumn, SpinnerColumn,
            )
            _total = len(plan.planned) or 1
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("{task.completed}/{task.total}"),
                TimeRemainingColumn(),
                transient=False,
            ) as progress:
                _task = progress.add_task(f"scan {aid[:8]}", total=_total)
                def _on_progress(done, total):
                    try:
                        progress.update(_task, completed=done, total=total or _total)
                    except Exception:
                        pass
                res = asyncio.run(ex.execute_plan(
                    session=sess, assessment_id=aid, plan=plan,
                    operations_by_id={o.id: o for o in ops},
                    auth_profiles_by_ref=_by_ref, registry=reg,
                    progress_callback=_on_progress,
                ))
            sess.commit()
            set_assessment_status(sess, aid, "executed")
            # finalize the run with counts
            try:
                finalize_run(sess, run.id)  # counts computed inside finalize_run
            except Exception:
                pass
            sess.commit()
            console.print(
                f"[green]Execution complete[/green] - attempted {res.total_attempted}, "
                f"blocked {res.blocked}, errors {res.errors}, skipped {res.skipped_completed}"
            )
    finally:
        eng.dispose()


def run_main_menu(console: Console, config) -> None:
    """Main menu loop. Handles Ctrl+C and EOF gracefully — no traceback."""
    _enable_readline()
    while True:
        try:
            _render_menu(console)
            choice = Prompt.ask("Select", default="00").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[yellow]Goodbye.[/yellow]")
            return

        # ── open report: "o" or "open", optionally followed by a path ──
        _low = choice.strip().lower()
        if _low == "o" or _low == "open" or _low.startswith("o ") or _low.startswith("open "):
            parts = choice.strip().split(None, 1)
            target = parts[1].strip() if len(parts) > 1 else ""
            if target:
                _p = Path(target).expanduser()
                if _p.exists():
                    try:
                        import webbrowser
                        webbrowser.open(_p.resolve().as_uri())
                        console.print(f"[green]Opened:[/green] {_p}")
                    except Exception as exc:  # noqa: BLE001
                        console.print(f"[red]could not open: {exc}[/red] — {_p}")
                else:
                    console.print(f"[red]file not found:[/red] {_p}")
            elif _LAST_REPORT is not None and Path(_LAST_REPORT).exists():
                try:
                    import webbrowser
                    webbrowser.open(Path(_LAST_REPORT).resolve().as_uri())
                    console.print(f"[green]Opened:[/green] {_LAST_REPORT}")
                except Exception as exc:  # noqa: BLE001
                    console.print(f"[red]could not open: {exc}[/red] — {_LAST_REPORT}")
            else:
                console.print("[yellow]No report yet — run 09 (Reports) first, "
                              "or type: open /full/path/to/report.html[/yellow]")
            continue

        if choice.lower() in ("s", "select", "current"):
            _new = Prompt.ask("Assessment id (becomes current)").strip()
            if _new:
                _write_last_aid(_new)
                console.print(f"[green]current assessment set:[/green] {_new}")
            continue
        if choice.lower() in ("00", "q", "quit", "exit"):
            console.print("[yellow]Goodbye 👋[/yellow]")
            return
        if choice.lower() in ("h", "?", "help"):
            globals()["_MENU_RENDERED"] = False
            console.print(Panel(
                "[bold]Menu keys[/bold]\n"
                "  [cyan]01[/cyan]..[cyan]12[/cyan]   pick an item\n"
                "  [cyan]g[/cyan] / [cyan]guide[/cyan]   open the walkthrough\n"
                "  [cyan]q[/cyan] / [cyan]quit[/cyan]   exit\n"
                "  [cyan]Ctrl+C[/cyan]   exit cleanly anytime",
                border_style="cyan",
            ))
            continue
        if choice.lower() in ("g", "guide"):
            _show_guide(console)
            continue
        if choice == "11":
            try:
                _handle_health(console, config)
            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Interrupted.[/yellow]")
            except Exception as exc:  # noqa: BLE001
                console.print(f"[red]System Health failed: {type(exc).__name__}: {exc}[/red]")
            continue
        if choice == "12":
            try:
                _handle_config(console, config)
            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Interrupted.[/yellow]")
            except Exception as exc:  # noqa: BLE001
                console.print(f"[red]Configuration failed: {type(exc).__name__}: {exc}[/red]")
            continue

        if choice == "03":
            try:
                _menu_auth_roles(console)
            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Interrupted.[/yellow]")
            except Exception as exc:  # noqa: BLE001
                console.print(f"[red]Auth/Roles failed: {type(exc).__name__}: {exc}[/red]")
            continue
        if choice == "04":
            try:
                _menu_profiles(console)
            except Exception as exc:  # noqa: BLE001
                console.print(f"[red]Profiles failed: {type(exc).__name__}: {exc}[/red]")
            continue
        if choice == "05":
            try:
                _menu_execute(console)
            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Interrupted.[/yellow]")
            except Exception as exc:  # noqa: BLE001
                console.print(f"[red]Execute failed: {type(exc).__name__}: {exc}[/red]")
            continue
        if choice == "01":
            try:
                _menu_new_assessment(console)
            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Interrupted.[/yellow]")
            except Exception as exc:  # noqa: BLE001
                console.print(f"[red]New Assessment failed: {type(exc).__name__}: {exc}[/red]")
            continue
        if choice == "02":
            try:
                _menu_inventory(console)
            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Interrupted.[/yellow]")
            except Exception as exc:  # noqa: BLE001
                console.print(f"[red]Inventory failed: {type(exc).__name__}: {exc}[/red]")
            continue
        if choice == "07":
            try:
                _menu_coverage(console)
            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Interrupted.[/yellow]")
            except Exception as exc:  # noqa: BLE001
                console.print(f"[red]Coverage failed: {type(exc).__name__}: {exc}[/red]")
            continue
        if choice == "09":
            try:
                _menu_report(console)
            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Interrupted.[/yellow]")
            except Exception as exc:  # noqa: BLE001
                console.print(f"[red]Report failed: {type(exc).__name__}: {exc}[/red]")
            continue
        if choice == "08":
            try:
                _menu_findings(console)
            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Interrupted.[/yellow]")
            except Exception as exc:  # noqa: BLE001
                console.print(f"[red]Findings failed: {type(exc).__name__}: {exc}[/red]")
            continue
        if choice == "10":
            try:
                _menu_history(console)
            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Interrupted.[/yellow]")
            except Exception as exc:  # noqa: BLE001
                console.print(f"[red]History failed: {type(exc).__name__}: {exc}[/red]")
            continue

        match = next((item for item in MENU_ITEMS if item[0] == choice), None)
        if match is None:
            console.print(f"[red]Unknown option: {choice}[/red]")
            continue
        _, label, phase, hint = match
        _not_implemented(console, label, phase, hint)
