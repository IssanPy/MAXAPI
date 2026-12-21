"""HTML report renderer (M12). Jinja2 from templates/report.html.j2."""
from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from maxapi.core.config import AppConfig
from maxapi.reporting.data import ReportData


def _env() -> Environment:
    # Template dir: <repo>/templates. Prefer an installed location but fall
    # back to the repo-relative path used in development.
    candidates = [
        Path(__file__).resolve().parent.parent.parent / "templates",
        AppConfig.from_env().home / "templates",
    ]
    for p in candidates:
        if (p / "report.html.j2").exists():
            return Environment(
                loader=FileSystemLoader(str(p)),
                autoescape=select_autoescape(["html", "xml", "j2"]),
            )
    # Last resort: cwd/templates
    return Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(["html", "xml", "j2"]),
    )


def render_html(model: ReportData) -> str:
    """Return the HTML report as a string."""
    tpl = _env().get_template("report.html.j2")
    return tpl.render(model=model)


def write_html(model: ReportData, path: Path) -> Path:
    """Write the HTML report to `path`. Returns path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_html(model), encoding="utf-8")
    return path
